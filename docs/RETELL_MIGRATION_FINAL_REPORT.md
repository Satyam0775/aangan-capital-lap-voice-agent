# Retell AI implementation final report

## Outcome

Retell AI is the selected platform and the Aangan Capital Conversation Flow Agent is configured manually in the
Retell dashboard. This repository intentionally contains no Retell client, server, credentials, or call-initiating
integration. It contains the prompt and offline supporting implementation required by the assignment.

## Included implementation

- Complete global system prompt and paste-ready copy.
- Welcome, eligibility, qualified, disqualified, callback, loan-transfer, and end-call node guidance.
- Seven-question eligibility logic with the ₹75 lakh amount limit and three-to-fifteen-year tenure rule.
- English/Hindi response guidance, identity protection, clarification behavior, and handoff guard.
- Python eligibility engine, conservative parsers, conversation-state ledger, scenario validator, configuration
  validator, CLI, results summary tool, and automated regression tests.
- 45 assignment scenarios and the available Retell screenshots, transcripts, index, and test-results files.

## Evidence boundary

The supplied Retell evidence covers TC01–TC07. The TC08–TC14 matrix is included at
`docs/RETELL_TEST_EVIDENCE_TC08_TC14.md`; those rows remain `NEEDS REVIEW` until matching evidence is supplied.
No recording or transcript is invented. Offline Python tests validate the supporting implementation only and do not
prove dashboard behavior.

## Validation

After removing unused external-integration code, the final suite contains **307 passing tests**. Prompt lint,
45-scenario validation, YAML validation, Python compilation, and dependency checks also pass.

## Remaining manual work

Apply and save the prompt/node configuration in the Retell dashboard, run synthetic or self-consented voice tests,
capture genuine evidence, and update `test-results/manual_call_log.csv` and the summary. Review consent, recording,
data-retention, data-residency, and do-not-call requirements before any production use.
