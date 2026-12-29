frappe.ui.form.on('ESAFE Service', {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__('Extend access'), () => {
			frappe.prompt([
				{ fieldname: 'days', label: __('Days'), fieldtype: 'Int', reqd: 1 },
				{ fieldname: 'reason', label: __('Reason'), fieldtype: 'Small Text', reqd: 1 },
			], values => frappe.call({
				method: 'press.api.esafe_staff.extend_service',
				args: { service: frm.doc.name, ...values },
				callback: () => frm.reload_doc(),
			}));
		});
		if (frm.doc.operation_error) frm.add_custom_button(__('Retry access update'), () => {
			frappe.prompt({ fieldname: 'reason', label: __('Reason'), fieldtype: 'Small Text', reqd: 1 }, values => frappe.call({
				method: 'press.api.esafe_staff.retry_access',
				args: { service: frm.doc.name, ...values },
				callback: () => frm.reload_doc(),
			}));
		});
	},
});
