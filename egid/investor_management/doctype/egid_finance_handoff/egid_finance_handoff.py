import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class EGIDFinanceHandoff(Document):
    def before_insert(self):
        self.requested_by = frappe.session.user
        self.requested_at = self.requested_at or now_datetime()
        self.handoff_status = "Pending Review"

    def validate(self):
        if not self.source_doctype or not self.source_name:
            frappe.throw(_("A source request is required."))
        if not frappe.db.exists(self.source_doctype, self.source_name):
            frappe.throw(_("The source request does not exist."))
        if not self.investor or not frappe.db.exists("Investor Profile", self.investor):
            frappe.throw(_("A valid investor profile is required."))

        previous = self.get_doc_before_save()
        if not previous:
            if self.requested_by != frappe.session.user:
                frappe.throw(_("The requester must be the authenticated user."))
            if self.handoff_status != "Pending Review":
                frappe.throw(_("New finance handoffs must start in Pending Review."))
            return

        if previous.handoff_status in ("Accepted", "Rejected", "Cancelled"):
            if previous.handoff_status != self.handoff_status:
                frappe.throw(_("A terminal finance handoff cannot be reopened or changed."))

        if previous.handoff_status != self.handoff_status:
            if previous.handoff_status != "Pending Review":
                frappe.throw(_("Only pending handoffs can be reviewed."))
            self.reviewed_by = frappe.session.user
            self.reviewed_at = now_datetime()
            if self.handoff_status in ("Accepted", "Rejected") and not (self.review_notes or "").strip():
                frappe.throw(_("Review notes are required when accepting or rejecting a handoff."))

        if bool(self.erpnext_reference_doctype) != bool(self.erpnext_reference_name):
            frappe.throw(_("ERPNext reference DocType and name must be supplied together."))
