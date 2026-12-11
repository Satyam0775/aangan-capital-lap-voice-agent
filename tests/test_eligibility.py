import math

import pytest

from src.eligibility import (
    MAX_LOAN_INR, Outcome, Reason, can_handoff, evaluate,
)

L = 100_000


def full(**kw):
    base = dict(property_type="residential", ownership="sole", original_documents=True,
                loan_amount_inr=40 * L, occupation="salaried", income_mode="bank",
                market_value_inr=80 * L, tenure_years=10)
    base.update(kw)
    return base


# ---- happy path and handoff gate -------------------------------------------------------------
def test_all_seven_answered_and_eligible_hands_off():
    d = evaluate(full())
    assert d.outcome == Outcome.HANDOFF and d.ends_call


def test_normal_qualified_flow_is_not_transfer_without_explicit_signal():
    d = evaluate(full(), transfer_signal=False)
    assert d.outcome == Outcome.HANDOFF
    assert d.reason is None


@pytest.mark.parametrize("field", ["property_type", "ownership", "original_documents", "loan_amount_inr",
                                   "occupation", "income_mode", "market_value_inr", "tenure_years"])
def test_handoff_blocked_when_any_answer_missing(field):
    a = full()
    del a[field]
    d = evaluate(a)
    assert d.outcome == Outcome.CONTINUE and field in d.missing_fields
    assert not can_handoff(a)


def test_questions_asked_in_pdf_order():
    assert evaluate({}).next_question == 1
    assert evaluate({"property_type": "residential"}).next_question == 2
    assert evaluate({"property_type": "residential", "ownership": "joint"}).next_question == 3
    # out of order: tenure given first, next unanswered is still Q1
    assert evaluate({"tenure_years": 10}).next_question == 1
    # Q5 is only complete when BOTH occupation and income mode are known
    a = {"property_type": "residential", "ownership": "sole", "original_documents": True,
         "loan_amount_inr": 30 * L, "occupation": "salaried"}
    assert evaluate(a).next_question == 5
    assert "income_mode" in evaluate(a).missing_fields


def test_out_of_order_answers_skip_answered_questions():
    a = {"ownership": "sole", "loan_amount_inr": 35 * L, "occupation": "salaried"}
    d = evaluate(a)
    assert d.next_question == 1  # property type still unanswered
    a["property_type"] = "residential"
    d = evaluate(a)
    assert d.next_question == 3  # Q1, Q2, Q4 done; docs is next
    a["original_documents"] = True
    d = evaluate(a)
    assert d.next_question == 5 and d.missing_fields[0] == "income_mode"


# ---- Q1 property type ------------------------------------------------------------------------
@pytest.mark.parametrize("pt", ["residential", "commercial", "industrial"])
def test_eligible_property_types(pt):
    assert evaluate(full(property_type=pt)).outcome == Outcome.HANDOFF


def test_agricultural_disqualifies_immediately_even_with_nothing_else_asked():
    d = evaluate({"property_type": "agricultural"})
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.AGRICULTURAL_PROPERTY


def test_unsupported_property_type_not_eligible():
    d = evaluate({"property_type": "other"})
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.UNSUPPORTED_PROPERTY_TYPE


# ---- Q2 ownership ----------------------------------------------------------------------------
@pytest.mark.parametrize("own", ["sole", "joint"])
def test_both_ownerships_eligible(own):
    assert evaluate(full(ownership=own)).outcome == Outcome.HANDOFF


# ---- Q3 documents ----------------------------------------------------------------------------
def test_no_original_documents_disqualifies():
    d = evaluate({"original_documents": False})
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.NO_ORIGINAL_DOCUMENTS


# ---- Q4 amount -------------------------------------------------------------------------------
def test_limit_constant_is_75_lakh():
    assert MAX_LOAN_INR == 7_500_000


@pytest.mark.parametrize("amount", [1, 10 * L, 75 * L - 1, 75 * L])
def test_amounts_up_to_and_including_75_lakh_ok(amount):
    assert evaluate(full(loan_amount_inr=amount)).outcome == Outcome.HANDOFF


@pytest.mark.parametrize("amount", [75 * L + 1, 80 * L, 10_000_000, 25_000_000])
def test_amount_above_limit_prompts_not_disqualifies(amount):
    d = evaluate(full(loan_amount_inr=amount))
    assert d.outcome == Outcome.OVER_LIMIT_PROMPT and d.reason == Reason.AMOUNT_ABOVE_LIMIT
    assert not d.ends_call


def test_over_limit_accepted_caps_amount_and_continues_to_handoff():
    d = evaluate(full(loan_amount_inr=10_000_000), accepts_max_amount=True)
    assert d.outcome == Outcome.HANDOFF
    assert d.effective_answers["loan_amount_inr"] == 75 * L


