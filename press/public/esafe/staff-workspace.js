import { setupDeploymentProgress } from './deployment-progress.js'
import { action, button, date, element, money, notice } from './request.js'
import { staffRequest } from './staff-actions.js'
import { badge, link, table } from './ui.js'

const columns = {
	apps: ['App', 'Visibility', 'Runtime', 'Prepared bench', 'Actions'],
	deployments: ['Build', 'Group', 'Status', 'Created', 'Actions'],
	servers: ['Server', 'Recorded state', 'Cluster', 'Account', 'Actions'],
	billing: ['Invoice', 'Site', 'Amount', 'Status', 'Due', 'Actions'],
}

export function setupWorkspace() {
	const progress = setupDeploymentProgress()
	const offsets = { apps: 0, deployments: 0, servers: 0, billing: 0 }
	async function showServer(name) {
		const report = await staffRequest('server_detail', { server: name })
		const rows = report.benches.map((bench) => [
			bench.name,
			badge(bench.status),
			bench.group,
		])
		for (const site of report.sites)
			rows.push([site.name, badge(site.status), site.bench])
		for (const backup of report.recent_backups)
			rows.push([
				`Backup: ${backup.site}`,
				badge(backup.status),
				date(backup.creation),
			])
		table('server-detail', ['Resource', 'Recorded state', 'Details'], rows)
		document.getElementById('server-detail-title').textContent = name
		const panel = document.getElementById('server-detail-panel')
		panel.hidden = false
		panel.querySelector('#server-detail').prepend(element('p', report.limits))
		panel.scrollIntoView({ block: 'nearest', behavior: 'smooth' })
	}
	function cells(section, row) {
		const controls = element('div', undefined, 'site-actions')
		if (section === 'apps') {
			controls.append(
				link(
					'Manage app',
					`/app/esafe-app/${encodeURIComponent(row.name)}`,
					'button secondary',
				),
			)
			return [
				row.title,
				badge(row.published ? 'Published' : 'Draft'),
				row.runtime,
				row.bench || 'Not prepared',
				controls,
			]
		}
		if (section === 'deployments') {
			controls.append(
				button('View progress', () => progress.open('build', row.name)),
			)
			controls.append(
				link(
					'Inspect build',
					`/dashboard/groups/${encodeURIComponent(row.group)}/deploys/${encodeURIComponent(row.name)}`,
					'button secondary',
				),
			)
			return [
				row.name,
				row.group,
				badge(row.status),
				date(row.creation),
				controls,
			]
		}
		if (section === 'billing') {
			controls.append(
				link(
					'Open invoice',
					`/app/esafe-invoice/${encodeURIComponent(row.name)}`,
					'button secondary',
				),
			)
			return [
				row.name,
				row.site,
				money(row.amount, row.currency),
				badge(row.status),
				date(row.due_at),
				controls,
			]
		}
		controls.append(button('Maintenance', () => showServer(row.name)))
		controls.append(
			button('Check Agent', async () => {
				const probe = await staffRequest(
					'probe_server',
					{ server: row.name },
					true,
				)
				notice(
					`${probe.server}: Agent responded at ${probe.checked_at}. This checks connectivity, not full server health.`,
				)
			}),
		)
		controls.append(
			link('Operations', `/app/server/${encodeURIComponent(row.name)}`),
		)
		return [row.name, badge(row.status), row.cluster, row.team, controls]
	}
	const load = async (section) => {
		if (!columns[section]) return
		const data = await staffRequest('workspace', {
			section,
			start: offsets[section],
		})
		table(
			`${section}-records`,
			columns[section],
			data.rows.map((row) => cells(section, row)),
			`No ${section === 'apps' ? 'catalog apps' : section} records yet.`,
		)
		document.querySelector(`[data-previous="${section}"]`).disabled =
			offsets[section] === 0
		document.querySelector(`[data-next="${section}"]`).disabled = !data.has_more
		if (section === 'deployments') {
			const pipelines = await staffRequest('workspace', {
				section: 'pipelines',
			})
			table(
				'pipeline-records',
				['Pipeline', 'Group', 'Status', 'Created', 'Actions'],
				pipelines.rows.map((row) => [
					row.name,
					row.release_group,
					badge(row.status),
					date(row.creation),
					button('View progress', () => progress.open('pipeline', row.name)),
				]),
				'No release pipelines yet. Build deployment history is shown separately above.',
			)
		}
	}
	for (const direction of ['previous', 'next'])
		for (const control of document.querySelectorAll(`[data-${direction}]`))
			control.onclick = (event) =>
				action(event.target, async () => {
					const section = control.dataset[direction]
					offsets[section] = Math.max(
						0,
						offsets[section] + (direction === 'next' ? 50 : -50),
					)
					await load(section)
				})
	return { load, stopProgress: progress.stop }
}
