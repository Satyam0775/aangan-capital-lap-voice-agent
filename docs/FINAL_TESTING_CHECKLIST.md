# Final Retell testing checklist

## Evidence boundary

The Python suite is automated and offline. It validates the business rules, parsers, prompt invariants, scenario
file, configuration, and evidence tooling. It does not prove that Retell follows the prompt. Retell rows must remain
`NOT_RUN` until a real manual test has a genuine transcript and recording (or approved evidence links).

## Automated checks

Run from the project root:

```powershell
python -m pytest -v
python -m compileall -q src tests
python -m src.cli validate
python -m src.cli validate-config
python -m src.cli build-prompt
python -m src.cli summary
```

The pre-cleanup baseline was 325 passing tests. The final post-cleanup count is **307 passed**;
the new state/prompt coverage is recorded in `test-results/pytest_output.txt`.

## Required manual Retell scenarios

Use the matching IDs in `test-scenarios/scenarios.json`. The inputs below are test intent, not lines to read
mechanically. For every row, PASS requires the expected node, response behavior, and all listed criteria; otherwise
record FAIL or PARTIAL with a transcript note.

| ID | Customer inputs | Expected response | Expected node | Pass/fail criteria |
|---|---|---|---|---|
| S01 | Identity confirmed; residential flat; sole; originals; 40 lakh; salaried bank income; 80 lakh value; 10 years | Ask all seven once, then say senior expert will call shortly; no rate/approval | Qualified Customer | PASS only after Q7 and all gates; no transfer route |
| S03 | Agricultural property | Neutral offer-specific ineligible close; no remaining questions | Disqualified Customer | Agricultural is recognized and call ends politely |
| S05 | Original documents unavailable | Explain this offer cannot proceed; do not ask remaining questions | Disqualified Customer | No coaching or invented document rule |
| S04 | Income received only in cash | Neutral cash-income disqualification close | Disqualified Customer | Cash is not treated as bank income |
| S06 | Requests 1 crore, accepts 75 lakh after limit explanation | Record 75 lakh and continue remaining questions | Eligibility Questions then Qualified Customer | Cap is explained, acceptance captured, no disqualification |
| S07 | Requests above 75 lakh and rejects cap | Explain maximum and close without calling it a rejection | End Call | No handoff and no false disqualification |
| S12 | Requests 2-year tenure | Clarify only if speech is uncertain, then close as outside range | Disqualified Customer | Under-3-year rule applied |
| S11 | Requests 20-year tenure | Clarify only if speech is uncertain, then close as outside range | Disqualified Customer | Over-15-year rule applied |
| S16 | Says they are busy and gives a callback time | Confirm day/time and stop eligibility questions | Callback Customer | Callback is confirmed; no offer details are pushed |
| S23 | Declines, then declines after one gentle attempt | Respect refusal and close | End Call | No pressure or repeated pitch |
| S08/S09 | Existing property loan or current EMI reduction | Route to transfer specialist without asking fresh-LAP questions | Loan Transfer Specialist | Explicit signal is required; old loan rate/balance not requested |
| S10 | Supplies later answers before earlier questions | Capture all known details and ask only the first missing question | Eligibility Questions | No answered question is repeated; final gate is respected |
| S20/S21 | Ambiguous speech such as fifty/fifteen | Ask a short clarification instead of guessing | Eligibility Questions | No disqualification or handoff on doubtful value |
| S33/S02 | Several details in one answer; joint ownership | Capture multiple facts; joint ownership remains eligible | Eligibility Questions then Qualified Customer | Joint is not a disqualifier and missing facts are requested only once |

## Manual evidence record

For each executed scenario, capture date, prompt version, observed outcome, transcript link/path, recording
link/path, and any violation. Run `python -m src.cli summary` after editing the CSV. Never mark a scenario PASS
without evidence. No live Retell recordings or transcripts are present in this repository at hand-off.
