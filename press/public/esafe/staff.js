import { action, button, element, money, notice } from './request.js'

let offset = 0
let pendingAction

async function staffRequest(method, values = {}, post = false) {
	const headers = { Accept: 'application/json' }
	const options = { credentials: 'same-origin', headers }
	if (post) {
		options.method = 'POST'
		headers['Content-Type'] = 'application/json'
		headers['X-Frappe-CSRF-Token'] = document.querySelector(
			'meta[name="csrf-token"]',
		).content
		options.body = JSON.stringify(values)
	}
	const response = await fetch(
		`/api/method/press.api.esafe_staff.${method}${post ? '' : `?${new URLSearchParams(values)}`}`,
		options,
	)
	const result = await response.json()
	if (!response.ok || result.exc)
		throw new Error(
			'This staff action could not be completed. Check the record and your permissions.',
		)
	return result.message
}

function openAction(method, values, title) {
	pendingAction = { method, values }
	const form = document.getElementById('action-form')
	form.reset()
	document.getElementById('action-title').textContent = title
	document.getElementById('action-description').textContent =
		method === 'approve_transfer'
			? 'Approval confirms the full invoice amount has arrived in ESAFE’s bank account. A receipt screenshot alone is not confirmation.'
			: 'This action is recorded with your account and reason.'
	document.getElementById('days-label').hidden = method !== 'extend_service'
	form.elements.days.required = method === 'extend_service'
	document.getElementById('receipt-label').hidden =
		method !== 'approve_transfer'
	form.elements.receipt_reference.required = method === 'approve_transfer'
	document.getElementById('action-dialog').showModal()
}

function table(containerId, headings, rows) {
	const container = document.getElementById(containerId)
	container.replaceChildren()
	if (!rows.length) {
		container.append(element('p', 'No records to show.'))
		return
	}
	const table = element('table')
	const head = element('tr')
	for (const title of headings) head.append(element('th', title))
	const thead = element('thead')
	thead.append(head)
	table.append(thead)
	const body = element('tbody')
	for (const cells of rows) {
		const row = element('tr')
		for (const value of cells) {
			const cell = element('td')
			if (value instanceof Node) cell.append(value)
			else cell.textContent = value ?? ''
			row.append(cell)
		}
		body.append(row)
	}
	table.append(body)
	container.append(table)
}

async function refresh() {
	const data = await staffRequest('overview', { start: offset })
	table(
		'transfers',
		['Invoice / site', 'Amount', 'Customer reference', 'Notes', 'Actions'],
		data.transfers.map((invoice) => {
			const actions = element('div')
			actions.append(
				button('Approve received funds', () =>
					openAction(
						'approve_transfer',
						{ invoice: invoice.name },
						'Approve bank transfer',
					),
				),
				button('Reject', () =>
					openAction(
						'reject_transfer',
						{ invoice: invoice.name },
						'Reject bank transfer',
					),
				),
			)
			return [
				`${invoice.name} / ${invoice.site}`,
				money(invoice.amount, invoice.currency),
				invoice.transfer_reference,
				invoice.transfer_note,
				actions,
			]
		}),
	)
	table(
		'services',
		['Site / app', 'Account', 'Status', 'Actions'],
		data.services.map((service) => {
			const actions = element('div')
			actions.append(
				button(service.staff_hold ? 'Release hold' : 'Hold access', () =>
					openAction(
						'set_service_hold',
						{ service: service.name, hold: service.staff_hold ? 0 : 1 },
						service.staff_hold ? 'Release staff hold' : 'Apply staff hold',
					),
				),
			)
			actions.append(
				button('Extend access', () =>
					openAction(
						'extend_service',
						{ service: service.name },
						'Extend site access',
					),
				),
			)
			if (service.operation_error)
				actions.append(
					button('Retry access', () =>
						openAction(
							'retry_access',
							{ service: service.name },
							'Retry access update',
						),
					),
				)
			const link = element('a', 'Open record')
			link.href = `/app/esafe-service/${encodeURIComponent(service.name)}`
			actions.append(link)
			return [
				service.site || service.app,
				service.team,
				service.status,
				actions,
			]
		}),
	)
	table(
		'reviews',
		['Event', 'Invoice', 'Issue', 'Record'],
		data.payment_reviews.map((event) => {
			const link = element('a', 'Inspect payment')
			link.href = `/app/esafe-payment-event/${encodeURIComponent(event.name)}`
			return [event.event_type, event.invoice, event.note, link]
		}),
	)
	document.getElementById('previous').disabled = offset === 0
	document.getElementById('next').disabled = data.services.length < 50
}

