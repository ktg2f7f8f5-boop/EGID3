import frappe
from frappe.model.document import Document


class ExpertAvailability(Document):
    def validate(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            frappe.throw("Availability end time must be later than start time.")
        if self.valid_from and self.valid_until and self.valid_until < self.valid_from:
            frappe.throw("Availability end date cannot precede its start date.")
