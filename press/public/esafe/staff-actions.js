import { action, button, callApi, element, notice } from './request.js'
import { link } from './ui.js'

export const staffRequest = (method, values = {}, post = false) =>
	callApi('esafe_staff', method, values, post)

export function setupStaffActions(refresh) {
	let pending
	const open = (method, values, title) => {
		pending = { method, values }
		const form = document.getElementById('action-form')
		form.reset()
		document.getElementById('action-title').textContent = title
		document.getElementById('action-description').textContent =
			method === 'approve_transfer'
				? 'Approval confirms the full invoice amount arrived in ESAFE’s bank account. Verify the receipt before continuing.'
				: 'This action is recorded with your account and reason.'
		document.getElementById('days-label').hidden = method !== 'extend_service'
		form.elements.days.required = method === 'extend_service'
		document.getElementById('receipt-label').hidden =
			method !== 'approve_transfer'
		form.elements.receipt_reference.required = method === 'approve_transfer'
		document.getElementById('action-dialog').showModal()
	}
	document.getElementById('cancel-action').onclick = () =>
		document.getElementById('action-dialog').close()
	document.getElementById('action-form').onsubmit = (event) => {
		event.preventDefault()
		action(event.target.querySelector('button:last-child'), async () => {
			const form = event.target
			const values = { ...pending.values, reason: form.elements.reason.value }
			if (pending.method === 'extend_service')
				values.days = Number(form.elements.days.value)
			if (pending.method === 'approve_transfer')
				values.receipt_reference = form.elements.receipt_reference.value
			await staffRequest(pending.method, values, true)
			document.getElementById('action-dialog').close()
			notice(
				'The action was recorded. Any site access change continues through background jobs.',
			)
			await refresh()
		})
	}
	return {
		service(service) {
			const controls = element('div', undefined, 'site-actions')
			if (service.status !== 'Archived')
				controls.append(
					button(service.staff_hold ? 'Release hold' : 'Hold access', () =>
						open(
							'set_service_hold',
							{ service: service.name, hold: service.staff_hold ? 0 : 1 },
							service.staff_hold ? 'Release staff hold' : 'Apply staff hold',
						),
					),
				)
			if (
				service.environment === 'Live' &&
				service.ready_at &&
				service.status !== 'Archived'
			)
				controls.append(
					button('Extend access', () =>
						open(
							'extend_service',
							{ service: service.name },
							'Extend site access',
						),
					),
				)
			if (service.operation_error)
				controls.append(
					button('Retry access', () =>
						open(
							'retry_access',
							{ service: service.name },
							'Retry access update',
						),
					),
				)
			controls.append(
				link(
					'Open record',
					`/app/esafe-service/${encodeURIComponent(service.name)}`,
				),
			)
			return controls
		},
		transfer(invoice) {
			const controls = element('div', undefined, 'site-actions')
			controls.append(
				button('Approve received funds', () =>
					open(
						'approve_transfer',
						{ invoice: invoice.name },
						'Approve bank transfer',
					),
				),
			)
			controls.append(
				button('Reject', () =>
					open(
						'reject_transfer',
						{ invoice: invoice.name },
						'Reject bank transfer',
					),
				),
			)
			return controls
		},
	}
}
