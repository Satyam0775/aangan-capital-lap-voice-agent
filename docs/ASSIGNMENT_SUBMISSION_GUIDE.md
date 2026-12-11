# Assignment submission guide

## What to submit

- Platform: **Retell AI**.
- The public GitHub repository URL, added by the owner only after reviewing the contents and commit history.
- The Python project and its full commit history, if the repository is published.
- `prompts/system_prompt_paste_ready.txt` as the global prompt and the node prompts in `prompts/retell/node_prompts.md`.
- Genuine Retell recordings and matching transcripts for the executed scenarios, with links that the evaluator can
  open according to the assignment's sharing requirements.
- `test-results/manual_call_log.csv` and the generated `reports/results_summary.md`.
- `docs/RETELL_MIGRATION_FINAL_REPORT.md` and the approach/limitations described there.

## Honest status at this hand-off

The Retell agent was configured manually by the owner, but this repository has no Retell API integration. The
assistant did not create, publish, activate, call, or inspect the Retell agent. Recordings, transcripts, screenshots,
public links, and manual pass results must be supplied by the owner; none may be fabricated from the Python tests.

## Before publishing

- Remove or exclude `.env`, credentials, private customer data, and unapproved recording/transcript files.
- Confirm `.gitignore` still excludes `.env`, virtual environments, caches, temporary logs, and private recordings.
- Review the Retell dashboard transition guards, especially the transfer route.
- Run the automated checks and record their actual output.
- Run only self-consented/synthetic manual tests within the approved budget. Do not purchase credits or call real
  customers.
- Add the public GitHub URL and evidence links only after testing them in a private window.
