import frappe
from frappe.model.document import Document
from frappe.utils import get_datetime


class InvestorAppointment(Document):
    def validate(self):
        self._validate_range("preferred_start", "preferred_end", "Preferred")
        self._validate_range("confirmed_start", "confirmed_end", "Confirmed")

    def _validate_range(self, start_field, end_field, label):
        start = self.get(start_field)
        end = self.get(end_field)
        if bool(start) != bool(end):
            frappe.throw(f"{label} start and end must both be provided.")
        if start and get_datetime(end) <= get_datetime(start):
            frappe.throw(f"{label} end must be later than start.")
