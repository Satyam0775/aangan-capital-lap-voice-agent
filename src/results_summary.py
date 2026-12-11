"""Manual call log + results summary.

The voice-call results come ONLY from the human tester filling ``test-results/manual_call_log.csv`` after
real calls. This module never invents or infers a result: every row starts as NOT_RUN, and the summary
states plainly how many calls have actually been logged.
"""
from __future__ import annotations

import csv
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any, Dict, List

from .scenario_validator import ROOT, coverage_matrix, load_scenarios

LOG_PATH = ROOT / "test-results" / "manual_call_log.csv"
SUMMARY_PATH = ROOT / "reports" / "results_summary.md"
COLUMNS = [
    "scenario_id", "title", "priority", "language", "expected_outcome", "status", "observed_outcome",
    "prompt_version", "call_date", "recording_link", "transcript_link", "failures_or_notes",
]
STATUSES = {"NOT_RUN", "PASS", "FAIL", "PARTIAL"}


def init_log(scenarios: List[Dict[str, Any]], path: Path = LOG_PATH, force: bool = False) -> bool:
    """Create the log with every scenario NOT_RUN. Never overwrites tester data unless force=True."""
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for s in scenarios:
            w.writerow({
                "scenario_id": s["id"], "title": s["title"], "priority": s["priority"],
                "language": s["language_to_speak"], "expected_outcome": s["expected"]["outcome"],
                "status": "NOT_RUN", "observed_outcome": "", "prompt_version": "", "call_date": "",
                "recording_link": "", "transcript_link": "", "failures_or_notes": "",
            })
    return True


def read_log(path: Path = LOG_PATH) -> List[Dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def check_log(rows: List[Dict[str, str]]) -> List[str]:
    """Light integrity checks so the summary cannot be fooled by incomplete rows."""
    errs = []
    for r in rows:
        sid = r.get("scenario_id", "?")
        st = (r.get("status") or "").strip()
        if st not in STATUSES:
            errs.append(f"{sid}: status {st!r} not in {sorted(STATUSES)}")
        if st in {"PASS", "FAIL", "PARTIAL"}:
            if not (r.get("call_date") or "").strip():
                errs.append(f"{sid}: executed row needs call_date")
            if not (r.get("observed_outcome") or "").strip():
                errs.append(f"{sid}: executed row needs observed_outcome")
            if not ((r.get("transcript_link") or "").strip() or (r.get("recording_link") or "").strip()):
                errs.append(f"{sid}: executed row needs a transcript_link or recording_link as evidence")
    return errs


def build_summary(rows: List[Dict[str, str]], scenarios: List[Dict[str, Any]]) -> str:
    counts = Counter((r.get("status") or "NOT_RUN").strip() for r in rows)
    total = len(rows)
    executed = counts["PASS"] + counts["FAIL"] + counts["PARTIAL"]
    p1_ids = {s["id"] for s in scenarios if s["priority"] == 1}
    p1_rows = [r for r in rows if r["scenario_id"] in p1_ids]
    p1_done = sum(1 for r in p1_rows if r["status"] in {"PASS", "FAIL", "PARTIAL"})
    hindi_done = [r for r in rows if r["language"] == "Hindi" and r["status"] in {"PASS", "FAIL", "PARTIAL"}]

    out = [f"# Results Summary (generated {date.today().isoformat()})", ""]
    if executed == 0:
        out += [
            "> **No live voice calls have been logged.** Every scenario is NOT_RUN. Nothing in this report is a",
            "> test result of the deployed Retell agent. Run the manual calls in Retell, fill `test-results/manual_call_log.csv`,",
            "> then re-run `python -m src.cli summary`.", "",
        ]
    out += [
        "## Totals", "",
        f"- Scenarios in the plan: {total}",
        f"- Executed on Retell AI (logged by the tester): {executed}",
        f"- PASS: {counts['PASS']}  |  PARTIAL: {counts['PARTIAL']}  |  FAIL: {counts['FAIL']}  |  NOT_RUN: {counts['NOT_RUN']}",
        f"- Priority-1 calls done: {p1_done} of {len(p1_rows)}",
        f"- Hindi calls executed: {len(hindi_done)} (the assignment needs at least 1)",
    ]
    if executed:
        out.append(f"- Pass rate among executed calls: {counts['PASS'] / executed:.0%}")
    out += ["", "## Per-scenario status", "",
            "| ID | Pri | Lang | Expected | Status | Observed | Evidence |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        ev = r.get("transcript_link") or r.get("recording_link") or ""
        out.append(f"| {r['scenario_id']} | {r['priority']} | {r['language']} | {r['expected_outcome']} | "
                   f"{r['status']} | {r.get('observed_outcome') or ''} | {ev} |")
    fails = [r for r in rows if r["status"] in {"FAIL", "PARTIAL"}]
    out += ["", "## Failures and partial results", ""]
    if fails:
        for r in fails:
            out.append(f"- **{r['scenario_id']}** ({r['status']}): {r.get('failures_or_notes') or 'no note recorded'}")
    else:
        out.append("None logged.")
    out += ["", "## Rule coverage in the test plan (planned, not executed)", "",
            "| Rule tag | Scenarios |", "|---|---|"]
    for tag, ids in coverage_matrix(scenarios).items():
        out.append(f"| {tag} | {', '.join(ids)} |")
    out.append("")
    return "\n".join(out)


def write_summary(path: Path = SUMMARY_PATH, log_path: Path = LOG_PATH) -> str:
    scenarios = load_scenarios()
    init_log(scenarios, log_path)
    rows = read_log(log_path)
    errs = check_log(rows)
    if errs:
        raise ValueError("manual_call_log.csv problems:\n" + "\n".join(errs))
    text = build_summary(rows, scenarios)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return text
