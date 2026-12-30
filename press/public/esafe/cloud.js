import {
	action,
	button,
	date,
	element,
	money,
	notice,
	request,
} from './request.js'
import { setupSignup } from './signup.js'

let account
let selectedProduct
let selectedService
let selectedInvoice
let progressTimer

async function loadAccount() {
	account = await request('account')
	document.querySelector('#profile-form [name="full_name"]').value =
		account.full_name || ''
	document.getElementById('email').textContent = account.email
	const support = document.getElementById('support')
	if (account.support_email) {
		support.href = `mailto:${account.support_email}`
		support.hidden = false
	}
	if (account.test_mode)
		notice('Test environment: card payments here do not move real money.')
	const sites = document.getElementById('sites')
	sites.replaceChildren()
	if (!account.services.length)
		sites.append(
			element('p', 'Your first site starts here. Choose an app below.'),
		)
	for (const service of account.services) sites.append(siteRow(service))
}

function siteRow(service) {
	const row = element('article', undefined, 'site-row')
	const detail = element('div')
	detail.append(element('h3', service.site || service.app))
	detail.append(
		element(
			'p',
			`${service.interval} · ${service.currency} · Access until ${date(service.access_until)}`,
		),
	)
	detail.append(
		element(
			'span',
			service.status,
			`badge ${['Paused', 'Failed', 'Staff Hold'].includes(service.status) ? 'warning' : ''}`,
		),
	)
	if (service.operation_error)
		detail.append(
			element('p', 'An access update needs attention. Our team can help.'),
		)
	const actions = element('div', undefined, 'site-actions')
	if (['Creating', 'Failed'].includes(service.status))
		actions.append(button('Setup progress', () => showProgress(service.name)))
	if (
		['Trial', 'Active', 'Sandbox'].includes(service.status) &&
		service.site &&
		/^[a-z0-9.-]+$/.test(service.site)
	) {
		const link = element('a', 'Open site', 'button secondary')
		link.href = `https://${service.site}`
		link.target = '_blank'
		link.rel = 'noopener'
		actions.append(link)
	}
	actions.append(button('Invoices & payments', () => showInvoices(service)))
	row.append(detail, actions)
	return row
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
	if (!data.ready && dialog.open)
		progressTimer = setTimeout(() => {
			if (dialog.open)
				showProgress(service).catch((error) => notice(error.message, true))
		}, 15000)
	if (data.ready) await loadAccount()
}

async function loadCatalog() {
	const catalog = document.getElementById('catalog')
	const products = await request('catalog')
	catalog.replaceChildren()
	if (!products.length)
		catalog.append(
			element(
				'p',
				'Our app catalog is being prepared. Please check back soon.',
			),
		)
	for (const product of products) {
		const card = element('article', undefined, 'app-card')
		card.append(element('h3', product.title), element('p', product.description))
		card.append(
			button(
				'Start free trial',
				() => {
					selectedProduct = product
					document.getElementById('create-form').reset()
					updateSiteAddress()
					document.getElementById('selected-app').textContent = product.title
					updatePrice()
					document.getElementById('create-dialog').showModal()
				},
				'',
			),
		)
		catalog.append(card)
	}
}

function updateSiteAddress() {
	const name = document.querySelector('#create-form [name="site_name"]')
	document.getElementById('site-address').textContent =
		(name.value || 'business-name') + '.' + selectedProduct.domain
}

function updatePrice() {
	const form = document.getElementById('create-form')
	const price = selectedProduct.prices.find(
		(row) =>
			row.currency === form.elements.currency.value &&
			row.interval === form.elements.interval.value,
	)
	document.getElementById('selected-price').textContent = price
		? `${money(price.amount, price.currency)} / ${price.interval.toLowerCase()}, after your trial`
		: 'This option is unavailable'
}

async function showInvoices(service) {
	selectedService = service
	const invoices = await request('invoices', { service: service.name })
	const panel = document.getElementById('billing-panel')
	document.getElementById('billing-title').textContent =
		`Invoices · ${service.site || service.app}`
	const container = document.getElementById('invoices')
	container.replaceChildren()
	if (!invoices.length)
		container.append(
			element('p', 'An invoice will appear when your site is ready.'),
		)
	const table = element('table')
	const heading = element('tr')
	for (const title of ['Invoice', 'Amount', 'Due', 'Status', 'Actions'])
		heading.append(element('th', title))
	const head = element('thead')
	head.append(heading)
	table.append(head)
	const body = element('tbody')
	for (const invoice of invoices) body.append(invoiceRow(invoice))
	table.append(body)
	if (invoices.length) container.append(table)
	const instructions = document.getElementById('bank-details')
	instructions.textContent =
		account[`bank_${service.currency.toLowerCase()}`] || ''
	instructions.hidden = !instructions.textContent
	panel.hidden = false
	panel.scrollIntoView({ behavior: 'smooth' })
}

