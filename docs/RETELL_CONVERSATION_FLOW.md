# Retell AI conversation flow

## Nodes

| Node | Purpose | Allowed exits |
|---|---|---|
| Welcome Node | Identify the customer before revealing the offer | Eligibility Questions, Callback Customer, End Call |
| Eligibility Questions | Collect and evaluate the seven mandatory details | Qualified Customer, Disqualified Customer, Callback Customer, Loan Transfer Specialist, End Call |
| Qualified Customer | Explain the handoff without claiming approval | End Call |
| Disqualified Customer | Give a neutral, non-coaching close | End Call |
| Callback Customer | Confirm a callback time and stop the pitch | End Call |
| Loan Transfer Specialist | Route an explicit existing-property-loan/EMI case | End Call |
| End Call | Deliver the final short closing | terminal |

## Transition guards

Configure these conditions manually in the existing Retell flow. Exact dashboard control names may differ; the
semantic guard is the requirement.

| From | To | Condition |
|---|---|---|
| Welcome Node | Eligibility Questions | Identity confirmed and customer agrees to hear the offer/check |
| Welcome Node | Callback Customer | Customer is busy or gives a callback request |
| Welcome Node | End Call | Wrong person/number, do-not-call, unsupported language, or completed refusal |
| Eligibility Questions | Loan Transfer Specialist | Explicit existing loan on this same property, balance transfer, refinancing, top-up on that property, or current-EMI reduction |
| Eligibility Questions | Disqualified Customer | Agricultural/unsupported property, unavailable originals, cash income, unsupported occupation, or tenure outside 3-15 years |
| Eligibility Questions | Callback Customer | Customer is busy or cannot provide a mandatory detail after the permitted re-ask |
| Eligibility Questions | Qualified Customer | All seven details captured, all rules pass, amount is within/accepted at 75 lakh, and no transfer signal |
| Eligibility Questions | End Call | Customer declines the 75-lakh cap or completes another closing path |
| Qualified Customer | End Call | Handoff script is complete |
| Disqualified Customer | End Call | Neutral close is complete |
| Callback Customer | End Call | Callback details are confirmed |
| Loan Transfer Specialist | End Call | Specialist-routing script is complete |

## Investigation of the previous wrong route

The reference engine returns `HANDOFF` for a complete eligible answer set when `transfer_signal=False`. Its transfer
signal is a separate input and the parser tests cover positive and negative phrases. The prior Retell result that
entered Loan Transfer Specialist after seven ordinary answers is therefore not reproduced by the Python reference
logic; it is consistent with an overly broad dashboard transition or node prompt.

Make these manual dashboard changes:

1. Remove any transfer condition that matches a generic word such as `loan`, `property`, `EMI`, `bank`, or a
   completed eligibility flow by itself.
2. Require the customer to state that an existing loan is on the same property, or explicitly request balance
   transfer, refinancing, a property-loan top-up, or current-EMI reduction.
3. Keep the Qualified Customer transition behind an all-seven-answer handoff gate and an explicit absence of the
   transfer signal.
4. Preserve transfer precedence when the same utterance contains both an explicit transfer signal and a
   disqualifier; this is the reference rule and is covered by scenario S41.
5. Re-run the normal qualified scenario and S08/S09/S40/S41. Record each result only with a genuine Retell
   transcript and recording.

Python cannot modify or verify the saved Retell dashboard transition. The dashboard is the source of truth for the
live flow.
