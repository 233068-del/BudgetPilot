# BudgetPilot

A Windows-local student budget assistant built alongside [SpendWise](SPENDWISE.md). Record expenses, manage monthly limits, inspect Plotly charts, simulate purchases and reserve money for essential costs. Gemini can select multiple tools from one spoken or typed request. Review every proposed change before approving.

## Run on Windows

Open PowerShell in this directory with Python 3.12 installed.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5147 and choose **Open student demo** or create a local account. On the configured development PC, running python app.py directly uses the installed packages. Stop the console server with Ctrl+C. Use only one server at a time.

Set GEMINI_API_KEY in your Windows environment before starting for language commands. Keep it out of Git. GEMINI_MODEL defaults to gemini-3.1-flash-lite and is checked via the Google Gen AI SDK. Requests use your quota. The agent sends the prompt, currency, date and up to 30 recent expenses including any imported descriptions to Google. Manual tools work without an API key.

SQLite initializes pilot.sqlite3 automatically. PILOT_DB overrides its path. Keep backups private. Data and action logs are plaintext on disk. Demo sessions create separate persistent fictional records. Signing out loses access to that demo. Registered accounts persist across server restarts. Export JSON in Settings uses integer minor units. Currency settings relabel amounts without exchange conversion.

For a trusted v1 SQLite file, run python import_spendwise.py "C:\path\spendwise.db" in the configured environment. This creates a new account and copies expenses only. Unknown categories become Other and IDs are reassigned. Invalid dates or amounts stop the import. Set monthly limits and currency after signing in.

## Troubleshooting

If the port is occupied, check the running URL first. Reload after a stale version error. Check free disk space for storage errors. For Gemini errors check the key, quota and model access. If browser recognition fails use Windows+H in the command box or type. Browser dictation may require internet. A server restart signs everyone out.

See [architecture](ARCHITECTURE.md), [demo](DEMO_GUIDE.md), [project report](PROJECT_REPORT.md), [verification](VERIFICATION.md) and [attribution](ORIGINALITY.md). Noncommercial license terms apply.


## Voice and presentation

See [viva notes](VIVA.md). In AI agent, Record with Gemini uses a WebM-capable browser and sends up to 15 seconds of audio to Google using your configured API quota. Stop, review the transcription and send separately. The local server processes audio in memory. Speak uses browser recognition instead. Use fictional records for demonstrations.
