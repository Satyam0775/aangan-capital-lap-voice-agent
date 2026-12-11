"""Command line entry point.

    python -m src.cli validate        # validate test scenarios against the reference rules
    python -m src.cli build-prompt    # write prompts/system_prompt_paste_ready.txt and lint the prompt
    python -m src.cli init-log        # create test-results/manual_call_log.csv (never overwrites)
    python -m src.cli summary         # write reports/results_summary.md from the manual log
    python -m src.cli eval '{"property_type":"agricultural"}'   # try the reference rules
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .eligibility import evaluate
from .prompt_tools import lint_prompt, write_paste_ready
from .results_summary import init_log, write_summary
from .scenario_validator import load_scenarios, validate_all
from .config_validator import validate_config


def _load_answers(raw: str):
    """Load an answer object from inline JSON, stdin ('-'), or an @file path."""
    if raw == "-":
        payload = sys.stdin.read()
    elif raw.startswith("@"):
        payload = Path(raw[1:]).read_text(encoding="utf-8")
    else:
        payload = raw
    try:
        answers = json.loads(payload)
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(f"invalid JSON input: {exc}") from exc
    if not isinstance(answers, dict):
        raise ValueError("answers JSON must be an object")
    return answers


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="aangan-lap")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("build-prompt")
    sub.add_parser("init-log")
    sub.add_parser("summary")
    sub.add_parser("validate-config", help="validate agent-config/agent_settings.yaml")
    ev = sub.add_parser("eval")
    ev.add_argument("answers_json", help="inline JSON, '-' for stdin, or '@path.json'")
    ev.add_argument("--transfer", action="store_true")
    ev.add_argument("--accepts-max", choices=["yes", "no"])
    args = p.parse_args(argv)

    if args.cmd == "validate":
        sc = load_scenarios()
        errs = validate_all(sc)
        if errs:
            print("\n".join(errs))
            return 1
        print(f"OK: {len(sc)} scenarios valid and consistent with the reference rules")
        return 0
    if args.cmd == "build-prompt":
        body = write_paste_ready()
        problems = lint_prompt(body)
        print(f"wrote prompts/system_prompt_paste_ready.txt ({len(body):,} characters)")
        if problems:
            print("\n".join("LINT: " + x for x in problems))
            return 1
        print("prompt lint OK")
        return 0
    if args.cmd == "init-log":
        created = init_log(load_scenarios())
        print("created test-results/manual_call_log.csv" if created else "log already exists; left untouched")
        return 0
    if args.cmd == "summary":
        print(write_summary())
        return 0
    if args.cmd == "validate-config":
        errors = validate_config()
        if errors:
            print("\n".join(errors))
            return 1
        print("OK: agent_settings.yaml is valid")
        return 0
    if args.cmd == "eval":
        accepts = {"yes": True, "no": False, None: None}[args.accepts_max]
        try:
            answers = _load_answers(args.answers_json)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        d = evaluate(answers, transfer_signal=args.transfer, accepts_max_amount=accepts)
        print(json.dumps({"outcome": d.outcome.value, "reason": d.reason.value if d.reason else None,
                          "next_question": d.next_question, "missing_fields": d.missing_fields}, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
