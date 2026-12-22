# Attribution and scope

Based on [SpendWise AI by Syed Saifuddin](https://github.com/syed-saifuddin7/SpendWise-AI), main at 6c08a0d. Preserve [PolyForm Noncommercial 1.0.0](LICENSE) and [the historical MIT notice](LICENSE-MIT-v1.0) for v1.0. The original README is in SPENDWISE.md.

The original Next.js frontend, Supabase migrations, native wrappers and cloud AI routes remain in the checkout. SpendWise already offered transaction management, categories, goals, analytics, alerts and confirmed AI actions. Its v1.1-dev db.py is retained as legacy_db.py and used to read expenses for the local importer.

BudgetPilot is a separate local Python application in the same repository. Its new code supplies the Flask interface, account ledger, approval replay, Gemini tool declarations, voice review workflow, student allowance rules, survival allocations, hypothetical comparisons, alert calculations and evaluation suite. It does not connect to the original Supabase accounts. Wallet transfers, receipt scanning, offline sync and recurring schedules remain upstream features.


## BudgetPilot 2.0 additions
The local edition now adds LangGraph orchestration and checkpoint approval, ONNX MiniLM retrieval over Chroma, ten original student lessons, personal library controls, hybrid answers, graph event timings, Guardian rules, health indicators and retrieval benchmarks. The earlier voice controls now feed the graph. The original SpendWise licenses remain unchanged.
