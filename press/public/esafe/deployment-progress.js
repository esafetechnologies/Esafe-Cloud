import { action, date, element } from './request.js'
import { staffRequest } from './staff-actions.js'
import { badge, link, table } from './ui.js'

export function setupDeploymentProgress() {
	let timer
	let selected
	let generation = 0
	const panel = document.getElementById('deployment-progress-panel')
	const running = (status) =>
		[
			'Draft',
			'Scheduled',
			'Pending',
			'Preparing',
			'Running',
			'Retrying',
		].includes(status)
	async function refresh() {
		clearTimeout(timer)
		if (!selected) return
		if (document.hidden || panel.closest('[data-page]').hidden) {
			timer = setTimeout(refresh, 15000)
			return
		}
		const token = ++generation
		try {
			const report = await staffRequest('deployment_progress', selected)
			if (token !== generation) return
			const title = document.getElementById('deployment-progress-title')
			title.textContent = `${report.kind === 'build' ? 'Build' : 'Pipeline'} ${report.name}`
			const summary = document.getElementById('deployment-progress-summary')
			const completed = report.steps.filter((step) =>
				['Success', 'Skipped'].includes(step.status),
			).length
			summary.replaceChildren(
				badge(report.status),
				element(
					'p',
					`${completed} of ${report.steps.length} recorded steps completed · Last checked ${date(report.checked_at)}`,
				),
				element('p', report.message),
			)
			if (report.kind === 'build')
				summary.append(
					element('p', `Bench provisioning: ${report.provisioning_status}`),
				)
			const steps = document.getElementById('deployment-progress-steps')
			steps.replaceChildren()
			if (!report.steps.length)
				steps.append(
					element(
						'p',
						'Waiting for steps to be recorded. Inspect the queue and worker if this does not change.',
					),
				)
			for (const step of report.steps) {
				const detail = element('details')
				detail.open = ['Running', 'Failure'].includes(step.status)
				const heading = element(
					'summary',
					`${step.stage}${step.step ? ` · ${step.step}` : ''} — ${step.status}`,
				)
				detail.append(heading)
				if (step.output)
					detail.append(element('pre', step.output, 'log-output'))
				steps.append(detail)
			}
			table(
				'deployment-progress-resources',
				['Bench / job', 'State', 'Details'],
				[
					...report.benches.map((bench) => [
						bench.name,
						badge(bench.status),
						link(
							'Inspect bench',
							`/app/bench/${encodeURIComponent(bench.name)}`,
						),
					]),
					...report.jobs.map((job) => [
						job.job_type,
						badge(job.status),
						link(
							'Inspect job',
							`/app/agent-job/${encodeURIComponent(job.name)}`,
						),
					]),
				],
				'No associated bench jobs are recorded yet.',
			)
			document.getElementById('deployment-progress-error').hidden = true
			if (running(report.status) || report.provisioning_status === 'Pending')
				timer = setTimeout(() => {
					if (!panel.closest('[data-page]').hidden && !document.hidden)
						refresh()
					else timer = setTimeout(refresh, 15000)
				}, 5000)
		} catch (error) {
			const failure = document.getElementById('deployment-progress-error')
			failure.textContent = `Progress could not refresh: ${error.message} Any prior result may be stale.`
			failure.hidden = false
		}
	}
	document.getElementById('deployment-progress-refresh').onclick = (event) =>
		action(event.target, refresh)
	return {
		open(kind, name) {
			selected = { kind, name }
			panel.hidden = false
			panel.scrollIntoView({ block: 'nearest', behavior: 'smooth' })
			return refresh()
		},
		stop() {
			clearTimeout(timer)
			generation++
		},
	}
}
