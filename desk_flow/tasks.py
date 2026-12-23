import frappe
from frappe.utils import now_datetime


def check_sla_breaches():
	"""Flag open/active Service Tickets whose resolution_due has passed."""
	now = now_datetime()

	overdue_tickets = frappe.get_all(
		"Service Ticket",
		filters={
			"status": ["not in", ["Resolved", "Closed"]],
			"sla_breached": 0,
			"resolution_due": ["<", now],
		},
		pluck="name",
	)

	for ticket_name in overdue_tickets:
		frappe.db.set_value(
			"Service Ticket",
			ticket_name,
			"sla_breached",
			1,
			update_modified=False,
		)

	if overdue_tickets:
		frappe.db.commit()
