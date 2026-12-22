# Version 2 evaluation

Baseline ran 21 unittest checks. The updated pytest run passed 30 tests including approval resume, replay, rejection, account isolation, injection separation, empty evidence, mocked retry, hybrid calculation, hypothetical write blocking and survival arithmetic. Models are mocked in automated planning tests.

On the ten original documents, benchmark.py used 15 queries with one expected lesson each. Top result matched 13/15 (86.7%). Recall@4 was 1.00 and fixed-denominator precision@4 was 0.25, the ceiling with one labeled document. Median warm query time was 156 ms on the concurrent live run. Money prioritization and optional purchases ranked a different lesson first. Retrieval rank does not measure the truth of an answer.

## Live checks on fictional records
One local 50/30/20 query retrieved the rule without an API call. Six Gemini requests ran through Flask and LangGraph. The observed sequence was a savings strategy with get_balance and retrieved lessons (4.75 s), lunch 500 (4.01 s), correction to 550 on the same ID (2.73 s), lunch 600 plus transport 300 (6.46 s), hypothetical headphones 2,000 (2.05 s), and an 18-day plan (8.50 s). Cash progressed from 14,850 to 14,350, 14,300 and 13,400. The last two requests left it unchanged. These are individual timings, not latency guarantees.

Edge with generated microphone input recorded one 250 breakfast after live transcription, tool selection and approval. Cash became 14,600. One successful synthetic example cannot establish real voice accuracy. Physical microphone, spoken playback, ambiguous audio, multilingual speech and word error rates remain unmeasured.

## Limits and future work
The existing evaluate.py lists 15 tool examples. benchmark.py adds 15 labeled retrieval examples and seven workflow scenarios. The full older live suite was not repeated on version 2. No controlled comparison against a bare model, independent claim-level grounding study, broad intent accuracy or unsupported-claim rate is claimed. Extend the labeled set, test more microphones and add crash recovery across both stores before broader use.


## Follow-up integration checks
Edge verified the 7,650 purchase projection, saved a survival snapshot, rejected deletion, changed the theme and loaded ten library lessons. A separate HTTP run verified pending approval recovery on reload and the 500 to 550 correction. A private Markdown file was uploaded twice, counted once, hidden from another account, re-embedded and removed. PDF and TXT uploads have not been exercised separately.

## Cloud profile preflight
Local Windows PostgreSQL integration passed a two-process approval recovery test. Edge on loopback exercised the classroom code, generated audio through live Gemini, approval, persistent balance 14,600, local lesson retrieval, hybrid tool and retrieval routing, and a ten-document library. 30 regression checks passed. No hosted Render or Neon verification is implied.
