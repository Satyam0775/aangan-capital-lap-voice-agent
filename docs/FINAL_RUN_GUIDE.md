# Final run guide

Retell is configured manually in the dashboard. This guide runs the repository's offline prompt, configuration,
scenario, and eligibility checks; it does not edit the dashboard or initiate calls.

## Windows setup

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python --version
python -m pip --version
```

## Offline validation

```powershell
python -m pytest -v
python -m compileall -q src tests
python -m src.cli validate
python -m src.cli validate-config
python -m src.cli build-prompt
python -m src.cli init-log
python -m src.cli summary
```

The verified suite contains 307 passing tests after removal of unused external-integration code. The tests validate
the reference rules, parsers, prompt invariants, scenario file, configuration, and evidence tooling. They do not
prove that the Retell dashboard follows the prompt.

## Manual Retell run

1. Open the existing Aangan Capital Conversation Flow Agent in Retell.
2. Paste `prompts/system_prompt_paste_ready.txt` into the global prompt.
3. Apply `prompts/retell/node_prompts.md` and `docs/RETELL_CONVERSATION_FLOW.md`.
4. Link `agent-config/knowledge_base_sample.md` and confirm the dashboard's variable mapping.
5. Use synthetic or self-consented testers for the scenarios in `test-scenarios/scenarios.json`.
6. Save genuine transcripts/recordings only where approved, then update `test-results/manual_call_log.csv`.
7. Run `python -m src.cli summary`; leave unrun scenarios as `NOT_RUN`.

Do not claim a live outcome from an offline Python test. Do not add credentials, agent IDs, phone numbers, or private
customer data to the repository.
