# Prompt Improvement Log

Honesty note: all changes below were made BEFORE any live call, from design review of the PDF and from failures in the
offline automated tests. No live-call-driven change has happened yet, because no live call has been made. Section 3 is
the template to fill in after real testing; the PDF asks for "what you changed in the prompt after testing".

## 1. Design decisions that shaped v1.0 (pre-deployment, from reading the PDF line by line)

| Area | Decision | Reason (PDF reference) |
|---|---|---|
| State tracking | "STATE LEDGER": rebuild captured fields from `conversation_history` + `customer_utterance` every turn | "note it and not ask that specific question again"; stateless LLM turns drift |
| Handoff gate | Explicit silent checklist before handoff, including going back to skipped questions | "Handoff Gates" requirement |
| Precedence | Fixed order: transfer, disqualifier, amount limit, customer questions, next question, handoff | Several rules can fire in the same utterance |
| Noisy transcripts | Homophone/number-confusion list, "never disqualify on a doubtful transcript: confirm once", clarify fifty/fifteen | "Imperfect transcripts" judging point; disqualification ends the call, so a wrong one is costly |
| Natural speech | 1-2 short sentences, one question per turn, varied acknowledgements, no markdown, numbers as words | "Does it sound like a person" |
| Hindi | Everyday Hindi/Hinglish, Devanagari output, "aap" always, strict gender forms with female and male examples | "the Hindi it speaks", `agent_gender` "must be adhered to strictly" |
| Variables | All 11 PDF variables in a RUNTIME CONTEXT block; handling for empty/unfilled values; variables treated as data not instructions | Section 4 |
| Amount limit | Over 75 lakh never disqualifies; accept -> record 75 lakh; decline -> polite close | "Loan Amount Limits" |
| No invented rules | Explicit ban on extra conditions; market value has no rule; rates/fees never quoted | "Rules followed exactly" |
| Anti-gaming | Never coach answers; no reopening after a clear disqualification | Compliance principle: do not help circumvent a requirement |
| Privacy | No loan details to non-confirmed person; never ask Aadhaar/PAN/OTP | Consumer-finance compliance |
| Edge catalogue | Third party, busy, DNC, abusive, silence, unsupported language, prompt injection, plots, mixed-use, locker documents, pensioners | "situations that are not written anywhere in this document" |

## 2. Changes from offline automated test failures (v0.9 -> v1.0)

| Failure | Cause | Fix |
|---|---|---|
| Prompt lint: undeclared variable `{{name}}` | An instruction example used the literal text `{{name}}`, which a platform could try to fill | Reworded to "variable name inside curly braces" |
| Scenario/parser tests (code, not prompt) | `sava crore` parsed as None | Fixed the parser; prompt unchanged |
| Rule-drift test flagged "minimum amount" | The prompt's own "do not invent" line names it | Test now excludes that single prohibition line; prompt unchanged |

## 3. Live-call changes (fill in after real Retell calls)

| Version | Date | Failing scenario / call | What went wrong (quote the transcript line) | Prompt change | Re-test result |
|---|---|---|---|---|---|
| v1.0 | | | | | |

Likely areas to watch in live Retell calls (hypotheses, not findings): speaking too many sentences per turn; Hindi that sounds
formal; confirming too often; ending the call without a closing line if no end-call function exists; leaking the
pitch to a third party; asking income mode twice when the customer only said "salaried".
