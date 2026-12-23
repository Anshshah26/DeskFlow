# Copyright (c) 2026, Ansh Shah and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class DepartmentBudget(Document):
	def validate(self):
		if flt(self.allocated_amount) <= 0:
			frappe.throw("Allocated Amount must be greater than zero.")

		self.utilized_amount = flt(self.utilized_amount)
		self.remaining_amount = flt(self.allocated_amount) - self.utilized_amount
