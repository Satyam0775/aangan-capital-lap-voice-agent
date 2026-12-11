# Python test report

## Evidence separation

Python tests are offline tests of the supporting implementation. They do not execute Retell conversations and cannot
turn a dashboard result into a Python result. The supplied Retell evidence is recorded separately in
`docs/RETELL_AND_PYTHON_ALIGNMENT.md`.

## Test mapping

The new `tests/test_conversation_state.py` contains one traceable test for each requested condition:

| Case | Coverage |
|---|---|
| TC-01 to TC-04 | Qualified, agricultural, missing documents, cash-only income |
| TC-05 to TC-08 | Transfer, callback, not interested, joint ownership |
| TC-09 to TC-12 | 90-lakh cap acceptance/rejection and tenure boundaries |
| TC-13 to TC-15 | Out-of-order facts, multiple facts, ambiguous speech |
| TC-16 to TC-18 | New-LAP non-transfer, EMI-reduction transfer, missing handoff fields |

Existing parser, eligibility, prompt, scenario, CLI, configuration, and results tests remain in place.

## Final command set

```powershell
python -m pytest -v
python -m compileall -q src tests
python -m src.cli validate
python -m src.cli validate-config
python -m src.cli build-prompt
python -m src.cli summary
python -m pip check
```

The repository baseline before this scope cleanup was 325 passing tests. The final count is **307 passed** with no
failures, recorded in `test-results/pytest_output.txt`. Only tests for removed unused integration code were removed;
assignment-related tests were not weakened.
