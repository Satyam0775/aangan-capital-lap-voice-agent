# Retell AI platform setup

## Current status

Retell AI is the selected platform. The owner has already created a Retell Conversation Flow Agent with these
nodes: Welcome Node, Eligibility Questions, Qualified Customer, Disqualified Customer, Callback Customer, Loan
Transfer Specialist, and End Call. This repository does not contain the agent ID, phone number, recording, transcript,
or a Retell API integration.

## Manual dashboard checklist

1. Open the existing Aangan Capital LAP agent in the Retell dashboard; do not create a second agent for this package.
2. Confirm the agent is configured for Hindi (India) and that the English/Hindi behavior in the global prompt is
   preserved.
3. Paste the output of `python -m src.cli build-prompt` from `prompts/system_prompt_paste_ready.txt` into the
   global prompt area.
4. Configure the Welcome Node opening from `prompts/first_messages.md`.
5. Apply the node prompts and transition guards from `prompts/retell/node_prompts.md` and
   `docs/RETELL_CONVERSATION_FLOW.md`.
6. Confirm the knowledge-base content comes from `agent-config/knowledge_base_sample.md`. Use only synthetic or
   self-consented test data.
7. Verify how the dashboard maps runtime variables. The `{{name}}` syntax in this repository is an authoring
   placeholder, not a claim about Retell's variable syntax.
8. Verify recording and transcript access in the dashboard before testing. Do not assume a public link exists.
9. Save the flow and run the manual checklist. Do not publish, activate, purchase credits, or place calls as part
   of this repository change.

## Integration boundary

No Retell API integration or Retell environment variables are implemented or required. Never paste a Retell
credential, agent ID, phone number, or recording link into source code or prompt text.

## Evidence to collect manually

For each executed scenario, save the genuine recording and transcript in the appropriate local folders (or record
the approved private/public evidence links), then update the matching CSV row with date, observed outcome,
prompt version, and evidence links. Leave unrun scenarios as `NOT_RUN`; do not infer a live result from a Python test.
