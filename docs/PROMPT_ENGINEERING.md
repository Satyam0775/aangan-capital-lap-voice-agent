# Prompt engineering report

## Global prompt

`prompts/system_prompt.md` is the Retell global prompt source. `python -m src.cli build-prompt` writes the copy from
`## ROLE` onward to `prompts/system_prompt_paste_ready.txt`. The prompt contains these 11 context variables:

`company_name`, `customer_name`, `agent_name`, `agent_gender`, `current_date`, `current_day`, `current_time`,
`additional_context_from_rag`, `language_to_speak`, `conversation_history`, and `customer_utterance`.

They are authoring placeholders. The repository does not claim that Retell uses the same variable syntax or that RAG
is wired. `additional_context_from_rag` is a placeholder for dashboard/runtime context only.

## Retell node package

`prompts/retell/node_prompts.md` documents the seven dashboard nodes and their safe exits. The most important guard is
that Loan Transfer Specialist requires an explicit existing loan on the same property, balance transfer,
refinancing, property-loan top-up, or EMI reduction. A generic new-LAP request must remain in the fresh-loan flow.

## Evidence-driven improvement

The supplied TC-01 evidence was reported PASS but visibly repeated the tenure question after a duplicate market-value
message. The global prompt now has a duplicate-answer guard: keep an answered marker, acknowledge repeated facts, and
ask again only when a field is missing, ambiguous or explicitly corrected. This strengthens the dashboard prompt but
does not rewrite or claim to modify the Retell agent.

## Language and safety

The prompt retains English, Hindi and Hinglish handling, strict agent gender, numbers spoken in words, no sensitive
identifiers, no approval/rate/fee promises, no coaching, and no invented eligibility criteria.
