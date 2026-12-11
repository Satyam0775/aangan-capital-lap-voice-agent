# Retell AI submission checklist

Mark an item only when it is really done. Items marked MANUAL cannot be done by the assistant.

## Done in this package
- [x] System prompt written with all 11 mandatory variables: `prompts/system_prompt.md` (paste-ready copy: `prompts/system_prompt_paste_ready.txt`)
- [x] Seven questions, disqualification, 75 lakh limit, 3-15 year tenure, transfer, handoff gate in the prompt
- [x] English and Hindi (both genders) handled in the prompt
- [x] Retell setup/flow documentation, variables sample, and knowledge-base text
- [x] Reference rules, parsers, scenario validator, results summary tool
- [x] 45 test scenarios; 325 automated tests passing on Windows
- [x] README, architecture diagram, testing report, improvement log, assumptions

- [ ] Open the existing Retell Conversation Flow Agent and apply the documented global/node prompts and transitions
- [ ] Confirm Retell Hindi (India) configuration, recording/transcript access, and runtime variable mapping
- [ ] Complete priority-1 calls (16), at least one in Hindi (three planned), acting like a real customer
- [ ] Save real audio to `recordings/audio/` and real transcripts to `recordings/transcripts/`
- [ ] Fill `test-results/manual_call_log.csv` truthfully; run `python -m src.cli summary`
- [ ] Update `docs/prompt_improvement_log.md` with what changed after Retell testing
- [ ] Upload audio + transcripts / call logs; set each link to "Anyone with the link can view"; test in a private window
- [ ] Paste public links below
- [ ] Write the short note: situations planned for, and what you changed after testing (use the improvement log)
- [ ] Submit the System Prompt text (`prompts/system_prompt_paste_ready.txt`)

## Public links (fill in)
| Call / scenario | Audio link | Transcript / log link |
|---|---|---|
| | | |

## Before submitting, double-check
- [ ] No real customer data, personal phone numbers, API keys or credentials in any file
- [ ] No paid Retell operation, phone purchase, or credit purchase was made without owner approval
- [ ] Tested links open without login
- [ ] At least one Hindi call is included
