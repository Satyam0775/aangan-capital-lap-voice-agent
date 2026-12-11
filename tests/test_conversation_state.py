"""Traceable acceptance tests for the Python supporting implementation (not live Retell tests)."""

from src.conversation_state import ConversationState
from src.eligibility import Outcome, Reason, evaluate
from src.parsers import detect_transfer_signal, parse_tenure_years

L = 100_000


def complete(**overrides):
    answers = {
        "property_type": "residential", "ownership": "sole", "original_documents": True,
        "loan_amount_inr": 50 * L, "occupation": "salaried", "income_mode": "bank",
        "market_value_inr": 80 * L, "tenure_years": 10,
    }
    answers.update(overrides)
    return answers


def test_tc01_qualified_customer():
    assert evaluate(complete()).outcome == Outcome.HANDOFF


def test_tc02_agricultural_property():
    assert evaluate({"property_type": "agricultural"}).reason == Reason.AGRICULTURAL_PROPERTY


def test_tc03_original_documents_unavailable():
    assert evaluate({"original_documents": False}).reason == Reason.NO_ORIGINAL_DOCUMENTS


def test_tc04_cash_only_income():
    assert evaluate({"occupation": "self_employed", "income_mode": "cash"}).reason == Reason.CASH_INCOME


def test_tc05_existing_property_loan_balance_transfer():
    state = ConversationState()
    state.mark_transfer()
    assert state.decide().outcome == Outcome.TRANSFER


def test_tc06_busy_customer_callback():
    state = ConversationState()
    state.mark_callback("tomorrow 11:00 AM")
    assert state.decide().outcome == Outcome.CALLBACK_SCHEDULED
    assert state.callback_time == "tomorrow 11:00 AM"


def test_tc07_not_interested():
    state = ConversationState()
    state.mark_not_interested()
    assert state.decide().outcome == Outcome.NOT_INTERESTED


def test_tc08_joint_ownership_is_eligible():
    assert evaluate(complete(ownership="joint")).outcome == Outcome.HANDOFF


def test_tc09_ninety_lakh_accepts_seventy_five_lakh():
    decision = evaluate(complete(loan_amount_inr=90 * L), accepts_max_amount=True)
    assert decision.outcome == Outcome.HANDOFF
    assert decision.effective_answers["loan_amount_inr"] == 75 * L


def test_tc10_ninety_lakh_rejects_seventy_five_lakh():
    assert evaluate(complete(loan_amount_inr=90 * L), accepts_max_amount=False).outcome == Outcome.OVER_LIMIT_DECLINED


def test_tc11_tenure_below_three_years():
    assert evaluate(complete(tenure_years=2)).outcome == Outcome.DISQUALIFIED


def test_tc12_tenure_above_fifteen_years():
    assert evaluate(complete(tenure_years=20)).outcome == Outcome.DISQUALIFIED


def test_tc13_out_of_order_answers():
    state = ConversationState()
    state.record_answers({"tenure_years": 10, "loan_amount_inr": 40 * L})
    assert state.decide().next_question == 1
    state.record_answers({"property_type": "residential", "ownership": "joint"})
    assert state.decide().next_question == 3


def test_customer_correction_replaces_earlier_answer():
    state = ConversationState()
    state.record_answers({"property_type": "agricultural"})
    assert state.decide().outcome == Outcome.DISQUALIFIED
    state.record_answers({"property_type": "residential"})
    assert state.decide().next_question == 2


def test_tc14_multiple_details_in_one_response():
    state = ConversationState()
    state.record_answers({"property_type": "commercial", "ownership": "sole", "original_documents": True})
    decision = state.decide()
    assert decision.next_question == 4
    assert len(state.answers) == 3


def test_tc15_unclear_or_imperfect_utterance_is_not_guessed():
    assert parse_tenure_years("fifteen or fifty years?") is None


def test_tc16_new_lap_does_not_trigger_transfer():
    state = ConversationState()
    state.record_answers(complete())
    assert state.decide().outcome == Outcome.HANDOFF


def test_tc17_emi_reduction_triggers_transfer():
    assert detect_transfer_signal("I want to reduce my current EMI") is True


def test_tc18_missing_details_prevent_qualification():
    decision = evaluate({"property_type": "residential", "ownership": "sole"})
    assert decision.outcome == Outcome.CONTINUE
    assert not decision.ends_call
