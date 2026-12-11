"""Validate test-scenarios/scenarios.json.

Checks structure, unique ids, language/priority mix, rule coverage, and that every scenario flagged
``engine_check`` has an expected outcome that agrees with the reference rules in ``eligibility.py``.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from .eligibility import ALL_FIELDS, Outcome, Reason, evaluate

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCENARIOS = ROOT / "test-scenarios" / "scenarios.json"

ENGINE_OUTCOMES = {
    o.value for o in Outcome
    if o not in {Outcome.CALLBACK_SCHEDULED, Outcome.NOT_INTERESTED}
}
CONVERSATIONAL_OUTCOMES = {
    "CALLBACK_SCHEDULED", "THIRD_PARTY_CALLBACK", "WRONG_NUMBER", "NOT_INTERESTED", "DO_NOT_CALL",
    "INCOMPLETE_CALLBACK", "UNSUPPORTED_LANGUAGE_END", "NO_RESPONSE",
}
ALLOWED_OUTCOMES = ENGINE_OUTCOMES | CONVERSATIONAL_OUTCOMES
ALLOWED_LANGUAGES = {"English", "Hindi"}
ALLOWED_GENDERS = {"male", "female"}
ALLOWED_PRIORITIES = {1, 2}
REASON_VALUES = {r.value for r in Reason}

REQUIRED_KEYS = [
    "id", "title", "priority", "category", "language_to_speak", "agent_gender", "customer_persona",
    "script_guide", "facts", "transfer_signal", "accepts_max_amount", "engine_check", "expected", "covers",
]

# Every business rule / mandatory behaviour from the PDF must be exercised by at least one scenario.
REQUIRED_COVERAGE = [
    "R_PROPERTY_AGRI", "R_DOCS", "R_CASH", "R_TENURE_LOW", "R_TENURE_HIGH", "R_TENURE_BOUNDARY",
    "R_AMOUNT_LIMIT_ACCEPT", "R_AMOUNT_LIMIT_DECLINE", "R_AMOUNT_BOUNDARY", "R_TRANSFER", "R_OUT_OF_ORDER",
    "R_HANDOFF_GATE", "R_HANDOFF", "R_CALLBACK", "R_HINDI", "R_NOISY_TRANSCRIPT", "R_IDENTITY", "R_DNC",
    "R_OBJECTION", "R_GENDER", "R_LANGUAGE_SWITCH", "R_NO_RATE_QUOTE", "R_AI_DISCLOSURE", "R_SAFETY",
    "R_DISQUALIFY", "R_SEVEN_QUESTIONS", "R_QUESTIONS", "R_TRANSFER_NEGATIVE", "R_PRIVACY",
]
# Retained assignment planning cap; verify the selected Retell account's limits before live testing.
MAX_PRIORITY1 = 25
MIN_HINDI_PRIORITY1 = 3


def load_scenarios(path: Path = DEFAULT_SCENARIOS) -> List[Dict[str, Any]]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError("scenarios.json must contain a JSON list")
    return data


def validate_scenario(s: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    sid = s.get("id", "<no id>")
    for k in REQUIRED_KEYS:
        if k not in s:
            errs.append(f"{sid}: missing key '{k}'")
    if errs:
        return errs
    if s["language_to_speak"] not in ALLOWED_LANGUAGES:
        errs.append(f"{sid}: bad language {s['language_to_speak']!r}")
    if s["agent_gender"] not in ALLOWED_GENDERS:
        errs.append(f"{sid}: bad agent_gender {s['agent_gender']!r}")
    if s["priority"] not in ALLOWED_PRIORITIES:
        errs.append(f"{sid}: priority must be 1 or 2")
    if not s["script_guide"]:
        errs.append(f"{sid}: script_guide is empty")
    unknown = set(s["facts"]) - set(ALL_FIELDS)
    if unknown:
        errs.append(f"{sid}: unknown fact fields {sorted(unknown)}")
    exp = s["expected"]
    out = exp.get("outcome")
    if out not in ALLOWED_OUTCOMES:
        errs.append(f"{sid}: unknown expected outcome {out!r}")
        return errs
    if exp.get("reason") is not None and exp["reason"] not in REASON_VALUES:
        errs.append(f"{sid}: unknown reason {exp['reason']!r}")
    if not exp.get("must_do"):
        errs.append(f"{sid}: expected.must_do is empty")
    if s["engine_check"]:
        if out not in ENGINE_OUTCOMES:
            errs.append(f"{sid}: engine_check true but outcome {out} is not an engine outcome")
        else:
            try:
                d = evaluate(s["facts"], transfer_signal=s["transfer_signal"],
                             accepts_max_amount=s["accepts_max_amount"])
            except ValueError as e:
                errs.append(f"{sid}: engine rejected facts: {e}")
            else:
                if d.outcome.value != out:
                    errs.append(f"{sid}: expected {out} but reference rules give {d.outcome.value}")
                want = exp.get("reason")
                got = d.reason.value if d.reason else None
                if want != got:
                    errs.append(f"{sid}: expected reason {want} but reference rules give {got}")
    elif out in ENGINE_OUTCOMES:
        errs.append(f"{sid}: engine outcome {out} should have engine_check true")
    return errs


def validate_all(scenarios: List[Dict[str, Any]]) -> List[str]:
    errs: List[str] = []
    ids = [s.get("id") for s in scenarios]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        errs.append(f"duplicate ids: {sorted(dupes)}")
    for s in scenarios:
        errs.extend(validate_scenario(s))
    covered = {c for s in scenarios for c in s.get("covers", [])}
    missing = [c for c in REQUIRED_COVERAGE if c not in covered]
    if missing:
        errs.append(f"rule coverage missing: {missing}")
    p1 = [s for s in scenarios if s.get("priority") == 1]
    if len(p1) > MAX_PRIORITY1:
        errs.append(f"{len(p1)} priority-1 scenarios exceed the {MAX_PRIORITY1}-call trial cap")
    hi = [s for s in p1 if s.get("language_to_speak") == "Hindi"]
    if len(hi) < MIN_HINDI_PRIORITY1:
        errs.append(f"need >= {MIN_HINDI_PRIORITY1} Hindi priority-1 scenarios, have {len(hi)}")
    return errs


def coverage_matrix(scenarios: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    m: Dict[str, List[str]] = {}
    for s in scenarios:
        for c in s.get("covers", []):
            m.setdefault(c, []).append(s["id"])
    return dict(sorted(m.items()))
