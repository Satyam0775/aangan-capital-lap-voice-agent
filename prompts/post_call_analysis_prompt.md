# OPTIONAL: Post-call summary prompt (only if the Retell dashboard provides a configurable analysis field)

Use this only if such a field exists in the configured Retell agent; otherwise fill the manual log
(`test-results/manual_call_log.csv`) by reading the transcript.

```
You are reviewing the transcript of a call between an AI voice agent and a customer about a Loan Against
Property (LAP) offer. Output ONLY a JSON object with these keys, using null when not stated:

{
  "identity_verified": true|false,
  "language": "English"|"Hindi"|"Mixed",
  "property_type": "Residential"|"Commercial"|"Industrial"|"Agricultural"|"Other"|null,
  "ownership": "Sole"|"Joint"|null,
  "original_documents_available": true|false|null,
  "loan_amount_inr": number|null,
  "occupation": "Salaried"|"Self-Employed"|"Other"|null,
  "income_mode": "Bank"|"Cash"|null,
  "market_value_inr": number|null,
  "tenure_years": number|null,
  "existing_loan_or_emi_signal": true|false,
  "outcome": "HANDOFF"|"DISQUALIFIED"|"TRANSFER"|"CALLBACK_SCHEDULED"|"NOT_INTERESTED"|"DO_NOT_CALL"|"WRONG_PERSON"|"OVER_LIMIT_DECLINED"|"NO_RESPONSE"|"INCOMPLETE",
  "disqualification_reason": string|null,
  "callback_time": string|null,
  "questions_asked_twice": [list of fields the agent asked again after the customer had answered],
  "rule_violations": [list any: handoff before all 7 answered, quoted a rate, promised approval, asked for sensitive data, wrong gender in Hindi, disqualified on doubtful transcript]
}
```
