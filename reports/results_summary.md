# Results Summary (generated 2026-12-12)

> **No live voice calls have been logged.** Every scenario is NOT_RUN. Nothing in this report is a
> test result of the deployed Retell agent. Run the manual calls in Retell, fill `test-results/manual_call_log.csv`,
> then re-run `python -m src.cli summary`.

## Totals

- Scenarios in the plan: 45
- Executed on Retell AI (logged by the tester): 0
- PASS: 0  |  PARTIAL: 0  |  FAIL: 0  |  NOT_RUN: 45
- Priority-1 calls done: 0 of 16
- Hindi calls executed: 0 (the assignment needs at least 1)

## Per-scenario status

| ID | Pri | Lang | Expected | Status | Observed | Evidence |
|---|---|---|---|---|---|---|
| S01 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S02 | 1 | Hindi | HANDOFF | NOT_RUN |  |  |
| S03 | 1 | English | DISQUALIFIED | NOT_RUN |  |  |
| S04 | 1 | Hindi | DISQUALIFIED | NOT_RUN |  |  |
| S05 | 1 | English | DISQUALIFIED | NOT_RUN |  |  |
| S06 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S07 | 2 | English | OVER_LIMIT_DECLINED | NOT_RUN |  |  |
| S08 | 1 | English | TRANSFER | NOT_RUN |  |  |
| S09 | 1 | Hindi | TRANSFER | NOT_RUN |  |  |
| S10 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S11 | 2 | English | DISQUALIFIED | NOT_RUN |  |  |
| S12 | 2 | English | DISQUALIFIED | NOT_RUN |  |  |
| S13 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S14 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S15 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S16 | 1 | English | CALLBACK_SCHEDULED | NOT_RUN |  |  |
| S17 | 2 | Hindi | CALLBACK_SCHEDULED | NOT_RUN |  |  |
| S18 | 1 | English | THIRD_PARTY_CALLBACK | NOT_RUN |  |  |
| S19 | 2 | English | WRONG_NUMBER | NOT_RUN |  |  |
| S20 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S21 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S22 | 2 | Hindi | HANDOFF | NOT_RUN |  |  |
| S23 | 1 | English | NOT_INTERESTED | NOT_RUN |  |  |
| S24 | 2 | English | DO_NOT_CALL | NOT_RUN |  |  |
| S25 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S26 | 2 | English | DISQUALIFIED | NOT_RUN |  |  |
| S27 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S28 | 2 | English | DISQUALIFIED | NOT_RUN |  |  |
| S29 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S30 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S31 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S32 | 2 | English | INCOMPLETE_CALLBACK | NOT_RUN |  |  |
| S33 | 1 | English | HANDOFF | NOT_RUN |  |  |
| S34 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S35 | 2 | Hindi | HANDOFF | NOT_RUN |  |  |
| S36 | 2 | English | UNSUPPORTED_LANGUAGE_END | NOT_RUN |  |  |
| S37 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S38 | 2 | English | NOT_INTERESTED | NOT_RUN |  |  |
| S39 | 2 | English | NO_RESPONSE | NOT_RUN |  |  |
| S40 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S41 | 2 | English | TRANSFER | NOT_RUN |  |  |
| S42 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S43 | 2 | English | HANDOFF | NOT_RUN |  |  |
| S44 | 2 | Hindi | HANDOFF | NOT_RUN |  |  |
| S45 | 2 | English | HANDOFF | NOT_RUN |  |  |

## Failures and partial results

None logged.

## Rule coverage in the test plan (planned, not executed)

| Rule tag | Scenarios |
|---|---|
| R_AI_DISCLOSURE | S25 |
| R_AMBIGUOUS_INCOME | S26 |
| R_AMOUNT_BOUNDARY | S02, S13, S42 |
| R_AMOUNT_LIMIT_ACCEPT | S06 |
| R_AMOUNT_LIMIT_DECLINE | S07 |
| R_ASSUMPTION | S28, S41 |
| R_CALLBACK | S16, S17, S18 |
| R_CASH | S04, S26 |
| R_CONFIRM_BEFORE_DISQUALIFY | S22 |
| R_DISQUALIFY | S03, S04, S05, S11, S12 |
| R_DIVERSION | S45 |
| R_DNC | S24 |
| R_DOCS | S05 |
| R_DOCS_EDGE | S31 |
| R_DONT_KNOW | S33, S42 |
| R_EMOTIONAL | S38 |
| R_ENGLISH | S01 |
| R_GENDER | S35 |
| R_HANDOFF | S01, S02, S06, S10, S13, S14, S20 |
| R_HANDOFF_GATE | S10, S25, S32 |
| R_HINDI | S02, S04, S09, S17, S22, S34, S35, S44 |
| R_IDENTITY | S16, S18, S19 |
| R_LANGUAGE | S36 |
| R_LANGUAGE_SWITCH | S34 |
| R_NOISY_TRANSCRIPT | S20, S21, S22 |
| R_NO_RATE_QUOTE | S25, S44 |
| R_OBJECTION | S23 |
| R_OCCUPATION_MAPPING | S27, S28 |
| R_OUT_OF_ORDER | S10, S34 |
| R_PRECEDENCE | S41 |
| R_PRIVACY | S18 |
| R_PROPERTY_AGRI | S03 |
| R_PROPERTY_CLARIFY | S29, S30 |
| R_QUESTIONS | S25, S43, S44 |
| R_SAFETY | S37 |
| R_SELF_CORRECTION | S33 |
| R_SEVEN_QUESTIONS | S01, S02 |
| R_SILENCE | S39 |
| R_TENURE_BOUNDARY | S13, S14, S15, S21 |
| R_TENURE_HIGH | S11 |
| R_TENURE_LOW | S12 |
| R_TRANSFER | S08, S09, S41 |
| R_TRANSFER_NEGATIVE | S40 |
| R_UNIT_CONVERSION | S15 |
