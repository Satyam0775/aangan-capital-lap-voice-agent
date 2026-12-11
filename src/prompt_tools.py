"""Helpers for the system prompt: produce the paste-ready text and lint it."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List

from .scenario_validator import ROOT

PROMPT_PATH = ROOT / "prompts" / "system_prompt.md"
PASTE_READY_PATH = ROOT / "prompts" / "system_prompt_paste_ready.txt"

# Variables mandated by section 4 of the assignment PDF.
REQUIRED_VARIABLES = [
    "company_name", "customer_name", "agent_name", "agent_gender", "current_date", "current_day",
    "current_time", "additional_context_from_rag", "language_to_speak", "conversation_history",
    "customer_utterance",
]

# Phrases/numbers that must survive any prompt edit (rule drift guard).
REQUIRED_SNIPPETS = [
    "75,00,000", "seventy-five lakh", "3 years", "15 years", "Residential", "Commercial", "Industrial",
    "Agricultural", "Sole", "Joint", "ORIGINAL", "Cash", "Bank", "senior loan expert", "loan transfer",
    "HANDOFF GATE", "STATE LEDGER", "LOW-CONFIDENCE RULE", "ABSOLUTE RULES",
    "Duplicate-answer guard", "repeated transcript message",
]


def extract_paste_ready(text: str) -> str:
    """Drop the authoring notes above '## ROLE'. Everything from '## ROLE' is the prompt."""
    idx = text.find("## ROLE")
    if idx == -1:
        raise ValueError("'## ROLE' heading not found in system_prompt.md")
    return text[idx:].rstrip() + "\n"


def write_paste_ready(src: Path = PROMPT_PATH, dst: Path = PASTE_READY_PATH) -> str:
    body = extract_paste_ready(src.read_text(encoding="utf-8"))
    dst.write_text(body, encoding="utf-8")
    return body


def lint_prompt(text: str) -> List[str]:
    problems: List[str] = []
    for v in REQUIRED_VARIABLES:
        if "{{" + v + "}}" not in text:
            problems.append(f"variable {{{{{v}}}}} missing")
    for s in REQUIRED_SNIPPETS:
        if s not in text:
            problems.append(f"required snippet missing: {s!r}")
    used = set(re.findall(r"\{\{\s*([a-zA-Z_]+)\s*\}\}", text))
    extra = used - set(REQUIRED_VARIABLES)
    if extra:
        problems.append(f"undeclared variables used: {sorted(extra)}")
    for q in range(1, 8):
        if not re.search(rf"^{q}\. [A-Z ]+ - ", text, re.M):
            problems.append(f"question {q} definition not found in THE 7 QUESTIONS")
    if re.search(r"(?i)\b(api[_-]?key|secret|password\s*[:=]|bearer\s+[a-z0-9]{10,})", text.split("## ABSOLUTE RULES")[0]):
        problems.append("possible credential in prompt header")
    return problems
