# Architecture

The browser uses a single HTML document, local Plotly JavaScript and a Flask JSON endpoint. Browser SpeechRecognition requests English dictation. Stop ends capture. Speak retries. The editable transcript follows the same Send action as typed text. Optional speechSynthesis reads a short result. BudgetPilot stores no raw audio. Recognition providers may process it remotely.

## One planner and bounded execution

agent.py builds function declarations from Pydantic models using [Google function calling](https://ai.google.dev/gemini-api/docs/function-calling). Gemini gets one planning turn per request. It can ask for a missing field via clarify. Restate the full request after clarification. Python checks up to ten calls, runs them in order on a private state copy and adds a balance check after writes when needed. The client renders tool results directly. There is no iterative replanning or persistent conversation memory.

* add_expense, update_expense and delete_expense use local IDs. Updates require a full replacement.
* set_budget replaces a named monthly amount including Goal, Saved or Upcoming.
* get_expenses returns the last 50 inserted records. get_balance supplies totals, category spending and alerts.
* survival and save_plan compute an estimate or persist a snapshot. what_if and reduce_spending compare free funds without posting expenses.
* Profile updates and demo reset are manual controls.

## Storage and verification

ledger.py creates a separate version 1 SQLite schema. accounts holds a unique login, password hash, version and JSON ledger per user. activity stores owner, UUID, timestamp, proposed calls, version and status. A signed HTTP-only SameSite cookie supplies identity. Passwords use Werkzeug hashing. JSON requests require a custom header. Keep this development server on loopback.

A preview stores calls server-side. Approval within ten minutes replays them against the same account version, conditionally updates the version, and compares the stored JSON with the computed result inside one transaction. Cancellation invalidates the token. A duplicate token cannot commit twice. A new request with a new token can repeat an expense. Review proposed dates, IDs and amounts carefully.

Amounts enter as decimal major units and become integer hundredths. Monthly remaining equals allowance less expenses. Balance also deducts savings already set aside. Free funds subtract upcoming costs and the unfinished savings target. Daily guidance floors positive free funds divided by days including today. Survival additionally deducts extra essentials and prorates available money across remaining category limits, leaving excess unassigned. Goals and commitments apply once even for horizons crossing month end. Update upcoming costs manually after paying them.


An additional POST /transcribe endpoint accepts short authenticated WebM recordings from MediaRecorder. It forwards audio to Gemini in memory and returns editable text only. Financial tool selection starts separately when the student sends the reviewed command.
