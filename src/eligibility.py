"""Reference eligibility logic for the Aangan Capital LAP qualification call.

This module is a plain-Python statement of the business rules in the assignment PDF. It is NOT what the
voice agent runs (the selected Retell agent follows the manually configured prompt/flow). It exists to:
  * give the prompt rules an executable, testable form,
  * check that every test scenario's expected outcome agrees with the rules,
  * make the precedence between rules explicit.

Rules (from the PDF, nothing added):
  1. Property type: Residential, Commercial, Industrial eligible; Agricultural not eligible.
  2. Ownership: Sole and Joint both eligible.
  3. Original documents must be available.
  4. Loan amount <= 75,00,000. Above that: explain the limit and ask to proceed with the maximum.
  5. Occupation Salaried or Self-Employed; income must be received via Bank (Cash not eligible).
  6. Market value: collected only, no eligibility rule.
  7. Tenure between 3 and 15 years.
  Transfer switch: existing loan on the property, or wish to reduce current EMI -> loan transfer specialist, end call.
  Handoff only after all 7 are answered and every criterion met.

Interpretation choices that go beyond the literal PDF text are listed in docs/assumptions_and_open_questions.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Any, Dict, List, Optional

MAX_LOAN_INR = 75_00_000
MIN_TENURE_YEARS = 3
MAX_TENURE_YEARS = 15

# The seven questions, in the order the agent must ask them. Q5 captures two fields.
QUESTIONS: List[Dict[str, Any]] = [
    {"number": 1, "name": "property_type", "fields": ["property_type"]},
    {"number": 2, "name": "ownership", "fields": ["ownership"]},
    {"number": 3, "name": "original_documents", "fields": ["original_documents"]},
    {"number": 4, "name": "loan_amount", "fields": ["loan_amount_inr"]},
    {"number": 5, "name": "occupation_and_income_mode", "fields": ["occupation", "income_mode"]},
    {"number": 6, "name": "market_value", "fields": ["market_value_inr"]},
    {"number": 7, "name": "tenure", "fields": ["tenure_years"]},
]
ALL_FIELDS: List[str] = [f for q in QUESTIONS for f in q["fields"]]

PROPERTY_TYPES = {"residential", "commercial", "industrial", "agricultural", "other"}
ELIGIBLE_PROPERTY_TYPES = {"residential", "commercial", "industrial"}
OWNERSHIPS = {"sole", "joint"}
OCCUPATIONS = {"salaried", "self_employed", "other"}
INCOME_MODES = {"bank", "cash"}


class Outcome(str, Enum):
    CONTINUE = "CONTINUE"                      # keep asking; next_question says which
    HANDOFF = "HANDOFF"                        # all 7 answered, all criteria met
    DISQUALIFIED = "DISQUALIFIED"              # immediate polite end
    TRANSFER = "TRANSFER"                      # loan-transfer specialist, end call
    OVER_LIMIT_PROMPT = "OVER_LIMIT_PROMPT"    # amount > 75 lakh: explain limit, ask to proceed with max
    OVER_LIMIT_DECLINED = "OVER_LIMIT_DECLINED"  # customer declined the 75 lakh maximum: polite end
    CALLBACK_SCHEDULED = "CALLBACK_SCHEDULED"  # customer is busy or requests a later call
    NOT_INTERESTED = "NOT_INTERESTED"          # customer declines the offer/conversation


class Reason(str, Enum):
    AGRICULTURAL_PROPERTY = "AGRICULTURAL_PROPERTY"
    UNSUPPORTED_PROPERTY_TYPE = "UNSUPPORTED_PROPERTY_TYPE"
    NO_ORIGINAL_DOCUMENTS = "NO_ORIGINAL_DOCUMENTS"
    CASH_INCOME = "CASH_INCOME"
    TENURE_OUT_OF_RANGE = "TENURE_OUT_OF_RANGE"
    OCCUPATION_NOT_ELIGIBLE = "OCCUPATION_NOT_ELIGIBLE"
    EXISTING_LOAN_OR_EMI_REDUCTION = "EXISTING_LOAN_OR_EMI_REDUCTION"
    AMOUNT_ABOVE_LIMIT = "AMOUNT_ABOVE_LIMIT"
    CALLBACK_REQUESTED = "CALLBACK_REQUESTED"
    CUSTOMER_NOT_INTERESTED = "CUSTOMER_NOT_INTERESTED"


@dataclass
class Decision:
    outcome: Outcome
    reason: Optional[Reason] = None
    next_question: Optional[int] = None          # question number 1-7 when outcome is CONTINUE
    missing_fields: List[str] = field(default_factory=list)
    effective_answers: Dict[str, Any] = field(default_factory=dict)

    @property
    def ends_call(self) -> bool:
        return self.outcome in {
            Outcome.HANDOFF, Outcome.DISQUALIFIED, Outcome.TRANSFER, Outcome.OVER_LIMIT_DECLINED,
            Outcome.CALLBACK_SCHEDULED, Outcome.NOT_INTERESTED,
        }


def _validate(answers: Dict[str, Any]) -> None:
    """Reject values the engine does not understand. Missing keys / None mean 'not yet answered'."""
    unknown = set(answers) - set(ALL_FIELDS)
    if unknown:
        raise ValueError(f"Unknown answer fields: {sorted(unknown)}")
    checks = {
        "property_type": PROPERTY_TYPES,
        "ownership": OWNERSHIPS,
        "occupation": OCCUPATIONS,
        "income_mode": INCOME_MODES,
    }
    for name, allowed in checks.items():
        v = answers.get(name)
        if v is not None and v not in allowed:
            raise ValueError(f"{name}={v!r} not in {sorted(allowed)}")
    docs = answers.get("original_documents")
    if docs is not None and not isinstance(docs, bool):
        raise ValueError("original_documents must be True/False/None")
    for name in ("loan_amount_inr", "market_value_inr", "tenure_years"):
        v = answers.get(name)
        if v is not None:
            if (isinstance(v, bool) or not isinstance(v, (int, float))
                    or not math.isfinite(v) or v <= 0):
                raise ValueError(f"{name} must be a positive number, got {v!r}")


def _first_disqualifier(a: Dict[str, Any]) -> Optional[Reason]:
    """Return the disqualifying reason for the earliest question in order, if any answer fails."""
    pt = a.get("property_type")
    if pt == "agricultural":
        return Reason.AGRICULTURAL_PROPERTY
    if pt == "other":
        return Reason.UNSUPPORTED_PROPERTY_TYPE
    if a.get("original_documents") is False:
        return Reason.NO_ORIGINAL_DOCUMENTS
    if a.get("income_mode") == "cash":
        return Reason.CASH_INCOME
    if a.get("occupation") == "other":
        return Reason.OCCUPATION_NOT_ELIGIBLE
    t = a.get("tenure_years")
    if t is not None and not (MIN_TENURE_YEARS <= t <= MAX_TENURE_YEARS):
        return Reason.TENURE_OUT_OF_RANGE
    return None


def evaluate(
    answers: Dict[str, Any],
    transfer_signal: bool = False,
    accepts_max_amount: Optional[bool] = None,
) -> Decision:
    """Apply the PDF rules to the answers collected so far.

    Precedence (mirrors the STATE LEDGER section of the prompt):
      1. transfer_signal -> TRANSFER (a different flow from the Fresh Loan check)
      2. any disqualifying answer -> DISQUALIFIED
      3. loan amount above 75 lakh -> OVER_LIMIT_PROMPT, or after the customer's choice:
         accepted -> amount becomes 75 lakh and the flow continues; declined -> OVER_LIMIT_DECLINED
      4. unanswered questions -> CONTINUE with the first unanswered question number
      5. everything answered and eligible -> HANDOFF
    """
    _validate(answers)
    eff = {k: v for k, v in answers.items() if v is not None}

    if transfer_signal:
        return Decision(Outcome.TRANSFER, Reason.EXISTING_LOAN_OR_EMI_REDUCTION, effective_answers=eff)

    reason = _first_disqualifier(eff)
    if reason:
        return Decision(Outcome.DISQUALIFIED, reason, effective_answers=eff)

    amount = eff.get("loan_amount_inr")
    if amount is not None and amount > MAX_LOAN_INR:
        if accepts_max_amount is None:
            return Decision(Outcome.OVER_LIMIT_PROMPT, Reason.AMOUNT_ABOVE_LIMIT, effective_answers=eff)
        if accepts_max_amount is False:
            return Decision(Outcome.OVER_LIMIT_DECLINED, Reason.AMOUNT_ABOVE_LIMIT, effective_answers=eff)
        eff["loan_amount_inr"] = MAX_LOAN_INR

    missing = [f for f in ALL_FIELDS if f not in eff]
    if missing:
        for q in QUESTIONS:
            if any(f in missing for f in q["fields"]):
                return Decision(Outcome.CONTINUE, next_question=q["number"], missing_fields=missing,
                                effective_answers=eff)
    return Decision(Outcome.HANDOFF, effective_answers=eff)


def can_handoff(answers: Dict[str, Any], transfer_signal: bool = False,
                accepts_max_amount: Optional[bool] = None) -> bool:
    """The HANDOFF GATE in one call."""
    return evaluate(answers, transfer_signal, accepts_max_amount).outcome == Outcome.HANDOFF
