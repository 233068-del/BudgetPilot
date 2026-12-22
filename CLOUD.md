# BudgetPilot on Render and Neon

This profile runs without the laptop. The repository contains a blueprint, not an active hosted service. It uses Render's free Python web service and an external PostgreSQL connection. Do not select a paid instance or enable Gemini billing for this demonstration.

1. Create a [Neon Free project](https://console.neon.tech/). Open Connect and copy the **direct** Postgres URL with SSL enabled. Use a new database exclusively for BudgetPilot.
2. [Deploy the blueprint](https://render.com/deploy?repo=https://github.com/233068-del/BudgetPilot). Alternatively sign in to Render and select New → Blueprint → 233068-del/BudgetPilot. Use main, render.yaml, and Free. If a paid plan is required, stop.
3. Enter DATABASE_URL, GEMINI_API_KEY (a free-tier key from Google AI Studio), and DEMO_PASS (a separate classroom passphrase with at least 12 characters). Render generates SESSION_SECRET. Never enter a personal password, database URL or API key in GitHub files or the student UI.
4. When Live, use the HTTPS URL Render assigns. Share only that URL and the classroom code with the teacher. Open the URL directly in Edge or Chrome and allow microphone access. A free service sleeps after inactivity. Open it before class and check quotas.
5. From a second device on mobile data, open the address with the laptop off. Check /health returns OK, sign in with the classroom code, and open student demo. Record “Add 250 for breakfast”, approve once, reload and check PKR 14,600. Ask “Explain the 50/30/20 rule” and “Analyze my spending and suggest a savings strategy”. Inspect source passages and the LangGraph activity. For a longer persistence check use a registered fictional account and sign in after a redeploy.

In this profile PostgreSQL holds the ledger, checkpoints and educational chunks. Retrieval uses ranked English full-text search to avoid loading a large ONNX model into the free worker. Local mode retains ChromaDB and MiniLM. No personal laptop database is uploaded. The initial database is new. Use only fictional data. The access code gates a classroom demo, not a production financial service. Quotas, cold starts, provider policies and network outages can affect availability. Free hosting is not guaranteed indefinitely.

If a deployment fails, check the deployment logs, SSL connection string, credentials and model availability. A free Render Postgres database is not suitable for long-term storage because it expires.

[Render limits](https://render.com/docs/free) · [Neon plans](https://neon.com/pricing) · [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)

