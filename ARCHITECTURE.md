# BudgetPilot 2.0 architecture

```mermaid
flowchart TD
Mic --> Transcript --> Review
Keyboard --> Review
Review --> Flask
Flask --> Session --> Graph
Graph --> Gemini --> Plan
Plan --> Preview --> Approval --> Ledger
Ledger --> SQLite
Graph --> MiniLM --> Chroma
SQLite --> Verification --> Response
Chroma --> Evidence --> Response
Response --> Dashboard
Response --> Speech
```

Browser speech recognition or a short MediaRecorder clip produces editable input. Record with Gemini sends WebM to /transcribe. The model never posts a transaction directly. A reviewed request goes to the same graph as typed text. Speech synthesis is optional.

The Python agent uses tool schemas and Pydantic validation. Ledger amounts are integer hundredths. Remaining budget equals allowance minus expenses. Balance also excludes savings already set aside. Free funds exclude upcoming bills and the remaining goal. Divide positive free funds by days including today, rounding down. Survival can replace commitments with explicit scenario totals. What-if changes only a calculation.

Budget Guardian checks the configured warning percentage, upcoming bills, savings pace, day spending against the reconstructed day opening limit, and a 25% increase over the previous full month. Insights estimates essential spending by category and shows the range across active days. These are educational indicators.

Implementation details are in LANGGRAPH_WORKFLOW.md, RAG_PIPELINE.md and DATABASE_SCHEMA.md.

