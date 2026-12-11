# Retell and Python alignment

## Responsibility boundary

| Area | Retell dashboard | Python repository |
|---|---|---|
| Live voice agent | Global prompt, nodes, transitions and runtime behavior | Not executed |
| Eligibility rules | Prompt implementation | Deterministic `evaluate()` reference |
| Conversation state | Dashboard conversation history and node state | Offline `ConversationState` ledger for tests/support |
| Speech/transcript interpretation | Retell runtime | Conservative parser examples; no speech recognizer |
| Prompt design | Manual copy into dashboard | Source prompt, node prompt package and lint checks |
| Recordings/transcripts | Dashboard evidence | Local folders/CSV accept owner-supplied genuine evidence only |
| Retell API | Not used by this project | No Retell API client, credentials, or identifiers |

## Supplied Retell evidence

The evidence package contains a 7-page transcript PDF, a 9-page screenshot PDF, `Screenshot_Index.txt`, and
`Retell_Test_Results.txt`. The tester reported 7/7 PASS:

- TC-01 qualified customer: all seven questions and senior-expert follow-up; however, the transcript/screenshot
  records one repeated tenure question and does not visibly show the Qualified Customer node.
- TC-02 agricultural and TC-03 original documents: reported disqualified; TC-03 final reply is truncated.
- TC-04 cash income: reported disqualified; the customer line/reply is partially clipped in the evidence.
- TC-05 balance transfer: transfer reply and transition are visible, but destination node name is not expanded.
- TC-06 callback: reported Callback Customer, but the supplied screenshot shows the later End Call selector and
  does not evidence the callback-node transition; the screenshot wording also differs from the written brief.
- TC-07 not interested: End Call tool entry is visible.

These are useful Retell evidence artifacts, but the limitations above remain. They are not counted as Python test
passes, and the evidence files were not altered.

## No invented integration

The Python project supports prompt preparation, deterministic rules, parser examples, state-ledger tests and evidence
logging. It does not publish, activate, call, fetch, or modify the Retell agent.
