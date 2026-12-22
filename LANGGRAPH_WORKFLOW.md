# How a request runs

A voice transcript is editable text. Sending it and sending a typed prompt use the same agent endpoint. workflow.py compiles a StateGraph with a SQLite checkpointer. The thread key combines the authenticated account and a request UUID. The browser never chooses an account ID.

```mermaid
flowchart TD
Input --> Plan
Plan -->|transient provider failure| Retry --> Plan
Plan -->|lesson| Retrieve
Plan -->|financial or hybrid| Tools
Plan -->|greeting| Respond
Tools -->|preview changes| Approval
Approval -->|reject| Respond
Approval -->|approve| Execute
Execute --> Verify
Tools -->|read| Verify
Verify -->|hybrid| Retrieve
Verify -->|finance| Respond
Retrieve --> Respond
```

State includes objective, message, intent, validated calls, results, events, retry count, decision, evidence and answer. Gemini selects ordered financial tools. Some educational prompts route directly to local search. An advice request can run both routes. One planning retry is allowed for provider unavailability. Invalid arguments and missing information return a request error. No write runs on that path.

The interrupt occurs after validation against a copy. A new HTTP request loads the checkpoint and sends Command(resume=...). The server checks the owner, stored calls, expiry, version and preview. Execution updates one account inside the enclosing SQLite transaction. Verification reads it back. A rejected preview makes no ledger changes. Reloading offers the most recent unexpired pending request.

The timeline shows finished node durations and pending approval, not a live stream. Corrections use a saved expense reference checked against the previous graph checkpoint for agent-created entries. This is limited context, not a full conversational memory.

Reference: [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts).

