import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class EGIDAuditEvent(Document):
    def before_insert(self):
        self.actor = self.actor or frappe.session.user
        self.event_timestamp = self.event_timestamp or now_datetime()

    def validate(self):
        if not self.is_new():
            frappe.throw(_("Audit events are append-only and cannot be edited."))

    def on_trash(self):
        frappe.throw(_("Audit events are append-only and cannot be deleted."))
