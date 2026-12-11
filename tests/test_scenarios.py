import copy

import pytest

from src.scenario_validator import (
    MAX_PRIORITY1, REQUIRED_COVERAGE, coverage_matrix, load_scenarios, validate_all, validate_scenario,
)

SCENARIOS = load_scenarios()


def test_scenarios_file_fully_valid():
    assert validate_all(SCENARIOS) == []


def test_ids_unique_and_ordered():
    ids = [s["id"] for s in SCENARIOS]
    assert len(ids) == len(set(ids))
    assert ids == sorted(ids)


def test_every_required_rule_is_covered():
    cov = coverage_matrix(SCENARIOS)
    assert [c for c in REQUIRED_COVERAGE if c not in cov] == []


def test_priority_one_fits_free_trial_call_cap():
    p1 = [s for s in SCENARIOS if s["priority"] == 1]
    assert 10 <= len(p1) <= MAX_PRIORITY1


def test_at_least_three_hindi_priority_one_and_assignment_minimum_met():
    p1h = [s for s in SCENARIOS if s["priority"] == 1 and s["language_to_speak"] == "Hindi"]
    assert len(p1h) >= 3


def test_both_genders_tested():
    assert {s["agent_gender"] for s in SCENARIOS} == {"male", "female"}


def test_priority_one_covers_each_disqualifier_transfer_and_cap():
    p1 = [s for s in SCENARIOS if s["priority"] == 1]
    outcomes = {(s["expected"]["outcome"], s["expected"]["reason"]) for s in p1}
    for needed in [("DISQUALIFIED", "AGRICULTURAL_PROPERTY"), ("DISQUALIFIED", "CASH_INCOME"),
                   ("DISQUALIFIED", "NO_ORIGINAL_DOCUMENTS"), ("TRANSFER", "EXISTING_LOAN_OR_EMI_REDUCTION"),
                   ("HANDOFF", None)]:
        assert needed in outcomes, needed
    assert any(s["expected"]["outcome"] == "HANDOFF" and s["accepts_max_amount"] is True for s in p1)


def test_all_scenarios_demand_concrete_behaviour():
    for s in SCENARIOS:
        assert s["expected"]["must_do"], s["id"]
        assert len(s["script_guide"]) >= 1


def test_validator_catches_wrong_expectation():
    bad = copy.deepcopy(next(s for s in SCENARIOS if s["id"] == "S03"))
    bad["expected"]["outcome"] = "HANDOFF"
    assert any("reference rules give" in e for e in validate_scenario(bad))


def test_validator_catches_missing_key_and_unknown_outcome():
    bad = copy.deepcopy(SCENARIOS[0])
    del bad["covers"]
    assert any("missing key" in e for e in validate_scenario(bad))
    bad2 = copy.deepcopy(SCENARIOS[0])
    bad2["expected"]["outcome"] = "MAYBE"
    assert any("unknown expected outcome" in e for e in validate_scenario(bad2))


def test_validator_catches_missing_coverage():
    trimmed = [s for s in SCENARIOS if "R_DNC" not in s["covers"]]
    assert any("R_DNC" in e for e in validate_all(trimmed))


@pytest.mark.parametrize("s", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_each_scenario_individually_valid(s):
    assert validate_scenario(s) == []
