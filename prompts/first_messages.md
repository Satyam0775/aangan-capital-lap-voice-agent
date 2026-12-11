# Greeting / Welcome Node opening options for the Retell Conversation Flow Agent

Use the appropriate opening text in the Retell Welcome Node or first-message setting configured for this agent.
Confirm placeholder support in the dashboard before relying on runtime variables.
The greeting must NOT mention the loan offer; identity is verified first (see system prompt STAGE A).

Pick the variant that matches `language_to_speak` and `agent_gender`. If the platform cannot switch the
greeting by variable, create one agent per language/gender combination, or leave the greeting empty and
let the system prompt open the call.

## English (any gender)
Hello, this is {{agent_name}} from {{company_name}}. Am I speaking with {{customer_name}}?

## Hindi - female agent
नमस्ते, मैं {{company_name}} से {{agent_name}} बोल रही हूँ। क्या मेरी बात {{customer_name}} जी से हो रही है?

## Hindi - male agent
नमस्ते, मैं {{company_name}} से {{agent_name}} बोल रहा हूँ। क्या मेरी बात {{customer_name}} जी से हो रही है?

## Notes
- Time-of-day greetings ("good morning") are left to the system prompt, which knows `current_time`.
- Do not put the offer in the greeting; a third party might answer.