document.getElementById('refresh').onclick = (event) =>
	action(event.target, refresh)
document.getElementById('check-infrastructure').onclick = (event) =>
	action(event.target, async () => {
		const report = await staffRequest('infrastructure_status')
		const rows = report.checks.map((check) => [
			check.component,
			check.status,
			check.detail,
		])
		for (const server of report.servers) {
			const controls = element('div', undefined, 'site-actions')
			controls.append(
				button('Maintenance details', () => showServer(server.name)),
			)
			controls.append(
				button('Check Agent connection', async () => {
					const probe = await staffRequest(
						'probe_server',
						{ server: server.name },
						true,
					)
					notice(`${probe.server}: Agent responded at ${probe.checked_at}.`)
				}),
			)
			rows.push([server.name, server.status, controls])
		}
		for (const job of report.failed_jobs) {
			const link = element('a', `Inspect ${job.job_type}`)
			link.href = `/app/agent-job/${encodeURIComponent(job.name)}`
			rows.push([job.server || job.site, 'Failed job', link])
		}
		table('infrastructure', ['Component', 'Recorded state', 'Next check'], rows)
		document
			.getElementById('infrastructure')
			.prepend(element('p', report.scope))
	})
async function showServer(server) {
	const report = await staffRequest('server_detail', { server })
	const rows = report.benches.map((bench) => [
		bench.name,
		bench.status,
		bench.group,
	])
	for (const site of report.sites)
		rows.push([site.name, site.status, site.bench])
	for (const backup of report.recent_backups)
		rows.push([
			`Backup ${backup.site}`,
			backup.status,
			`${backup.creation} · ${backup.offsite ? 'Offsite' : 'Local'}`,
		])
	table('infrastructure', ['Resource', 'Recorded state', 'Details'], rows)
	const target = document.getElementById('infrastructure')
	target.prepend(element('h3', server), element('p', report.limits))
	const link = element('a', 'Open server operations', 'button secondary')
	link.href = `/app/server/${encodeURIComponent(server)}`
	target.append(link)
}

document.getElementById('previous').onclick = (event) =>
	action(event.target, async () => {
		offset = Math.max(0, offset - 50)
		await refresh()
	})
document.getElementById('next').onclick = (event) =>
	action(event.target, async () => {
		offset += 50
		await refresh()
	})
document.getElementById('cancel-action').onclick = () =>
	document.getElementById('action-dialog').close()
document.getElementById('action-form').onsubmit = (event) => {
	event.preventDefault()
	action(event.target.querySelector('button:last-child'), async () => {
		const formValues = Object.fromEntries(new FormData(event.target))
		const values = { reason: formValues.reason }
		if (pendingAction.method === 'extend_service')
			values.days = Number(formValues.days)
		if (pendingAction.method === 'approve_transfer')
			values.receipt_reference = formValues.receipt_reference
		await staffRequest(
			pendingAction.method,
			{ ...pendingAction.values, ...values },
			true,
		)
		document.getElementById('action-dialog').close()
		notice(
			'The action was recorded. Access operations continue in the background.',
		)
		await refresh()
	})
}
refresh().catch((error) => notice(error.message, true))
