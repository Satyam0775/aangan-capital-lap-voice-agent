# Retell prompt package

Retell AI is the selected voice-agent platform. The agent is a manually configured Conversation Flow Agent;
this directory documents the node-level prompts and transition guards, but it is not an API import package.

- Global prompt: `../system_prompt.md`; generate the dashboard-ready copy with `python -m src.cli build-prompt`.
- Welcome opening options: `../first_messages.md`.
- Node prompts and transition guards: `node_prompts.md`.
- Optional analysis prompt: `../post_call_analysis_prompt.md`, only if the dashboard exposes such a field.

The `{{name}}` placeholders are authoring placeholders. Map only the variables actually configured in the
Retell dashboard. Do not add agent IDs, phone numbers, API keys, or undocumented tools to this package.
