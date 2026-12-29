frappe.ui.form.on('ESAFE Invoice', {
	refresh(frm) {
		if (frm.doc.status !== 'Transfer Pending') return;
		frm.add_custom_button(__('Approve received transfer'), () => {
			frappe.prompt([
				{ fieldname: 'receipt_reference', label: __('Verified bank receipt reference'), fieldtype: 'Data', reqd: 1 },
				{ fieldname: 'reason', label: __('Verification notes'), fieldtype: 'Small Text', reqd: 1 },
			], values => frappe.confirm(__('Confirm that the full invoice amount in the correct currency has arrived in ESAFE’s bank account.'), () => frappe.call({
				method: 'press.api.esafe_staff.approve_transfer',
				args: { invoice: frm.doc.name, ...values },
				callback: () => frm.reload_doc(),
			})));
		});
		frm.add_custom_button(__('Reject transfer'), () => {
			frappe.prompt({ fieldname: 'reason', label: __('Reason'), fieldtype: 'Small Text', reqd: 1 }, values => frappe.call({
				method: 'press.api.esafe_staff.reject_transfer',
				args: { invoice: frm.doc.name, ...values },
				callback: () => frm.reload_doc(),
			}));
		});
	},
});