function invoiceRow(invoice) {
	const row = element('tr')
	for (const value of [
		invoice.name,
		money(invoice.amount, invoice.currency),
		date(invoice.due_at),
		invoice.status,
	])
		row.append(element('td', value))
	const actions = element('td')
	const view = element('a', 'View invoice')
	view.href = `/cloud-invoice/${encodeURIComponent(invoice.name)}`
	view.target = '_blank'
	view.rel = 'noopener'
	actions.append(view)
	if (invoice.status === 'Unpaid') {
		if (account.card_enabled)
			actions.append(
				button('Pay by card', async () => {
					const checkout = await request(
						'checkout',
						{ invoice: invoice.name },
						true,
					)
					if (checkout.paid) {
						await loadAccount()
						await showInvoices(selectedService)
						notice(
							'Your card payment is confirmed. Site access is being updated.',
						)
						return
					}
					if (checkout.review_required) {
						notice(
							'This payment needs staff review. Please contact ESAFE support.',
							true,
						)
						return
					}
					const destination = new URL(checkout.url)
					if (
						destination.protocol !== 'https:' ||
						![
							'checkout.dodopayments.com',
							'test.checkout.dodopayments.com',
						].includes(destination.hostname)
					)
						throw new Error(
							'Unexpected payment destination. Contact ESAFE support.',
						)
					window.location.assign(destination.href)
				}),
			)
		if (account[`bank_${invoice.currency.toLowerCase()}`])
			actions.append(
				button('Bank transfer', () => {
					selectedInvoice = invoice
					document.getElementById('transfer-dialog').showModal()
				}),
			)
	}
	row.append(actions)
	return row
}

function bindForm(id, callback) {
	const form = document.getElementById(id)
	form.addEventListener('submit', (event) => {
		event.preventDefault()
		action(form.querySelector('button:last-child'), () => callback(form))
	})
}

async function start() {
	if (document.body.dataset.signedIn !== 'yes') return setupSignup()
	document
		.getElementById('refresh')
		.addEventListener('click', (event) => action(event.target, loadAccount))
	document.getElementById('close-billing').onclick = () => {
		document.getElementById('billing-panel').hidden = true
	}
	for (const [buttonId, dialogId] of [
		['cancel-create', 'create-dialog'],
		['cancel-transfer', 'transfer-dialog'],
	])
		document.getElementById(buttonId).onclick = () =>
			document.getElementById(dialogId).close()
	bindForm('profile-form', async (form) => {
		await request(
			'update_profile',
			{ full_name: form.elements.full_name.value },
			true,
		)
		notice('Account details updated.')
	})
	const createForm = document.getElementById('create-form')
	createForm.addEventListener('change', updatePrice)
	createForm.elements.site_name.addEventListener('input', updateSiteAddress)
	bindForm('create-form', async (form) => {
		const service = await request(
			'create_site',
			{ app: selectedProduct.name, ...Object.fromEntries(new FormData(form)) },
			true,
		)
		document.getElementById('create-dialog').close()
		notice('Your site is being created. Your trial starts when it is ready.')
		await loadAccount()
		await showProgress(service.name)
	})
	bindForm('transfer-form', async (form) => {
		await request(
			'bank_transfer',
			{
				invoice: selectedInvoice.name,
				...Object.fromEntries(new FormData(form)),
			},
			true,
		)
		document.getElementById('transfer-dialog').close()
		form.reset()
		await showInvoices(selectedService)
		notice('Your transfer reference was sent for employee review.')
	})
	document.getElementById('logout').onclick = (event) =>
		action(event.target, async () => {
			await fetch('/api/method/logout', {
				method: 'POST',
				credentials: 'same-origin',
				headers: {
					'X-Frappe-CSRF-Token': document.querySelector(
						'meta[name="csrf-token"]',
					).content,
				},
			})
			window.location.assign('/cloud')
		})
	await Promise.all([loadAccount(), loadCatalog()])
}

start().catch((error) => notice(error.message, true))
