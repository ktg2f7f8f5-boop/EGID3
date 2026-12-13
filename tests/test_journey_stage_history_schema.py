import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_investor_journey_declares_stage_history_table():
    journey = json.loads(
        (ROOT / "egid/investor_journey/doctype/investor_journey/investor_journey.json").read_text()
    )
    history = next(field for field in journey["fields"] if field["fieldname"] == "stage_history")
    assert history["fieldtype"] == "Table"
    assert history["options"] == "Investor Journey Stage"

    child_path = ROOT / "egid/investor_journey/doctype/investor_journey_stage/investor_journey_stage.json"
    child = json.loads(child_path.read_text())
    assert child["name"] == "Investor Journey Stage"
    assert child["istable"] == 1
    child_fields = {field["fieldname"]: field for field in child["fields"]}
    assert {"stage", "stage_status", "started_on", "completed_on", "updated_by", "notes"} <= set(child_fields)
    assert child_fields["stage"]["fieldtype"] == "Select"
    assert child_fields["stage_status"]["fieldtype"] == "Select"


def test_journey_transition_uses_declared_child_table():
    source = (ROOT / "egid/api/journey.py").read_text()
    assert 'doc.append("stage_history"' in source
    assert 'doc.save(ignore_permissions=True)' in source


def test_journey_stage_is_a_complete_frappe_python_package():
    package = ROOT / "egid/investor_journey/doctype/investor_journey_stage"
    assert (package / "__init__.py").exists()
    source = (package / "investor_journey_stage.py").read_text()
    assert "class InvestorJourneyStage(Document):" in source


def test_journey_transition_is_staff_gated_and_audited():
    source = (ROOT / "egid/api/journey.py").read_text()
    assert '"System Manager"' in source.split("STAFF_ROLES =", 1)[1].split("\n", 1)[0]
    assert "from egid.audit import record_event" in source
    assert '"Investor Journey Stage Advanced"' in source
    assert "record_event(" in source


def test_cancelled_or_completed_journey_cannot_advance():
    source = (ROOT / "egid/api/journey.py").read_text()
    assert 'doc.journey_status in {"Cancelled", "Completed"}' in source
    assert "The current journey stage is invalid" in source
