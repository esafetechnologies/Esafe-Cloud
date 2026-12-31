export async function request(method, values = {}, post = false) {
	return callApi('esafe', method, values, post)
}

export async function callApi(namespace, method, values = {}, post = false) {
	const url = `/api/method/press.api.${namespace}.${method}`
	const options = {
		credentials: 'same-origin',
		headers: { Accept: 'application/json' },
	}
	if (post) {
		options.method = 'POST'
		options.headers['Content-Type'] = 'application/json'
		options.headers['X-Frappe-CSRF-Token'] = document.querySelector(
			'meta[name="csrf-token"]',
		).content
		options.body = JSON.stringify(values)
	}
	const response = await fetch(
		post ? url : `${url}?${new URLSearchParams(values)}`,
		options,
	)
	let result
	try {
		result = await response.json()
	} catch {
		throw new Error(
			'The service could not return a response. Refresh the page or sign in again.',
		)
	}
	if (!response.ok || result.exc) throw new Error(message(result))
	return result.message
}

function message(result) {
	try {
		const messages = JSON.parse(result._server_messages || '[]')
		if (messages.length) {
			const text = JSON.parse(messages[0]).message
			return new DOMParser().parseFromString(text, 'text/html').body.textContent
		}
	} catch {
		/* Unexpected error responses use the safe message below. */
	}
	return 'This action could not be completed. Please try again or contact ESAFE support.'
}

export function notice(text, error = false) {
	const box = document.getElementById('notice')
	box.textContent = text
	box.classList.toggle('error', error)
	box.hidden = false
	box.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
}

export async function action(button, callback) {
	button.disabled = true
	try {
		await callback()
	} catch (error) {
		notice(error.message, true)
	} finally {
		button.disabled = false
	}
}

export function element(tag, text, className) {
	const item = document.createElement(tag)
	if (text !== undefined) item.textContent = text
	if (className) item.className = className
	return item
}

export function button(label, callback, className = 'secondary') {
	const item = element('button', label, className)
	item.type = 'button'
	item.addEventListener('click', () => action(item, callback))
	return item
}

export function money(amount, currency) {
	return new Intl.NumberFormat(undefined, {
		style: 'currency',
		currency,
	}).format(amount)
}

export function date(value) {
	return value
		? new Date(value.replace(' ', 'T')).toLocaleString()
		: 'Not started'
}
