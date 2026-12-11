# Aangan Capital LAP business rules

The Python evaluator is a deterministic reference for the rules below. Retell's dashboard flow and global prompt
remain the live conversational implementation.

| Rule | Python implementation | Expected route |
|---|---|---|
| Residential, Commercial, Industrial | `property_type` accepted by `evaluate` | Continue |
| Agricultural | `Reason.AGRICULTURAL_PROPERTY` | `DISQUALIFIED` |
| Sole or Joint ownership | Both are accepted; no joint disqualification | Continue |
| Original documents available | `original_documents=True` continues; `False` fails | `DISQUALIFIED` when unavailable |
| Amount up to 75 lakh | `MAX_LOAN_INR = 7_500_000` | Continue |
| Amount above 75 lakh | Returns `OVER_LIMIT_PROMPT` until explicit acceptance/rejection | Accept caps to 75 lakh; reject ends without qualification |
| Salaried or Self-Employed + Bank income | Both occupation categories accepted with `income_mode="bank"` | Continue |
| Cash-only income | `Reason.CASH_INCOME` | `DISQUALIFIED` |
| Market value | Required field only; never compared to loan amount | Continue when captured |
| Tenure 3-15 years inclusive | `MIN_TENURE_YEARS` and `MAX_TENURE_YEARS` | Continue inside range; disqualify outside |
| Existing property loan / balance transfer / refinance / top-up / EMI reduction | Explicit transfer signal, separate from fresh-LAP evaluation | `TRANSFER` |
| Busy or later-call request | `ConversationState.mark_callback()` | `CALLBACK_SCHEDULED` |
| Not interested | `ConversationState.mark_not_interested()` | `NOT_INTERESTED` |
| Final qualification | All seven fields present and all criteria pass | `HANDOFF` |

## Precedence

An explicit transfer signal wins over eligibility failures because it is a different flow. Callback and not-interested
are terminal conversational choices in the structured state wrapper. Otherwise the evaluator applies disqualification,
amount-cap handling, missing-question order, and the final handoff gate.

The Python code does not infer approval, rates, fees, minimum property value, credit score, age, location, or loan-to-
value rules.
