import { action, notice } from './request.js'
import { staffRequest } from './staff-actions.js'

export function setupBenchApps() {
	const open = document.getElementById('add-bench-app')
	if (!open) return
	const dialog = document.getElementById('bench-app-dialog')
	const form = document.getElementById('bench-app-form')
	const submit = document.getElementById('bench-app-submit')
	let requestNumber = 0
	open.onclick = (event) =>
		action(event.target, async () => {
			form.reset()
			const data = await staffRequest('app_source_options')
			form.elements.group.replaceChildren(
				new Option('Choose a bench group', ''),
			)
			for (const group of data.groups)
				form.elements.group.add(
					new Option(`${group.title} · ${group.version}`, group.name),
				)
			form.elements.source.replaceChildren(
				new Option('Choose a bench group first', ''),
			)
			submit.disabled = true
			document.getElementById('bench-app-status').textContent = ''
			dialog.showModal()
		})
	form.elements.group.onchange = async () => {
		submit.disabled = true
		try {
			const token = ++requestNumber
			form.elements.source.replaceChildren(
				new Option('Loading compatible sources…', ''),
			)
			const data = await staffRequest('app_source_options', {
				group: form.elements.group.value,
			})
			if (token !== requestNumber) return
			form.elements.source.replaceChildren(
				new Option('Choose an app source', ''),
			)
			for (const source of data.sources)
				form.elements.source.add(
					new Option(
						`${source.app} · ${source.repository_owner}/${source.repository} · ${source.branch}`,
						source.name,
					),
				)
			document.getElementById('bench-app-status').textContent = data.sources
				.length
				? `Sources compatible with ${data.version}. Apps already in this group are excluded.`
				: 'No unused compatible sources are configured. Connect your GitHub repository in App Sources, set its supported Frappe version, then reopen this dialog.'
		} catch (error) {
			notice(error.message, true)
		}
	}
	form.elements.source.onchange = () => {
		submit.disabled = !form.elements.source.value
	}
	document.getElementById('bench-app-cancel').onclick = () => dialog.close()
	form.onsubmit = (event) => {
		event.preventDefault()
		action(submit, async () => {
			const result = await staffRequest(
				'add_bench_app',
				Object.fromEntries(new FormData(form)),
				true,
			)
			dialog.close()
			notice(
				`${result.app} was added to the bench group. Deploy the group to build its image, then install the app on the intended sites. No build was started automatically.`,
			)
		})
	}
}
