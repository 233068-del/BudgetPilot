# Local interfaces

All POST requests require X-Pilot set to 1. The signed session identifies the account. Use the browser UI.

* POST /api handles login, register, logout, demo, state, reset, manual, agent, approve and reject. An agent request carries prompt, version and token. Approvals reuse the original token and ledger version.
* POST /transcribe takes audio/webm and returns editable text. No ledger write.
* POST /library takes multipart form fields file, query, or id and action (remove or rebuild). Empty requests list indexed sources.

## Financial functions

| Tool | Input in major units | Result |
|---|---|---|
| add_expense | name, date, category, amount | New expense and totals |
| update_expense / delete_expense | local id and full edit fields or id only | Revised ledger |
| get_expenses | none | Last 50 entries |
| get_balance | none | Monthly totals, alerts and category spending |
| set_budget | item and amount | New allowance, category, goal, saved or upcoming value |
| what_if | amount | Effect of purchase or equal allowance reduction |
| reduce_spending | category and percent | Potential savings |
| survival / save_plan | days, extra_essentials, optional cash, essentials, savings | Estimated daily limit or approved snapshot |
| knowledge | optional savings target | Retrieve lessons using the objective |
| clarify | missing field | Request more information |

All financial writes need approval. Manual forms use the original transaction handler. Agent commands use LangGraph. No banking APIs. See [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling).

