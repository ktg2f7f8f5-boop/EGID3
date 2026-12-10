import frappe

STAFF_WIDE_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager"}
BUSINESS_ROLES = {"EGID Investor", "EGID Broker", "EGID Case Officer", "EGID Service Provider", "EGID Reviewer", "EGID Manager"}
PROTECTED = {"Investor Profile", "Industrial Asset", "Brokerage Request", "Investor Journey", "Professional Service Request", "Investor Appointment", "EGID Audit Event", "EGID Finance Handoff", "Expert Session", "Expert Availability"}


def _user(user=None):
    return user or frappe.session.user


def _roles(user=None):
    return set(frappe.get_roles(_user(user)))


def _own_profile(user=None):
    user = _user(user)
    if not user or user == "Guest":
        return None
    return frappe.db.get_value("Investor Profile", {"user": user}, "name")


def _staff(user=None):
    return bool(_roles(user) & STAFF_WIDE_ROLES)


def _record_allowed(doc, user, ptype):
    roles = _roles(user)
    if "System Manager" in roles:
        return None
    if not roles.intersection(BUSINESS_ROLES):
        return False
    own = _own_profile(user)
    if doc.doctype == "Investor Profile":
        return (doc.name == own or _staff(user)) if ptype == "read" else _staff(user)
    if doc.doctype == "Industrial Asset":
        if ptype == "read":
            return doc.owner_investor == own or _staff(user) or ("EGID Broker" in roles and doc.listing_status == "Published")
        return _staff(user)
    if doc.doctype == "Brokerage Request":
        if ptype == "read":
            return doc.investor == own or ("EGID Broker" in roles and doc.assigned_broker == user) or _staff(user)
        return _staff(user)
    if doc.doctype == "Investor Journey":
        if ptype == "read":
            return doc.investor == own or doc.assigned_to == user or _staff(user)
        return _staff(user)
    if doc.doctype == "Professional Service Request":
        investor = getattr(doc, "investor", None)
        if ptype == "read":
            return bool(own and investor == own) or ("EGID Service Provider" in roles and doc.assigned_to == user) or _staff(user)
        return _staff(user)
    if doc.doctype == "Investor Appointment":
        if ptype == "read":
            return doc.investor == own or _staff(user)
        return _staff(user)
    if doc.doctype == "Expert Session":
        if ptype == "read":
            return doc.investor == own or ("EGID Service Provider" in roles and doc.expert_user == user) or _staff(user)
        return ("EGID Service Provider" in roles and doc.expert_user == user) or _staff(user)
    if doc.doctype == "Expert Availability":
        return (doc.expert_user == user and "EGID Service Provider" in roles) or _staff(user) if ptype in {"read", "write", "create"} else _staff(user)
    if doc.doctype == "EGID Audit Event":
        return ptype == "read" and "EGID Manager" in roles
    if doc.doctype == "EGID Finance Handoff":
        return "EGID Manager" in roles
    return False


def has_permission(doc, user=None, permission_type=None):
    if not doc or doc.doctype not in PROTECTED:
        return None
    return _record_allowed(doc, _user(user), permission_type or "read")


def _query(doctype, user=None):
    user = _user(user)
    roles = _roles(user)
    if "System Manager" in roles or _staff(user):
        return None
    if not roles.intersection(BUSINESS_ROLES):
        return "1=0"
    own = _own_profile(user)
    esc = frappe.db.escape
    if doctype == "Investor Profile":
        return "name = " + esc(own) if own else "1=0"
    if doctype == "Industrial Asset":
        parts = (["owner_investor = " + esc(own)] if own else [])
        if "EGID Broker" in roles:
            parts.append("listing_status = 'Published'")
        return "(" + " OR ".join(parts) + ")" if parts else "1=0"
    if doctype == "Brokerage Request":
        parts = (["investor = " + esc(own)] if own else [])
        if "EGID Broker" in roles:
            parts.append("assigned_broker = " + esc(user))
        return "(" + " OR ".join(parts) + ")" if parts else "1=0"
    if doctype == "Investor Journey":
        parts = (["investor = " + esc(own)] if own else [])
        parts.append("assigned_to = " + esc(user))
        return "(" + " OR ".join(parts) + ")"
    if doctype == "Professional Service Request":
        parts = (["investor = " + esc(own)] if own else [])
        if "EGID Service Provider" in roles:
            parts.append("assigned_to = " + esc(user))
        return "(" + " OR ".join(parts) + ")" if parts else "1=0"
    if doctype == "Investor Appointment":
        return "investor = " + esc(own) if own else "1=0"
    if doctype == "Expert Session":
        parts = (["investor = " + esc(own)] if own else [])
        if "EGID Service Provider" in roles:
            parts.append("expert_user = " + esc(user))
        return "(" + " OR ".join(parts) + ")" if parts else "1=0"
    if doctype == "Expert Availability":
        return "expert_user = " + esc(user) if "EGID Service Provider" in roles else "1=0"
    return "1=0"


def investor_profile_query(user=None): return _query("Investor Profile", user)
def industrial_asset_query(user=None): return _query("Industrial Asset", user)
def brokerage_request_query(user=None): return _query("Brokerage Request", user)
def investor_journey_query(user=None): return _query("Investor Journey", user)
def professional_service_request_query(user=None): return _query("Professional Service Request", user)
def investor_appointment_query(user=None): return _query("Investor Appointment", user)
def expert_session_query(user=None): return _query("Expert Session", user)


def egid_audit_event_query(user=None):
    roles = _roles(user)
    return None if ("EGID Manager" in roles or "System Manager" in roles) else "1=0"


def egid_finance_handoff_query(user=None):
    roles = _roles(user)
    return None if ("EGID Manager" in roles or "System Manager" in roles) else "1=0"


def expert_availability_query(user=None): return _query("Expert Availability", user)
