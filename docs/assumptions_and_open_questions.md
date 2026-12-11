# Assumptions, interpretations and open questions for Aangan Capital

The PDF is the source of truth. Where it is silent, the prompt makes a conservative choice, listed here so the
business owner can confirm or change it. None adds a numeric condition not in the PDF.

| # | Situation | PDF says | Choice in prompt v1.0 | Alternative to consider |
|---|---|---|---|---|
| 1 | Tenure outside 3-15 years | "must be between 3 and 15 years"; any non-matching answer disqualifies | Disqualify (after confirming a doubtful transcript). Agent states the offer's 3-15 year range | Let the customer re-choose a valid tenure, as the PDF allows for the amount |
| 2 | Customer declines the 75-lakh maximum | Explain limit, ask whether to proceed with the maximum | Polite close, offer available only up to 75 lakh; not called "disqualified" | Callback to a senior expert |
| 3 | Existing loan AND a disqualifier in the same breath | Transfer switch and disqualification both described | Transfer wins (it is a different flow from the Fresh Loan check) | Disqualify first |
| 4 | Retired / pensioner / homemaker / student / unemployed | Only Salaried and Self-Employed listed as eligible | Not eligible (after one clarifying question) | Route to human expert |
| 5 | Property fits none of the 3 types (e.g. religious building) | "Only Residential, Commercial and Industrial are eligible" | Not eligible after one clarification | Route to human expert |
| 6 | Residential plot of land | Residential = "house/flat" | Classified by land use: residential plot -> Residential, agricultural -> not eligible | Treat plots as unsupported |
| 7 | Mixed income (bank + cash) | Income "must be received via Bank" | Ask whether the main income is received in the bank; mostly cash -> not eligible | Define a threshold |
| 8 | Originals exist but are in a locker / another city | "Original Documents available" | Available if the customer can produce them; photocopies/lost/with a third party -> not available | Stricter "in hand now" |
| 9 | Originals held by a lender because property is mortgaged | Existing loan on property -> transfer | Transfer, not a documents disqualification | |
| 10 | Customer refuses a mandatory question | Handoff only after all 7 answered | One re-ask, then callback/polite end; never hand off | |
| 11 | Market value | Collect only | No rule, not compared to loan amount | |
| 12 | After being told "not eligible", customer changes the answer | Not specified | Not re-opened, except an immediate correction made before the notice finishes. Doubtful answers are confirmed first | Allow re-evaluation |
| 13 | Customer mentions a loan that is not on the property (car, personal) | Only an existing loan on the property triggers transfer | Not a trigger; clarify if unclear | |
| 14 | Do-not-call request | Not covered | Apologise, note, end. Actual list update needs a human/compliance process | |
| 15 | Hindi script | "Hindi" | Devanagari with common English loan terms in Latin letters | Roman Hinglish if the TTS prefers |

## Compliance flags (route to Legal/Compliance before production use)

- This is an outbound consumer-finance call: calling-consent / do-not-disturb registry rules (India: TRAI; US: TCPA
  if ever used there), recording disclosure, and consumer-fairness rules apply. The prompt avoids promising approval,
  quoting rates, or coaching answers, but it is not a legal review.
- The agent says "pre-approved offer" per the PDF while also saying a senior expert completes the process. Wording on
  "pre-approved" should be confirmed by Compliance to avoid being misleading.
- The agent states it is an AI if sincerely asked. Whether to disclose AI up front (e.g. in the greeting) is a policy decision.
- Vendor data location: confirm Retell's current data residency, retention and recording terms before production.
  Company policy says customer data stays in US data centers. Use synthetic data only; do not send any client data
  until Security/Legal clear the vendor.
