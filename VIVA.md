# BudgetPilot · viva reference

## Opening

“Students often know their balance but do not know how much they can safely spend today. BudgetPilot separates cash from commitments. I can speak a request, review the selected actions, and check the result against my ledger.”

## Show the contribution

SpendWise already supported expense tracking, category limits, reports, AI actions and confirmations. Credit Syed Saifuddin and show ORIGINALITY.md. The upstream cloud app uses Next.js and Supabase. This edition adds a separate local student workflow and imports older SQLite expenses. The strongest additions are the voice review flow, survival allocations, and purchase and percentage simulations. Avoid claiming these ideas are globally unique.

## Three-minute demonstration

Open the local URL in Edge. Choose Open student demo. Return to Settings → Reset demo before each independent calculation.

1. Show the numbers. PKR 25,000 allowance less 9,150 spending leaves 15,850. Subtract 1,000 already saved to get 14,850 cash. Reserve 2,200 upcoming and 3,000 more toward savings. That leaves 9,650. Divide by remaining calendar days including today and round down to hundredths.
2. In AI agent use Record with Gemini. Allow microphone access. Say “Add 250 rupees for breakfast.” Press Stop and inspect the text. Send, check the date and amount, then approve. Show 14,600 cash. Recording sends audio to Google. Use fictional data. If unavailable try Speak, Windows + H or type.
3. Reset. Ask “Add 600 for lunch and 300 for transport then show my balance.” Show both proposed actions and cancel. Check unchanged records. Repeat and confirm. Cash becomes 13,950.
4. Reset. In Survival enter 12 days, 5,000 cash, zero extra essentials. Explain the 200 shortfall against 5,200 reserved. Save the estimate.
5. In What-if try 2,000. Free funds would fall to 7,650. The saved plan is a snapshot and does not change the ledger. Show the unchanged transaction count. Food is at 5,350 of 6,000, above the 80% alert threshold.

## Likely questions

**What makes it agentic?** Gemini selects a bounded sequence of typed functions. Python validates and previews them, waits for approval, executes in one database transaction and verifies the saved state. This is a single planning pass with human approval. It does not continuously replan after each result.

**How do you handle errors?** Check the transcript and preview. Cancel an incorrect interpretation. A server-side token, expiry and account version guard against replay and stale approvals. A separately submitted duplicate can still be approved.

**Why Flask and SQLite?** Direct browser control for speech and a local database for a reproducible lab demonstration. The ledger uses integer hundredths. Plotly displays trends. Pydantic validates tool parameters. Werkzeug hashes passwords.

**What is stored?** SQLite holds local accounts, ledger data and action records. The app does not persist raw recordings. Gemini receives recent expense context for commands and audio for optional recording. Local files are unencrypted. Keep this on localhost.

**How was it evaluated?** Show VERIFICATION.md and run python -m unittest. The optional python evaluate.py uses live quota. Expected tool names alone cannot establish argument accuracy. Show the approved result and arithmetic too.

