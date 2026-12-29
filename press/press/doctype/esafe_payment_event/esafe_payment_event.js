frappe.ui.form.on('ESAFE Payment Event', {
	refresh(frm) {
		if (frm.doc.status !== 'Review Required' || !frm.doc.payment_id) return;
		frm.add_custom_button(__('Reconcile payment'), () => frappe.call({
			method: 'press.api.esafe_staff.retry_payment', args: { event: frm.doc.name },
			callback: () => frm.reload_doc(),
		}));
	},
});
