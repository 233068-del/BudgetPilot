# Local use only

Use fictional data. Serve on loopback. Keys stay in the environment. Gemini receives the prompt and up to 30 recent expenses on planning calls. Optional audio transcription sends a short recording to Google. Browser dictation may use an online service. BudgetPilot does not persist audio.

The API uses signed sessions, password hashing, owner-scoped queries, version checks, one-use approval IDs, ten-minute expiry, validated tool fields and atomic SQLite updates. Treat every proposal as untrusted until reviewed. A new request UUID can repeat an earlier purchase.

Do not expose the development server publicly. No production rate limiter, encryption at rest or automated retention process is included. Checkpoints may contain prompts, retrieved text and financial snapshots. Deleting library chunks does not erase historical checkpoints. Uploaded PDFs are parsed locally without a sandbox. Use only trusted files. Separate graph and account stores cannot guarantee atomic checkpoint recovery after a process crash. Check the ledger before resubmitting.

