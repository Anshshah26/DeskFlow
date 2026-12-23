# Copyright (c) 2026, Ansh Shah and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, nowdate


class ExpenseClaim(Document):
	def validate(self):
		self.validate_and_calculate_items()

	def validate_and_calculate_items(self):
		if not self.expense_items:
			frappe.throw("Please add at least one Expense Item before saving.")

		# Load all active Policy Limits once (avoids N+1 DB queries inside the loop)
		policy_rows = frappe.get_all(
			"Policy Limit",
			filters={"active": 1},
			fields=["expense_category", "max_amount", "requires_receipt_above"],
		)
		policies = {p.expense_category: p for p in policy_rows}

		total = 0.0
		for row in self.expense_items:
			amount = flt(row.amount)
			if amount <= 0:
				frappe.throw(f"Row {row.idx}: Expense amount must be greater than zero.")

			policy = policies.get(row.category)
			if policy:
				# Enforce receipt attachment rule
				if amount > flt(policy.requires_receipt_above) and not row.receipt_attachment:
					frappe.throw(
						f"Row {row.idx} ({row.category}): Receipt attachment is required "
						f"for amounts above {policy.requires_receipt_above}."
					)
				# Flag if over max limit
				row.policy_exceeded = 1 if amount > flt(policy.max_amount) else 0
			else:
				row.policy_exceeded = 0

			total += amount

		self.total_amount = total

	def on_submit(self):
		self.update_department_budget(self.total_amount)

	def on_cancel(self):
		self.update_department_budget(-flt(self.total_amount))

	def update_department_budget(self, delta_amount):
		# Finds the matching budget for this department
		budget_name = frappe.db.get_value(
			"Department Budget",
			{"department": self.department},
			"name",
			order_by="creation desc",
		)
		if not budget_name:
			frappe.throw(
				f"No Department Budget found for department '{self.department}'. "
				"Please contact an Ops Admin."
			)

		budget = frappe.get_doc("Department Budget", budget_name)
		budget.utilized_amount = flt(budget.utilized_amount) + flt(delta_amount)
		budget.remaining_amount = flt(budget.allocated_amount) - budget.utilized_amount
		budget.save(ignore_permissions=True)
