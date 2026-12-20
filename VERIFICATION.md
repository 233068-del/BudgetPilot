# Verification record

Windows, Python 3.12.10. The original v1.1 SQLite initializer ran in memory. The upstream Next.js and Supabase deployment was not launched.

* python -m unittest ran 17 checks with 17 passes and zero failures. Coverage includes CRUD, demo arithmetic, daily limits, both simulations, survival shortfall, invalid arguments, cancellation, replay, account isolation, missing key, simulated model and database failures, mocked clarification and batch execution, atomic failure and legacy import. The initial Windows cleanup failure was fixed by explicitly closing SQLite connections.
* python evaluate.py ran 15 live Gemini 3.1 Flash Lite scenarios with fictional data. All 15 selected the expected tool sequence or clarification and the selected calls passed local validation. The script checks tool names and executability, not every argument. Scenarios include breakfast, two expenses, balance, expense list, Food limit, allowance, savings target, purchase simulation, category reduction, survival, alerts, missing amount, deletion, upcoming commitments and yesterday's shopping. Repeating this uses API quota. An earlier Flash alias returned HTTP 503.
* Edge headless loaded all eight sections and the dashboard chart. Live Gemini selected lunch 600 and transport 300, confirmation saved both and the dashboard showed 13,950. A second run injected a simulated browser speech transcript and reached the same result. HTTP startup returned 200.
* Physical microphone recognition, spoken playback, mobile rendering and Urdu were not verified. No production deployment or full upstream regression suite was performed.


## Follow-up verification

21 of 21 tests passed after adding audio access, transcript-only, audio failure and stale approval checks. All 15 live tool selection scenarios passed again.

Edge with a single synthetic microphone playback sent WebM audio through Record with Gemini. The live response transcribed "Add 250 rupees for breakfast." Sending and confirming produced one extra expense and a 14,600 balance. Send was disabled during recording. Native Speak remained in listening state during the initial short automated check. Physical microphone capture and audible playback remain unverified.

Browser checks also passed for demo reset, projected 7,650 free funds, saving a survival plan with 200 shortfall, cancelling deletion and switching to dark mode. All eight pages fit a 375 px viewport without horizontal page overflow.
