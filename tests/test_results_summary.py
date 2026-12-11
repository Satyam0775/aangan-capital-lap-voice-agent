from src.results_summary import build_summary, check_log, init_log, read_log
from src.scenario_validator import load_scenarios

SCENARIOS = load_scenarios()


def make_rows(tmp_path):
    p = tmp_path / "log.csv"
    assert init_log(SCENARIOS, p) is True
    return p, read_log(p)


def test_fresh_log_has_every_scenario_not_run(tmp_path):
    p, rows = make_rows(tmp_path)
    assert len(rows) == len(SCENARIOS)
    assert {r["status"] for r in rows} == {"NOT_RUN"}
    assert check_log(rows) == []


def test_init_log_never_overwrites_tester_data(tmp_path):
    p, rows = make_rows(tmp_path)
    p.write_text(p.read_text(encoding="utf-8") + "# edited\n", encoding="utf-8")
    assert init_log(SCENARIOS, p) is False
    assert "# edited" in p.read_text(encoding="utf-8")


def test_summary_of_unrun_log_states_no_results_and_no_pass_rate(tmp_path):
    _, rows = make_rows(tmp_path)
    text = build_summary(rows, SCENARIOS)
    assert "No live voice calls have been logged" in text
    assert "Pass rate" not in text
    assert "Executed on Retell AI (logged by the tester): 0" in text
    assert "PASS: 0" in text


def test_summary_counts_logged_calls(tmp_path):
    _, rows = make_rows(tmp_path)
    rows[0].update(status="PASS", observed_outcome="HANDOFF", call_date="2026-12-11", transcript_link="t1")
    rows[1].update(status="FAIL", observed_outcome="DISQUALIFIED", call_date="2026-12-11",
                   transcript_link="t2", failures_or_notes="asked tenure twice")
    assert check_log(rows) == []
    text = build_summary(rows, SCENARIOS)
    assert "Executed on Retell AI (logged by the tester): 2" in text
    assert "PASS: 1" in text and "FAIL: 1" in text
    assert "Pass rate among executed calls: 50%" in text
    assert "asked tenure twice" in text
    assert "No live voice calls" not in text


def test_executed_rows_without_evidence_rejected(tmp_path):
    _, rows = make_rows(tmp_path)
    rows[0]["status"] = "PASS"
    errs = check_log(rows)
    assert any("call_date" in e for e in errs)
    assert any("observed_outcome" in e for e in errs)
    assert any("transcript_link or recording_link" in e for e in errs)


def test_bad_status_rejected(tmp_path):
    _, rows = make_rows(tmp_path)
    rows[0]["status"] = "GREAT"
    assert any("status" in e for e in check_log(rows))


def test_summary_lists_coverage_matrix(tmp_path):
    _, rows = make_rows(tmp_path)
    text = build_summary(rows, SCENARIOS)
    assert "R_TRANSFER" in text and "R_PROPERTY_AGRI" in text
