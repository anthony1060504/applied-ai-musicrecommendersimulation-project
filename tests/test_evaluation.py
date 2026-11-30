import json

from src.evaluate import evaluate, summarize_events, write_report
from src.workflow import EventLog


def test_offline_report_does_not_claim_live_quality(tmp_path):
    report = evaluate()
    assert report["mode"] == "synthetic_fixtures"
    assert report["passed"] == report["total"] == 11
    assert report["model"] is None
    assert not report["interpretation_quality_measured"]
    assert report["consistent_cases"] is None
    write_report(report, tmp_path)
    saved = json.loads((tmp_path / "offline_evaluation.json").read_text())
    assert len(saved["results"]) == 11
    assert not (tmp_path / "live_evaluation.json").exists()


def test_event_summary_counts_outcomes_and_ignores_bad_rows(tmp_path):
    path = tmp_path / "events.jsonl"
    log = EventLog(path)
    log.record("confirmation", success=True, corrected=True)
    log.record("validation", success=False)
    log.record("fallback", success=True)
    with path.open("a") as stream:
        stream.write('broken\n[]\n{"event": []}\n')
    report = summarize_events(path)
    assert report["successful_confirmations"] == 1
    assert report["ai_preset_corrections"] == 1
    assert report["failed_validations"] == 1
    assert report["event_counts"]["fallback"] == 1
    assert report["ignored_records"] == 3
