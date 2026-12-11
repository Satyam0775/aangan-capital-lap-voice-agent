# Architecture

Deliberately minimal: the product is a manually configured Retell AI Conversation Flow Agent. There is no
backend, database or Retell API integration in this project. The Python code validates rules, prompts and
test evidence offline.

## 1. Runtime (what runs on a call)

```mermaid
flowchart LR
    C([Customer phone / browser mic]) <-->|audio| V[Retell AI Conversation Flow Agent]
    V -->|speech-to-text transcript| L[Retell node/LLM runtime<br/>Global System Prompt v1.0]
    KB[(Knowledge base text<br/>agent-config/knowledge_base_sample.md)] -.-> L
    VAR[[Variables: company_name, customer_name, agent_name,<br/>agent_gender, current_date/day/time, language_to_speak,<br/>additional_context_from_rag, conversation_history,<br/>customer_utterance]] -.-> L
    L -->|reply text| T[Text-to-speech voice]
    T -->|audio| C
    V --> R[(Recording + transcript<br/>Retell dashboard/export)]
    L -->|outcome| H{{Outcome}}
    H --> HO[Handoff: senior loan expert calls back]
    H --> TR[Transfer: loan-transfer specialist contacts]
    H --> DQ[Polite not-eligible close]
    H --> CB[Callback time noted]
```

Retell dashboard details that are account- or plan-specific must be confirmed in the product: variable mapping,
recording/transcript export, end-call behavior, and any optional analysis field. No API endpoint is assumed.

## 2. Call state machine (what the prompt implements)

```mermaid
stateDiagram-v2
    [*] --> Identify
    Identify --> Callback: busy
    Identify --> ThirdParty: not the customer
    Identify --> Offer: identity confirmed
    ThirdParty --> [*]: no details shared, callback noted
    Callback --> [*]
    Offer --> NotInterested: refuses twice
    Offer --> Checklist: agrees
    NotInterested --> [*]
    state Checklist {
        [*] --> Q1_Property
        Q1_Property --> Q2_Ownership
        Q2_Ownership --> Q3_Documents
        Q3_Documents --> Q4_Amount
        Q4_Amount --> Q5_OccupationIncome
        Q5_OccupationIncome --> Q6_MarketValue
        Q6_MarketValue --> Q7_Tenure
        Q7_Tenure --> [*]
    }
    Checklist --> Transfer: existing loan on property / reduce EMI (any time)
    Checklist --> Disqualified: agri / no originals / cash / tenure outside 3-15 (any time)
    Checklist --> LimitCheck: amount above 75 lakh
    LimitCheck --> Checklist: customer accepts 75 lakh
    LimitCheck --> Declined: customer declines
    Checklist --> HandoffGate: all 7 answered
    HandoffGate --> Checklist: something skipped, go back and ask
    HandoffGate --> Handoff: all criteria met
    Transfer --> [*]
    Disqualified --> [*]
    Declined --> [*]
    Handoff --> [*]
```

Per-turn decision order (STATE LEDGER in the prompt): transfer signal, then disqualifier, then amount limit, then
customer questions/objections, then next unanswered question, then handoff gate.

## 3. Offline tooling (this repository)

```mermaid
flowchart TD
    P[prompts/system_prompt.md] -->|src.cli build-prompt| PR[system_prompt_paste_ready.txt]
    P -->|tests/test_prompt.py| LINT[Variable + rule drift checks]
    SC[test-scenarios/scenarios.json] -->|src.scenario_validator| ENG[src.eligibility reference rules]
    ENG -->|expected outcome agrees?| TS[tests/test_scenarios.py]
    SC -->|src.cli init-log| LOG[test-results/manual_call_log.csv<br/>all NOT_RUN]
    TESTER([Human tester, real Retell calls]) -->|fills in| LOG
    LOG -->|src.cli summary| REP[reports/results_summary.md]
    TESTER --> REC[recordings/audio, recordings/transcripts]
```

Plain-text fallback of section 1:

```
Customer <--audio--> Retell (STT -> Conversation Flow + Global Prompt + KB + variables -> TTS) --> Recording/Transcript
                                          |
                    HANDOFF | TRANSFER | NOT-ELIGIBLE | CALLBACK
```
