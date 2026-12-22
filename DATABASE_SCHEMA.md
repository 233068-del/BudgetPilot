# Storage

```mermaid
erDiagram
ACCOUNTS ||--o{ ACTIVITY : owns
ACTIVITY ||--o| GRAPH_REQUESTS : identifies
GRAPH_REQUESTS ||--o{ CHECKPOINTS : resumes
ACCOUNTS ||--o{ PRIVATE_CHUNKS : scopes
```

These are application relationships. SQLite accounts stores login, password hash, version and a JSON state with expenses, monthly budgets, settings, focus and saved plan. Activity stores owner, token, timestamp, version, status and calls. Version 2 adds graph_requests(owner,token) with a composite primary key via CREATE TABLE IF NOT EXISTS. No record conversion or destructive migration.

LangGraph uses a separate SQLite file with .graph.sqlite3 appended to the database name. Chroma persists under .knowledge. Keep these together when backing up or restoring. Use a different PILOT_INDEX for a different PILOT_DB so numeric user IDs cannot collide. Stop the server before a backup.

