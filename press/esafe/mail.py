import frappe


def send_verification_email(account_request, otp):
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	return frappe.sendmail(
		recipients=[account_request.email],
		subject=f"{otp} — {settings.company_name} account verification",
		template="esafe_verify_account",
		now=True,
		args={"brand": settings.company_name, "otp": otp, "portal": frappe.utils.get_url("/cloud")},
		reference_doctype="Account Request",
		reference_name=account_request.name,
	)
