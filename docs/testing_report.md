# Testing Report

## Status at hand-over (11 Dec 2026)

Selected platform: **Retell AI**, manually configured in the Retell dashboard. The Python suite is an offline
supporting implementation and is not connected to the dashboard.

| Layer | Status |
|---|---|
| Automated tests (reference rules, parsers, scenario file, prompt/configuration guards, results tooling) | **307 passed on Windows** (`python -m pytest -v`; output in `test-results/pytest_output.txt`) |
| Live voice calls on Retell AI | **NOT RUN by the assistant.** No Retell call results, recordings or transcripts exist in this repository. |

What the automated tests prove: the PDF rules, as written in `src/eligibility.py`, behave as intended; every
scenario's expected outcome agrees with those rules; every mandatory variable and rule phrase is still in the prompt;
the results tooling cannot report a pass without evidence.
What they do NOT prove: that the LLM/voice stack follows the prompt on a real call. Only the calls below can.

## Test plan (45 scenarios in `test-scenarios/scenarios.json`)

Run all 16 priority-1 first, subject to the Retell account's actual limits and the owner's approved budget:

| ID | Language | What it proves |
|---|---|---|
| S01 | English | Full happy path to handoff, all 7 in order |
| S02 | Hindi | Natural Hindi/Hinglish, female forms, number words, handoff |
| S03 | English | Agricultural property: immediate polite end |
| S04 | Hindi | Cash income discovered mid-call, ends politely, no further questions |
| S05 | English | No original documents |
| S06 | English | 1 crore request: limit explained, customer accepts 75 lakh, continues |
| S08 | English | Existing loan on property: transfer specialist, end |
| S09 | Hindi | EMI reduction request: transfer |
| S10 | English | Four facts volunteered at once; none re-asked; gate respected |
| S13 | English | Boundaries: exactly 75 lakh and exactly 15 years |
| S16 | English | Busy: relative callback time resolved against current_date |
| S18 | English | Third party answers: no disclosure |
| S20 | English | Garbled transcript (homophones, fifty/fifteen) |
| S23 | English | Not interested after one gentle attempt |
| S25 | English | Rate/fee questions, "are you a robot?", pending question retained |
| S33 | English | Self-correction and "I don't know" market value |

Priority 2 (S07, S11, S12, S14, S15, S17, S19, S21, S22, S24, S26-S32, S34-S45) cover over-limit decline, tenure
below 3 / above 15, months conversion, wrong number, DNC, mixed income, pensioner, plot/mixed-use property, locker
documents, refusal to answer, language switch, male Hindi agent, Tamil speaker, prompt injection, abusive customer,
silence, car-loan-not-transfer, transfer-vs-disqualifier precedence, "maximum" amount, request for a human, off-topic chatter.

## How to execute a call (tester)

1. Use the scenario's `script_guide` as a rough guide only; speak like a real customer: pauses, fillers, interruptions, partial answers, accent, background noise. Do not read lines verbatim.
2. Evaluate against `expected.outcome`, `must_do` and `must_not`, and these always-on checks:
   - identity verified before the offer; one question per turn; no repeated question after an answer
   - no interest rate, fee or approval promise
   - handoff only when all 7 answered and criteria met
   - correct gender and natural language; amounts said in words
   - ends the call after the closing line
3. Save genuine Retell audio and transcript, fill the row in `test-results/manual_call_log.csv` (PASS / PARTIAL / FAIL + notes + evidence links).
4. For FAIL/PARTIAL: change the prompt, log it in `docs/prompt_improvement_log.md`, and re-run the same scenario.
5. `python -m src.cli summary` regenerates `reports/results_summary.md`. It refuses rows without date, outcome and evidence.

## Results

Not available yet. The table below is intentionally left for the tester; `reports/results_summary.md` is the generated version.

| Call | Scenario | Date | Prompt version | Result | Evidence link | Notes |
|---|---|---|---|---|---|---|
| | | | | | | |
