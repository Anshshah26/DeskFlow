# Copyright (c) 2026, Ansh Shah and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_to_date, now_datetime


class ServiceTicket(Document):
	def validate(self):
		self.set_sla_policy_and_due_dates()

	def set_sla_policy_and_due_dates(self):
		# Only calculate/recalculate on new ticket or if priority/category changed
		if not self.is_new() and not (
			self.has_value_changed("priority") or self.has_value_changed("category")
		):
			return

		sla = frappe.db.get_value(
			"SLA Policy",
			{
				"priority": self.priority,
				"category": self.category,
				"active": 1,
			},
			["name", "first_response_time_hours", "resolution_time_hours"],
			as_dict=True,
		)

		if not sla:
			frappe.throw(
				f"No active SLA Policy found for Priority '{self.priority}' and Category '{self.category}'. "
				"Please contact an Ops Admin."
			)

		base_time = self.creation or now_datetime()
		self.sla_policy = sla.name
		self.response_due = add_to_date(base_time, hours=sla.first_response_time_hours)
		self.resolution_due = add_to_date(base_time, hours=sla.resolution_time_hours)