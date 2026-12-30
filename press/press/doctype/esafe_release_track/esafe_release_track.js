frappe.ui.form.on('ESAFE Release Track', {
	refresh(frm) {
		if (frm.is_new()) return;
		if (frm.doc.channel !== 'Live') {
			if (!frm.doc.sandbox_service) frm.add_custom_button(__('Create clean sandbox'), () => {
				frappe.prompt({ fieldname: 'site_name', label: __('Sandbox site name'), fieldtype: 'Data', reqd: 1 }, values => frappe.call({
					method: 'press.api.esafe_staff.create_sandbox', args: { track: frm.doc.name, ...values },
					callback: () => frm.reload_doc(),
				}));
			});
			frm.add_custom_button(__('Record validation results'), () => {
				frappe.prompt({ fieldname: 'notes', label: __('Test evidence, results and known issues'), fieldtype: 'Small Text', reqd: 1 }, values => frappe.call({
					method: 'press.api.esafe_staff.validate_release', args: { track: frm.doc.name, ...values },
					callback: () => frm.reload_doc(),
				}));
			});
		} else frm.add_custom_button(__('Promote validated Beta'), () => {
			frappe.prompt([
				{ fieldname: 'beta_track', label: __('Validated Beta track'), fieldtype: 'Link', options: 'ESAFE Release Track', reqd: 1 },
				{ fieldname: 'reason', label: __('Promotion reason'), fieldtype: 'Small Text', reqd: 1 },
			], values => frappe.confirm(__('This changes the catalog bench for new sites. Existing client sites need a separate reviewed update and backup.'), () => frappe.call({
				method: 'press.api.esafe_staff.promote_release', args: { live_track: frm.doc.name, ...values },
				callback: () => frm.reload_doc(),
			})));
		});
	},
});
