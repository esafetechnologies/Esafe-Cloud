import {
	action,
	button,
	date,
	element,
	money,
	notice,
	request,
} from './request.js'
import { badge, link, table } from './ui.js'

export function setupBilling({ getAccount, onUpdate, navigate }) {
	let offset = 0
	let selectedInvoice
	let filter = ''
	const selector = document.getElementById('invoice-site')
	const load = async (params = new URLSearchParams()) => {
		document.getElementById('payment-environment').hidden = !(
			getAccount().test_mode && getAccount().card_enabled
		)
		const service = params.get('service') || ''
		if (filter !== service) offset = 0
		filter = service
		selector.value = service
		const data = await request('invoice_list', {
			start: offset,
			...(service ? { service } : {}),
		})
		table(
			'invoices',
			['Invoice', 'Site', 'Amount', 'Due', 'Status', 'Actions'],
			data.invoices.map(invoiceRow),
			'No invoices yet. Each site receives its own invoice when it is ready for billing.',
		)
		document.getElementById('invoice-previous').disabled = offset === 0
		document.getElementById('invoice-next').disabled = !data.has_more
	}
	const currentParams = () =>
		new URLSearchParams(filter ? { service: filter } : {})
	const invoiceRow = (invoice) => {
		const controls = element('div', undefined, 'site-actions')
		const view = link(
			'View invoice',
			`/cloud-invoice/${encodeURIComponent(invoice.name)}`,
			'button secondary',
		)
		view.target = '_blank'
		view.rel = 'noopener'
		controls.append(view)
		const account = getAccount()
		if (invoice.status === 'Unpaid' && account.card_enabled)
			controls.append(
				button('Pay by card', async () => {
					const checkout = await request(
						'checkout',
						{ invoice: invoice.name },
						true,
					)
					if (checkout.paid) {
						await onUpdate()
						await load(currentParams())
						notice('Payment confirmed. Site access is being updated.')
						return
					}
					if (checkout.review_required) {
						notice(
							'This payment needs staff review. Contact ESAFE support.',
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
		if (
			invoice.status === 'Unpaid' &&
			account[`bank_${invoice.currency.toLowerCase()}`]
		)
			controls.append(
				button('Bank transfer', () => {
					selectedInvoice = invoice
					document.getElementById('transfer-form').reset()
					document.getElementById('transfer-bank-details').textContent =
						account[`bank_${invoice.currency.toLowerCase()}`]
					document.getElementById('transfer-dialog').showModal()
				}),
			)
		return [
			invoice.name,
			invoice.site,
			money(invoice.amount, invoice.currency),
			date(invoice.due_at),
			badge(invoice.status),
			controls,
		]
	}
	selector.onchange = () =>
		navigate(
			`/cloud/invoices${selector.value ? `?service=${encodeURIComponent(selector.value)}` : ''}`,
		)
	document.getElementById('invoice-refresh').onclick = (event) =>
		action(event.target, () => load(currentParams()))
	for (const [id, direction] of [
		['invoice-previous', -1],
		['invoice-next', 1],
	])
		document.getElementById(id).onclick = (event) =>
			action(event.target, async () => {
				offset = Math.max(0, offset + direction * 50)
				await load(currentParams())
			})
	document.getElementById('cancel-transfer').onclick = () =>
		document.getElementById('transfer-dialog').close()
	document.getElementById('transfer-form').onsubmit = (event) => {
		event.preventDefault()
		action(event.target.querySelector('button:last-child'), async () => {
			await request(
				'bank_transfer',
				{
					invoice: selectedInvoice.name,
					...Object.fromEntries(new FormData(event.target)),
				},
				true,
			)
			document.getElementById('transfer-dialog').close()
			await load(currentParams())
			notice(
				'Your transfer reference was sent for employee review. Access changes after funds are verified.',
			)
		})
	}
	return {
		load,
		updateSites(services) {
			selector.replaceChildren(new Option('All sites', ''))
			for (const service of services)
				if (service.environment === 'Live')
					selector.add(new Option(service.site || service.app, service.name))
			selector.value = filter
		},
	}
}
