import { setupBilling } from './client-billing.js'
import { setupCreate } from './client-create.js'
import { action, button, date, element, notice, request } from './request.js'
import { setupSignup } from './signup.js'
import { badge, createRouter, decorateIcons, link, table } from './ui.js'

const pages = {
	overview: [
		'Overview',
		'Your workspace',
		'Your business apps, sites and payments in one place.',
	],
	sites: [
		'My sites',
		'My sites',
		'Open your apps, check setup progress and manage each site’s payments.',
	],
	apps: [
		'App catalog',
		'Create a new site',
		'Choose an ESAFE-managed app. We handle the technical work.',
	],
	invoices: [
		'Invoices',
		'Invoices and payments',
		'Separate invoices and payment history for every site.',
	],
	account: ['Account', 'Your account', 'Keep your account details up to date.'],
	help: [
		'Help',
		'How can we help?',
		'Guidance for your sites, trials and payments.',
	],
}
let account
let router
let billing
let creator
let progressTimer
let loading

async function loadAccount() {
	account = await request('account')
	document.querySelector('#profile-form [name="full_name"]').value =
		account.full_name || ''
	document.getElementById('email').textContent = account.email
	document.getElementById('count-sites').textContent = account.services.length
	document.getElementById('count-trials').textContent = account.services.filter(
		(service) => service.status === 'Trial',
	).length
	document.getElementById('count-invoices').textContent = account.invoices_due
	const contact = account.support_email
	const available = contact && /^[^\s<>@]+@[^\s<>@]+\.[^\s<>@]+$/.test(contact)
	document.getElementById('support').hidden = !available
	document.getElementById('support-unavailable').hidden = Boolean(available)
	if (available) document.getElementById('support').href = `mailto:${contact}`
	billing.updateSites(account.services)
	renderSites()
}

function serviceCells(service) {
	const controls = element('div', undefined, 'site-actions')
	if (['Creating', 'Failed'].includes(service.status))
		controls.append(button('Setup progress', () => showProgress(service.name)))
	if (
		['Trial', 'Active', 'Sandbox'].includes(service.status) &&
		service.site &&
		/^[a-z0-9.-]+$/.test(service.site)
	) {
		const open = link('Open site', `https://${service.site}`, 'button')
		open.target = '_blank'
		open.rel = 'noopener'
		controls.append(open)
	}
	if (service.environment === 'Live')
		controls.append(
			link(
				'Invoices',
				`/cloud/invoices?service=${encodeURIComponent(service.name)}`,
				'button secondary',
				'invoices',
			),
		)
	const name = link(
		service.site || service.app,
		`/cloud/sites?site=${encodeURIComponent(service.name)}`,
		'',
		'sites',
	)
	return [
		name,
		service.app,
		badge(service.status),
		service.environment === 'Live'
			? date(service.access_until)
			: 'Internal sandbox',
		controls,
	]
}

function renderSites(params = new URLSearchParams(location.search)) {
	if (!account) return
	const query = document
		.getElementById('site-search')
		.value.trim()
		.toLowerCase()
	const selected = params.get('site')
	const services = account.services.filter(
		(service) =>
			(!selected || service.name === selected) &&
			(!query ||
				`${service.site} ${service.app}`.toLowerCase().includes(query)),
	)
	const columns = ['Site address', 'App', 'Status', 'Access until', 'Actions']
	table(
		'sites',
		columns,
		services.map(serviceCells),
		account.services.length
			? 'No sites match this search or site selection.'
			: 'Your first site starts here. Choose an app from the catalog to get started.',
	)
	table(
		'overview-sites',
		columns,
		account.services.slice(0, 4).map(serviceCells),
		'You do not have a site yet. Create your first site from the app catalog.',
	)
}

async function loadCatalog() {
	const products = await request('catalog')
	const catalog = document.getElementById('catalog')
	const preview = document.getElementById('overview-apps')
	catalog.replaceChildren()
	preview.replaceChildren()
	if (!products.length) {
		catalog.append(
			element(
				'p',
				'Our app catalog is being prepared. Please check back soon.',
				'empty-state',
			),
		)
		preview.append(element('p', 'Our team is preparing the available apps.'))
	}
	for (const product of products) {
		const row = element('article', undefined, 'app-card')
		const description = element('div')
		description.append(
			element('h3', product.title),
			element('p', product.description),
		)
		row.append(
			description,
			button('Start free trial', () => creator.open(product), ''),
		)
		catalog.append(row)
	}
	for (const product of products.slice(0, 3)) {
		const row = element('div', undefined, 'app-preview')
		const left = element('div', undefined, 'app-title')
		const mark = element('span', undefined, 'app-mark')
		mark.dataset.icon = 'grid'
		const description = element('div')
		description.append(
			element('h3', product.title),
			element('p', product.description),
		)
		left.append(mark, description)
		row.append(left, link('View app', '/cloud/apps', '', 'apps'))
		preview.append(row)
	}
	decorateIcons()
}

async function showProgress(service) {
	clearTimeout(progressTimer)
	const dialog = document.getElementById('progress-dialog')
	dialog.dataset.service = service
	if (!dialog.open) dialog.showModal()
	const data = await request('provisioning_progress', { service })
	if (!dialog.open || dialog.dataset.service !== service) return
	const content = document.getElementById('progress-content')
	content.replaceChildren(element('h3', data.stage), element('p', data.message))
	content.append(
		element(
			'p',
			`Setup time: ${Math.floor(data.elapsed_seconds / 60)} minutes`,
		),
	)
	for (const job of data.jobs)
		content.append(element('p', `${job.stage}: ${job.status}`))
	if (!data.ready)
		progressTimer = setTimeout(() => {
			if (dialog.open)
				showProgress(service).catch((error) => notice(error.message, true))
		}, 15000)
	if (data.ready) await loadAccount()
}

async function start() {
	if (document.body.dataset.signedIn !== 'yes') {
		decorateIcons()
		return setupSignup()
	}
	billing = setupBilling({
		getAccount: () => account,
		onUpdate: loadAccount,
		navigate: (url) => router.navigate(url),
	})
	creator = setupCreate({
		onCreated: async (service) => {
			await loadAccount()
			router.navigate('/cloud/sites')
			await showProgress(service.name)
		},
	})
	loading = Promise.all([loadAccount(), loadCatalog()])
	router = createRouter('/cloud', pages, async (page, params) => {
		await loading
		if (page === 'invoices') await billing.load(params)
		if (page === 'sites') renderSites(params)
	})
	document.getElementById('site-search').oninput = () => renderSites()
	document.getElementById('refresh').onclick = (event) =>
		action(event.target, async () => {
			loading = Promise.all([loadAccount(), loadCatalog()])
			await loading
			router.activate()
		})
	document.getElementById('profile-form').onsubmit = (event) => {
		event.preventDefault()
		action(event.target.querySelector('button'), async () => {
			await request(
				'update_profile',
				{ full_name: event.target.elements.full_name.value },
				true,
			)
			notice('Account details updated.')
		})
	}
	document.getElementById('logout').onclick = (event) =>
		action(event.target, async () => {
			const response = await fetch('/api/method/logout', {
				method: 'POST',
				credentials: 'same-origin',
				headers: {
					'X-Frappe-CSRF-Token': document.querySelector(
						'meta[name="csrf-token"]',
					).content,
				},
			})
			if (!response.ok)
				throw new Error('Sign out could not be completed. Please try again.')
			window.location.assign('/cloud')
		})
	await loading
}
start().catch((error) => notice(error.message, true))
