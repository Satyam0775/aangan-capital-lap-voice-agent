"""Structured offline conversation state for the Retell-supported LAP flow.

This is not a voice runtime, speech recognizer, Retell API client, or keyword-only agent. It stores the facts and
history extracted by the platform/prompt layer, then delegates eligibility precedence to ``src.eligibility``.
The Retell dashboard remains the source of truth for the live conversation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .eligibility import Decision, Reason, Outcome, evaluate


@dataclass
class ConversationState:
    """A small state ledger that prevents already-known answers from being discarded or re-asked."""

    answers: Dict[str, Any] = field(default_factory=dict)
    history: List[Tuple[str, str]] = field(default_factory=list)
    transfer_signal: bool = False
    callback_time: Optional[str] = None
    callback_requested: bool = False
    not_interested: bool = False
    accepts_max_amount: Optional[bool] = None

    def record_turn(self, speaker: str, text: str) -> None:
        """Keep a transcript ledger without interpreting or logging secrets."""
        if not speaker or not text:
            raise ValueError("speaker and text are required")
        self.history.append((speaker, text))

    def record_answers(self, answers: Mapping[str, Any]) -> None:
        """Merge extracted facts, retaining the latest explicit correction and ignoring no values silently."""
        if not isinstance(answers, Mapping):
            raise TypeError("answers must be a mapping")
        for key, value in answers.items():
            if value is not None:
                self.answers[key] = value

    def mark_callback(self, callback_time: Optional[str] = None) -> None:
        self.callback_requested = True
        if callback_time:
            self.callback_time = callback_time

    def mark_transfer(self) -> None:
        self.transfer_signal = True

    def mark_not_interested(self) -> None:
        self.not_interested = True

    def decide(self) -> Decision:
        """Return the current route, preserving transfer precedence and the eligibility handoff gate."""
        effective = {key: value for key, value in self.answers.items() if value is not None}
        if self.transfer_signal:
            return Decision(Outcome.TRANSFER, Reason.EXISTING_LOAN_OR_EMI_REDUCTION,
                            effective_answers=effective)
        if self.not_interested:
            return Decision(Outcome.NOT_INTERESTED, Reason.CUSTOMER_NOT_INTERESTED,
                            effective_answers=effective)
        if self.callback_requested:
            return Decision(Outcome.CALLBACK_SCHEDULED, Reason.CALLBACK_REQUESTED,
                            effective_answers=effective)
        return evaluate(self.answers, accepts_max_amount=self.accepts_max_amount)