def test_over_limit_accepted_but_questions_remaining_continues():
    a = {"property_type": "residential", "ownership": "sole", "original_documents": True,
         "loan_amount_inr": 10_000_000}
    d = evaluate(a, accepts_max_amount=True)
    assert d.outcome == Outcome.CONTINUE and d.next_question == 5


def test_over_limit_declined_ends_without_disqualification():
    d = evaluate(full(loan_amount_inr=20_000_000), accepts_max_amount=False)
    assert d.outcome == Outcome.OVER_LIMIT_DECLINED and d.ends_call
    assert d.outcome != Outcome.DISQUALIFIED


# ---- Q5 occupation and income ----------------------------------------------------------------
@pytest.mark.parametrize("occ", ["salaried", "self_employed"])
def test_both_occupations_eligible_with_bank_income(occ):
    assert evaluate(full(occupation=occ, income_mode="bank")).outcome == Outcome.HANDOFF


@pytest.mark.parametrize("occ", ["salaried", "self_employed"])
def test_cash_income_disqualifies(occ):
    d = evaluate(full(occupation=occ, income_mode="cash"))
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.CASH_INCOME


def test_cash_income_disqualifies_before_remaining_questions():
    d = evaluate({"occupation": "self_employed", "income_mode": "cash"})
    assert d.outcome == Outcome.DISQUALIFIED


def test_neither_salaried_nor_self_employed_not_eligible():
    d = evaluate(full(occupation="other"))
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.OCCUPATION_NOT_ELIGIBLE


# ---- Q6 market value: no rule ----------------------------------------------------------------
@pytest.mark.parametrize("mv", [1, 5 * L, 80 * L, 100 * 10_000_000])
def test_market_value_has_no_eligibility_rule_even_below_loan_amount(mv):
    assert evaluate(full(market_value_inr=mv, loan_amount_inr=70 * L)).outcome == Outcome.HANDOFF


# ---- Q7 tenure -------------------------------------------------------------------------------
@pytest.mark.parametrize("t", [3, 3.0, 5, 10, 14.9, 15, 15.0])
def test_tenure_within_3_to_15_inclusive(t):
    assert evaluate(full(tenure_years=t)).outcome == Outcome.HANDOFF


@pytest.mark.parametrize("t", [0.5, 1, 2, 2.99, 15.01, 15.5, 16, 20, 30])
def test_tenure_outside_range_disqualifies(t):
    d = evaluate(full(tenure_years=t))
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.TENURE_OUT_OF_RANGE


# ---- transfer --------------------------------------------------------------------------------
def test_transfer_signal_ends_flow_at_any_point():
    for partial in ({}, {"property_type": "residential"}, full()):
        d = evaluate(partial, transfer_signal=True)
        assert d.outcome == Outcome.TRANSFER and d.ends_call
        assert d.reason == Reason.EXISTING_LOAN_OR_EMI_REDUCTION


def test_transfer_takes_precedence_over_disqualifier_and_over_limit():
    assert evaluate({"property_type": "agricultural"}, transfer_signal=True).outcome == Outcome.TRANSFER
    assert evaluate(full(loan_amount_inr=2 * 10_000_000), transfer_signal=True).outcome == Outcome.TRANSFER


# ---- precedence and multiple failures --------------------------------------------------------
def test_disqualifier_beats_over_limit():
    d = evaluate(full(loan_amount_inr=10_000_000, income_mode="cash"))
    assert d.outcome == Outcome.DISQUALIFIED and d.reason == Reason.CASH_INCOME


def test_earliest_question_reason_reported_when_several_fail():
    d = evaluate(full(property_type="agricultural", income_mode="cash", tenure_years=30))
    assert d.reason == Reason.AGRICULTURAL_PROPERTY


# ---- input validation ------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [
    {"property_type": "villa"}, {"ownership": "shared"}, {"income_mode": "cheque"}, {"occupation": "doctor"},
    {"original_documents": "yes"}, {"loan_amount_inr": -5}, {"loan_amount_inr": 0}, {"tenure_years": True},
    {"tenure_years": "ten"}, {"unknown_field": 1},
])
def test_invalid_inputs_rejected(bad):
    with pytest.raises(ValueError):
        evaluate(bad)


def test_none_means_not_answered():
    d = evaluate({"property_type": None, "tenure_years": None})
    assert d.outcome == Outcome.CONTINUE and d.next_question == 1


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_non_finite_numbers_are_rejected(bad):
    with pytest.raises(ValueError):
        evaluate({"loan_amount_inr": bad})
