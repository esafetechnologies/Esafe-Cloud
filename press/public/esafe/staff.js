import { setupBenchApps } from './bench-apps.js'
import { action, element, money, notice } from './request.js'
import { setupStaffActions, staffRequest } from './staff-actions.js'
import { setupWorkspace } from './staff-workspace.js'
import { badge, createRouter, link, table } from './ui.js'

const pages = {
	overview: [
		'Overview',
		'Operations overview',
		'Customer requests, payments and platform readiness.',
	],
	sites: [
		'Sites',
		'Sites and access',
		'Find customer sites, manage holds and resolve access operations.',
	],
	billing: [
		'Billing',
		'Billing and payment reviews',
		'Verify received transfers and manage separate invoices for each site.',
	],
	apps: [
		'Apps',
		'Apps and catalog',
		'Prepare and publish ESAFE Business OS, POS and approved custom apps.',
	],
	deployments: [
		'Deployments',
		'Releases and deployments',
		'Inspect real build results and promote validated releases.',
	],
	servers: [
		'Servers',
		'Servers and hosting',
		'Inspect infrastructure, hosted resources and Agent connectivity.',
	],
	maintenance: [
		'Maintenance',
		'Maintenance and troubleshooting',
		'Connect diagnostics, inspect failures and verify recovery.',
	],
	settings: [
		'Settings',
		'Platform settings',
		'Configure business details, payments, email, monitoring and AI.',
	],
}
let offset = 0
let search = ''
let router
let actions
let workspace
let readiness
let loading

function serviceRows(services, compact = false) {
	return services.map((service) => [
		link(
			service.site || service.app,
			`/app/esafe-service/${encodeURIComponent(service.name)}`,
		),
		service.app,
		badge(service.status),
		compact
			? link(
					'Manage access',
					`/esafe-admin/sites?service=${encodeURIComponent(service.name)}`,
					'button secondary',
					'sites',
				)
			: actions.service(service),
	])
}

async function loadOperations() {
	const data = await staffRequest('overview', { start: offset, search })
	for (const key of ['sites', 'transfers', 'reviews'])
		document.getElementById(`count-${key}`).textContent = data.counts[key]
	table(
		'services',
		['Site / account record', 'App', 'Status', 'Actions'],
		serviceRows(data.services),
		'No customer services match this page or search.',
	)
	table(
		'overview-services',
		['Domain', 'App', 'Status', 'Actions'],
		serviceRows(data.services.slice(0, 4), true),
		'No customer services yet.',
	)
	table(
		'transfers',
		['Invoice / site', 'Amount', 'Reference', 'Notes', 'Actions'],
		data.transfers.map((invoice) => [
			`${invoice.name} / ${invoice.site}`,
			money(invoice.amount, invoice.currency),
			invoice.transfer_reference,
			invoice.transfer_note,
			actions.transfer(invoice),
		]),
		'No bank transfers are awaiting review.',
	)
	table(
		'reviews',
		['Event', 'Invoice', 'Issue', 'Actions'],
		data.payment_reviews.map((event) => [
			event.event_type,
			event.invoice,
			event.note,
			link(
				'Inspect payment',
				`/app/esafe-payment-event/${encodeURIComponent(event.name)}`,
				'button secondary',
			),
		]),
		'No payment events currently require review.',
	)
	const attention = data.transfers
		.slice(0, 4)
		.map((invoice) => [
			`Bank transfer: ${invoice.name}`,
			badge('Review Required'),
			link('Review transfer', '/esafe-admin/billing', 'button', 'billing'),
		])
	for (const service of data.services
		.filter((item) => item.operation_error || item.status === 'Failed')
		.slice(0, 4))
		attention.push([
			service.site || service.app,
			badge(service.status),
			link(
				'Inspect site',
				`/app/esafe-service/${encodeURIComponent(service.name)}`,
				'button secondary',
			),
		])
	table(
		'attention',
		['Item', 'Status', 'Action'],
		attention,
		'No open items in these recent records.',
	)
	document.getElementById('previous').disabled = offset === 0
	document.getElementById('next').disabled = data.services.length < 50
}

async function loadReadiness() {
	readiness = await staffRequest('infrastructure_status')
	const configured = ['Configured', 'Live configured']
	document.getElementById('count-setup').textContent = readiness.checks.filter(
		(check) => !configured.includes(check.status),
	).length
	const summary = document.getElementById('readiness-summary')
	summary.replaceChildren()
	for (const component of ['Outbound email', 'Card payments', 'Metrics']) {
		const check = readiness.checks.find((item) => item.component === component)
		if (!check) continue
		const row = element('div', undefined, 'readiness-row')
		row.append(element('span', check.component), badge(check.status))
		summary.append(row)
	}
	const rows = readiness.checks.map((check) => [
		check.component,
		badge(check.status),
		check.detail,
	])
	table(
		'settings-readiness',
		['Component', 'Recorded state', 'Next step'],
		rows,
	)
	const maintenanceRows = [...rows]
	for (const job of readiness.failed_jobs)
		maintenanceRows.push([
			job.job_type,
			badge('Failure'),
			link(
				`Inspect ${job.name}`,
				`/app/agent-job/${encodeURIComponent(job.name)}`,
			),
		])
	table(
		'infrastructure',
		['Component / job', 'Recorded state', 'Next check'],
		maintenanceRows,
	)
	document
		.getElementById('infrastructure')
		.prepend(element('p', readiness.scope, 'muted'))
}

async function refresh() {
	loading = Promise.all([loadOperations(), loadReadiness()])
	await loading
	const page = location.pathname.split('/').filter(Boolean)[1] || 'overview'
	if (['billing', 'apps', 'deployments', 'servers'].includes(page))
		await workspace.load(page)
}

async function start() {
	actions = setupStaffActions(refresh)
	workspace = setupWorkspace()
	setupBenchApps()
	loading = Promise.all([loadOperations(), loadReadiness()])
	router = createRouter('/esafe-admin', pages, async (page, params) => {
		if (page !== 'deployments') workspace.stopProgress()
		await loading
		if (page === 'sites' && params.get('service')) {
			search = params.get('service')
			offset = 0
			document.getElementById('site-search').value = search
			await loadOperations()
		}
		if (['billing', 'apps', 'deployments', 'servers'].includes(page))
			await workspace.load(page)
	})
	document.getElementById('refresh').onclick = (event) =>
		action(event.target, refresh)
	document.getElementById('check-infrastructure').onclick = (event) =>
		action(event.target, loadReadiness)
	document.getElementById('site-search-form').onsubmit = (event) => {
		event.preventDefault()
		search = document.getElementById('site-search').value
		offset = 0
		action(event.target.querySelector('button'), loadOperations)
	}
	for (const [id, direction] of [
		['previous', -1],
		['next', 1],
	])
		document.getElementById(id).onclick = (event) =>
			action(event.target, async () => {
				offset = Math.max(0, offset + direction * 50)
				await loadOperations()
			})
	await loading
}
start().catch((error) => notice(error.message, true))
