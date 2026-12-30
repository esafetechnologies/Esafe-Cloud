import { action, element, notice, request } from './request.js'

export async function setupSignup() {
	const signup = document.getElementById('signup-form')
	const verify = document.getElementById('verify-form')
	const complete = document.getElementById('complete-form')
	let accountRequest
	let key
	signup.addEventListener('submit', (event) => {
		event.preventDefault()
		action(signup.querySelector('button'), async () => {
			accountRequest = await request(
				'signup',
				{ email: signup.elements.email.value, agreed_to_terms: true },
				true,
			)
			signup.hidden = true
			verify.hidden = false
			verify.elements.otp.focus()
			notice('Check your email for your verification code.')
		})
	})
	verify.addEventListener('submit', (event) => {
		event.preventDefault()
		action(verify.querySelector('button'), async () => {
			key = await request(
				'verify_signup',
				{ account_request: accountRequest, otp: verify.elements.otp.value },
				true,
			)
			const countries = await request('countries')
			for (const country of countries) {
				const option = element('option', country)
				option.value = country
				complete.elements.country.append(option)
			}
			complete.elements.country.value = 'Sri Lanka'
			verify.hidden = true
			complete.hidden = false
			complete.elements.first_name.focus()
		})
	})
	complete.addEventListener('submit', (event) => {
		event.preventDefault()
		action(complete.querySelector('button'), async () => {
			await request(
				'complete_signup',
				{ key, ...Object.fromEntries(new FormData(complete)) },
				true,
			)
			window.location.assign('/cloud')
		})
	})
}
