# lap-voice-agent

## Aangan Capital LAP Voice Agent

Prompt-engineering and offline validation package for an Aangan Capital Loan Against Property voice agent built in
Retell AI. The live agent and conversation flow are configured in the Retell dashboard; this repository contains the
system prompt, flow documentation, assignment rules, supporting Python logic, tests, and available evidence.

The original assignment, “Prompt Engineer - Voice Agent Design (Aangan Capital LAP),” is the source of truth.

## Current status

- Retell AI is the selected platform and the agent is dashboard-configured.
- The system prompt covers identity confirmation, seven eligibility questions, English/Hindi behavior, objections,
  disqualification, callback, loan-transfer routing, the ₹75 lakh cap, and qualified-customer handoff.
- Python is an offline reference implementation. It is not connected to Retell and does not place calls.
- The supplied Retell evidence covers TC01–TC07. The later-test matrix is present at
  `docs/RETELL_TEST_EVIDENCE_TC08_TC14.md`; TC08–TC14 remain `NEEDS REVIEW` without matching artifacts.
- Automated Python result: **307 tests passed** after removing unused platform-integration code.
- No real customer calls, credentials, phone numbers, or paid operations are included.

## Quick start

From a clone of this repository:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -v
python -m src.cli validate
python -m src.cli validate-config
python -m src.cli build-prompt
python -m src.cli init-log
python -m src.cli summary

# Safe sample evaluation through stdin:
$answers = @{ property_type = "agricultural" } | ConvertTo-Json -Compress
$answers | python -m src.cli eval -
```

Python 3.9+ is supported. Runtime code uses the standard library; `pytest` and `PyYAML` are the only declared
development/configuration-validation dependencies.

## Assignment behavior

The seven checks are property type, ownership, original documents, requested amount, occupation/income source,
property market value, and tenure. The reference rules support Residential/Commercial/Industrial property, Sole or
Joint ownership, Salaried/Self-Employed customers with bank income, ₹75 lakh maximum handling, and tenure from
three through fifteen years.

The outcomes are:

- Qualified Customer: all seven answers pass and the customer accepts the applicable amount limit.
- Disqualified Customer: agricultural/unsupported property, unavailable originals, cash-only income, unsupported
  occupation, or tenure outside the allowed range.
- Callback Customer: the customer is busy or requests a later callback.
- Loan Transfer Specialist: an explicit existing loan on the same property, balance transfer, refinancing, property-
  loan top-up, or current-EMI-reduction request.
- End Call: refusal, wrong person, do-not-call request, or a completed closing path.

The prompt never promises approval, rates, fees, or an exact callback SLA; it does not request Aadhaar, PAN, OTP, or
other sensitive documents.

## Retell setup and evidence

1. Use `docs/RETELL_PLATFORM_SETUP.md` to inspect the manually configured flow.
2. Paste `prompts/system_prompt_paste_ready.txt` into the Retell global prompt.
3. Apply `prompts/retell/node_prompts.md` and the transition guards in `docs/RETELL_CONVERSATION_FLOW.md`.
4. Use only synthetic or self-consented testers and record genuine evidence in the manual log.

Available repository evidence includes `All_Retell_Screenshots.pdf`, `All_Conversation_Transcripts.pdf`,
`Screenshot_Index.txt`, and `Retell_Test_Results.txt`. No WAV recordings are present. Do not infer a Retell result
from a Python test.

## Repository map

| Path | Purpose |
|---|---|
| `prompts/` | Global prompt, paste-ready prompt, greetings, node prompts, and optional post-call prompt |
| `agent-config/` | Dashboard checklist, synthetic variables, and assignment knowledge-base text |
| `src/eligibility.py` | Typed business-rule evaluator and outcome precedence |
| `src/parsers.py` | Conservative amount, tenure, property, ownership, occupation, and income parsing |
| `src/conversation_state.py` | Offline answer ledger and conversational terminal outcomes |
| `src/scenario_validator.py` | Validation for 45 planned scenarios |
| `src/config_validator.py` | Validation for the dashboard checklist YAML |
| `src/cli.py` | Offline validation, prompt, log, summary, and evaluation commands |
| `tests/` | Automated tests for the supporting Python functionality |
| `test-scenarios/` | Assignment scenarios and expected outcomes |
| `docs/` | Setup, flow, business rules, testing, evidence, and submission guidance |

## Security and integration boundary

No API client, SDK, server, credential template, or external integration is required by this assignment. Retell
dashboard configuration is intentionally manual. `.env` files, virtual environments, caches, logs, credentials, and
real recordings are excluded by `.gitignore`.
