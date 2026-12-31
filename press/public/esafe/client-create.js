import { action, element, money, notice, request } from './request.js'

export function setupCreate({ onCreated }) {
	let product
	let reviewing = false
	const form = document.getElementById('create-form')
	const dialog = document.getElementById('create-dialog')
	const price = () =>
		product.prices.find(
			(row) =>
				row.currency === form.elements.currency.value &&
				row.interval === form.elements.interval.value,
		)
	const step = (review) => {
		reviewing = review
		document.getElementById('site-inputs').hidden = review
		document.getElementById('create-review').hidden = !review
		document.getElementById('create-back').hidden = !review
		document.getElementById('create-submit').textContent = review
			? 'Create site'
			: 'Review details'
		for (const id of ['details-step', 'review-step'])
			document.getElementById(id).removeAttribute('aria-current')
		document
			.getElementById(review ? 'review-step' : 'details-step')
			.setAttribute('aria-current', 'step')
	}
	const update = () => {
		if (!product) return
		document.getElementById('site-address').textContent =
			`${form.elements.site_name.value || 'business-name'}.${product.domain}`
		const chosen = price()
		document.getElementById('selected-price').textContent = chosen
			? `${money(chosen.amount, chosen.currency)} / ${chosen.interval.toLowerCase()}, after your trial`
			: 'This option is unavailable'
	}
	form.addEventListener('input', update)
	form.addEventListener('change', update)
	document.getElementById('cancel-create').onclick = () => dialog.close()
	document.getElementById('create-back').onclick = () => step(false)
	form.onsubmit = (event) => {
		event.preventDefault()
		action(document.getElementById('create-submit'), async () => {
			const chosen = price()
			if (!chosen)
				throw new Error('Choose an available currency and billing period.')
			if (!reviewing) {
				const list = element('dl', undefined, 'review-list')
				for (const [label, value] of [
					['App', product.title],
					[
						'Site address',
						`${form.elements.site_name.value}.${product.domain}`,
					],
					['Billing period', chosen.interval],
					['Currency', chosen.currency],
					['Price after trial', money(chosen.amount, chosen.currency)],
				]) {
					const row = element('div')
					row.append(element('dt', label), element('dd', value))
					list.append(row)
				}
				document.getElementById('create-review').replaceChildren(list)
				step(true)
				return
			}
			const service = await request(
				'create_site',
				{ app: product.name, ...Object.fromEntries(new FormData(form)) },
				true,
			)
			dialog.close()
			notice(
				'Your site request was received. Your trial begins when the site is ready.',
			)
			await onCreated(service)
		})
	}
	return {
		open(selected) {
			product = selected
			form.reset()
			step(false)
			update()
			document.getElementById('selected-app').textContent = selected.title
			dialog.showModal()
		},
	}
}
