# BudgetPilot 2.0
A Voice-Enabled Agentic AI Financial Assistant Using LangGraph and Retrieval-Augmented Generation

A student's cash balance can hide unpaid bills and savings commitments. BudgetPilot records spending and estimates daily room after reserves. Review proposed changes, compare scenarios and inspect cited educational passages. This release runs on localhost only.

## Windows PowerShell

In this project folder use Python 3.12. On the configured computer the .pilot environment and local model already exist. Start with the last command there.

```powershell
python -m venv .pilot
.\.pilot\Scripts\python.exe -m pip install -r requirements.txt
.\.pilot\Scripts\python.exe knowledge.py
.\.pilot\Scripts\python.exe app.py
```

Visit http://127.0.0.1:5160 and choose Open student demo. Settings resets only the current fictional profile. Registered accounts persist locally. The app creates tables automatically. Back up pilot.sqlite3, its checkpoint file and .knowledge together. The legacy importer is optional and handles v1 expenses only.

## Configuration
Set environment variables in Windows before launch. No key belongs in source. GEMINI_API_KEY enables planning and optional audio. GEMINI_MODEL defaults to gemini-3.1-flash-lite. Check account quotas before running live evaluations. PILOT_PORT defaults to 5160. PILOT_DB defaults to pilot.sqlite3. PILOT_INDEX defaults to .knowledge. Always pair each database with a distinct index directory. PILOT_K defaults to 4 and PILOT_SIM to 0.35. The ONNX MiniLM encoder is fixed for compatibility.

If the library fails, check network access for the first download and install the pinned tokenizer. If the port is occupied check the running URL. Server restarts sign users out. Sign back into a registered account to recover an unexpired approval. Use manual tools if Gemini is unavailable and type if dictation fails. Currency changes labels only.

## Tests
Run .\\.pilot\\Scripts\\python.exe -m pytest -q and .\\.pilot\\Scripts\\python.exe benchmark.py. Add --live to the second command to send fictional prompts to Gemini. Use a separate clean PILOT_INDEX when running the benchmark with temporary accounts.

See [demo](DEMO_GUIDE.md), [architecture](ARCHITECTURE.md), [graph](LANGGRAPH_WORKFLOW.md), [retrieval](RAG_PIPELINE.md), [tools](API_AND_TOOLS.md), [database](DATABASE_SCHEMA.md), [security](SECURITY.md), [results](EVALUATION_REPORT.md), [viva](VIVA_QUESTIONS.md) and [attribution](ORIGINALITY.md). Earlier reports and the upstream README describe older releases.


## Temporary presentation server
For an invite-only classroom session, run the configured Python interpreter with presentation.py. It starts Waitress on loopback port 5159 using presentation.sqlite3 and .presentation. Run cloudflared tunnel --url http://127.0.0.1:5159 in a separate terminal. Append /?join= followed by the contents of .invitation to the generated HTTPS address. Share only with intended guests. Anyone with the link can use the configured Gemini quota. Stop both processes after the presentation. Each restart generates a new invitation. Use fictional data only. The docs folder is a separate, limited static preview.

## Cloud deployment
[Set up the laptop-independent classroom service](CLOUD.md) using render.yaml and external PostgreSQL. The cloud profile uses ranked text retrieval instead of local vector search.

## Classroom accuracy update

Use digits for each amount, including spoken transcripts. Check the edited text before sending. An expense amount must appear in the request and each price can be used once. The interpreter can still misunderstand quantities and categories, so review proposals. Calendar reporting uses Pakistan time (UTC+5). Historical entries are unchanged. Timeouts and transient Gemini errors receive bounded retries before any writes. A failed request may need manual entry.

The library expands vocabulary for recurring budgeting topics. Both retrieval engines use the same topic vocabulary. The 15 labeled queries used to tune ranking are regression checks, not an independent accuracy estimate.
