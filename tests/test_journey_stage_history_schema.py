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
