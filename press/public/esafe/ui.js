import { element, notice } from './request.js'

const paths = {
	home: 'M3 10 12 3l9 7v11h-6v-7H9v7H3z',
	layers: 'm12 3 10 5-10 5L2 8z M2 12l10 5 10-5 M2 16l10 5 10-5',
	grid: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
	invoice: 'M6 3h9l4 4v14H6z M14 3v5h5 M9 12h7 M9 16h7',
	user: 'M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M4 21v-2a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v2',
	help: 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9a3 3 0 0 1 6 0c0 2-3 2-3 4 M12 17h.01',
	server: 'M3 3h18v7H3z M3 14h18v7H3z M6 6h.01 M6 17h.01',
	settings:
		'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8 M9 3h6l1 3 3 1 2 5-2 5-3 1-1 3H9l-1-3-3-1-2-5 2-5 3-1z',
	tool: 'M14 6a5 5 0 0 0-6 6L2 18l4 4 6-6a5 5 0 0 0 6-6l-4 4-4-4z',
	box: 'm12 2 9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10',
}

export function decorateIcons() {
	for (const holder of document.querySelectorAll('[data-icon]')) {
		const path = paths[holder.dataset.icon]
		if (!path) continue
		const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
		for (const [key, value] of Object.entries({
			viewBox: '0 0 24 24',
			fill: 'none',
			stroke: 'currentColor',
			'stroke-width': '1.8',
			'stroke-linecap': 'round',
			'stroke-linejoin': 'round',
			'aria-hidden': 'true',
		}))
			svg.setAttribute(key, value)
		const shape = document.createElementNS(svg.namespaceURI, 'path')
		shape.setAttribute('d', path)
		svg.append(shape)
		holder.replaceChildren(svg)
	}
}

export function createRouter(base, pages, onChange) {
	const toggle = document.getElementById('nav-toggle')
	const closeMenu = () => {
		document.body.classList.remove('menu-open')
		toggle?.setAttribute('aria-expanded', 'false')
	}
	const activate = () => {
		document.getElementById('notice').hidden = true
		const key =
			location.pathname
				.replace(new RegExp(`^${base}/?`), '')
				.replace(/\/$/, '') || 'overview'
		const page = pages[key] ? key : 'overview'
		for (const panel of document.querySelectorAll('[data-page]'))
			panel.hidden = panel.dataset.page !== page
		for (const link of document.querySelectorAll('.sidebar [data-route]')) {
			if (link.dataset.route === page) link.setAttribute('aria-current', 'page')
			else link.removeAttribute('aria-current')
		}
		const [label, heading, description] = pages[page]
		document.getElementById('page-label').textContent = label
		document.getElementById('page-heading').textContent = heading
		document.getElementById('page-description').textContent = description
		document.title = `${label} · ESAFE CLOUD`
		closeMenu()
		Promise.resolve(onChange(page, new URLSearchParams(location.search))).catch(
			(error) => notice(error.message, true),
		)
	}
	const navigate = (url) => {
		history.pushState(null, '', url)
		activate()
		document.getElementById('page-heading').setAttribute('tabindex', '-1')
		document.getElementById('page-heading').focus({ preventScroll: true })
		window.scrollTo({ top: 0 })
	}
	document.addEventListener('click', (event) => {
		const link = event.target.closest('a[data-route]')
		if (
			!link ||
			event.ctrlKey ||
			event.metaKey ||
			event.shiftKey ||
			event.altKey ||
			event.button
		)
			return
		event.preventDefault()
		navigate(link.href)
	})
	toggle?.addEventListener('click', () => {
		const open = document.body.classList.toggle('menu-open')
		toggle.setAttribute('aria-expanded', String(open))
	})
	window.addEventListener('popstate', activate)
	document.addEventListener('keydown', (event) => {
		if (event.key === 'Escape') closeMenu()
	})
	decorateIcons()
	activate()
	return { navigate, activate }
}

export function link(label, href, className = '', route) {
	const anchor = element('a', label, className)
	anchor.href = href
	if (route) anchor.dataset.route = route
	return anchor
}

export function badge(status) {
	const tone = [
		'Active',
		'Success',
		'Paid',
		'Configured',
		'Live configured',
		'Sandbox',
	].includes(status)
		? 'positive'
		: ['Failure', 'Failed', 'Delivery Failure', 'Unpaid'].includes(status)
			? 'negative'
			: [
						'Trial',
						'Creating',
						'Pending',
						'Transfer Pending',
						'Staff Hold',
						'Missing',
						'Disabled',
						'Review Required',
					].includes(status)
				? 'warning'
				: 'neutral'
	return element('span', status, `badge ${tone}`)
}

export function table(
	containerId,
	headings,
	rows,
	empty = 'No records to show.',
) {
	const container = document.getElementById(containerId)
	container.replaceChildren()
	if (!rows.length) {
		container.append(element('p', empty, 'empty-state'))
		return
	}
	const grid = element('table')
	const header = element('tr')
	for (const title of headings) {
		const cell = element('th', title)
		cell.scope = 'col'
		header.append(cell)
	}
	const thead = element('thead')
	thead.append(header)
	grid.append(thead)
	const body = element('tbody')
	for (const cells of rows) {
		const row = element('tr')
		for (const [index, value] of cells.entries()) {
			const cell = element('td')
			cell.dataset.label = headings[index]
			if (value instanceof Node) cell.append(value)
			else cell.textContent = value ?? '—'
			row.append(cell)
		}
		body.append(row)
	}
	grid.append(body)
	container.append(grid)
}
