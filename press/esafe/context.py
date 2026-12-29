from contextlib import contextmanager

import frappe


@contextmanager
def operation_flag(name):
	previous = frappe.flags.get(name)
	frappe.flags[name] = True
	try:
		yield
	finally:
		frappe.flags[name] = previous
