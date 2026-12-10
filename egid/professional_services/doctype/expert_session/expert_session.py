import frappe\nfrom frappe.model.document import Document
from frappe.utils import get_datetime


class ExpertSession(Document):
    def validate(self):
        for prefix in ("preferred", "scheduled"):
            start = self.get(f"{prefix}_start")
            end = self.get(f"{prefix}_end")
            if bool(start) != bool(end):
                frappe.throw(f"Both {prefix} start and end must be provided.")
            if start and get_datetime(end) <= get_datetime(start):
                frappe.throw(f"{prefix.title()} end must be later than start.")
        if self.session_status in {"Proposed", "Confirmed", "Rescheduled", "Completed"} and not self.expert_user:
            frappe.throw("An expert must be assigned before proposing or confirming a session.")
        if self.session_status in {"Confirmed", "Rescheduled", "Completed"} and not (self.scheduled_start and self.scheduled_end):
            frappe.throw("A scheduled session requires a start and end time.")
