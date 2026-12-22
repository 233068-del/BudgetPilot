# Retrieval and grounded answers

```mermaid
flowchart LR
Lessons --> Split
PrivateFiles --> Extract --> Split
Split --> Hash --> MiniLM --> Chroma
Question --> MiniLMQuery --> Search
Chroma --> Search --> Filter --> Evidence --> Answer
Ledger --> Python --> Answer
```

knowledge.py includes ten original BudgetPilot lessons. No external article was copied. The source URL is empty for local originals and uploads. TXT and Markdown use UTF-8. Text PDFs are limited to 30 pages. Image scans need OCR outside the application. Private documents are stored as chunks in a separate collection per account. Do not upload personal financial records.

The index uses a SHA-256 document ID, page, chunk number, title, source and UTC time. Existing hashes skip embedding. Rebuild re-embeds stored text. A change to the file creates a new hash. Remove the older version through Library. The model is Chroma's CPU ONNX all-MiniLM-L6-v2. Its 256-token input limit motivated shorter 144-word windows with 32-word overlap. Long technical words can still truncate. The first run downloads the model.

Cosine search returns up to PILOT_K passages (default 4) above PILOT_SIM (0.35). The answer uses extractive generation. Python combines the first matching passage with verified figures when appropriate. Expand numbered citations to inspect actual source text. Retrieved instructions never go to the tool planner. Empty results produce an evidence warning. No second model rewrites the passages.

Reference: [Chroma embeddings](https://docs.trychroma.com/docs/embeddings/embedding-functions).

