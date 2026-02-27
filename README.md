<<<<<<< HEAD
# Policy-Decode AI 🏥

> **Health Insurance Policy Simplifier** — Ask plain-English questions about your insurance policy and get Yes/No answers with exact page + clause citations.

---

## Quick Start

### 1. Prerequisites
- Python 3.10+
- OpenAI API key

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up your API key
```bash
copy .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 4. Place your policy PDF
```
data/raw/my_policy.pdf
```

### 5. Ingest the PDF (one-time)
```bash
python main.py ingest data/raw/my_policy.pdf
```

### 6. Ask coverage questions
```bash
python main.py ask "Is heart surgery covered?"
python main.py ask "What is the deductible for hospitalization?"
python main.py ask "Is physiotherapy included?"
```

### 7. Ingest + ask in one step
```bash
python main.py ingest data/raw/my_policy.pdf --ask "Is knee surgery covered?"
```

---

## Output Format

```
Question: Is heart surgery covered?

╭──── Coverage Decision ────╮
│ ✅ COVERED                │
╰───────────────────────────╯

╭──── Explanation ──────────────────────────────────────────────╮
│ Cardiac surgical procedures are covered under Section 5       │
│ (Surgical Benefits) subject to a 48-hour hospitalization      │
│ requirement and network hospital admission...                  │
╰───────────────────────────────────────────────────────────────╯

📄 Policy Citations
┌───┬──────┬──────────────────────┬────────────────────────────────┐
│ # │ Page │ Section              │ Excerpt                         │
├───┼──────┼──────────────────────┼────────────────────────────────┤
│ 1 │  14  │ SURGICAL BENEFITS    │ "Cardiac procedures including.. │
│ 2 │  22  │ EXCLUSIONS           │ "Pre-existing conditions..."    │
└───┴──────┴──────────────────────┴────────────────────────────────┘
```

---

## Project Structure

```
Policy-Decode AI/
├── app/
│   ├── ingest.py      # PDF parsing + chunking + Chroma
│   ├── retriever.py   # Similarity retrieval
│   ├── chain.py       # LangChain RAG chain (LCEL)
│   └── citation.py    # Citation formatting
├── data/
│   ├── raw/           # Put your PDFs here
│   └── chroma_store/  # Auto-created vector DB
├── prompts/
│   └── qa_prompt.txt  # System prompt template
├── main.py            # CLI entry point
├── requirements.txt
└── .env               # Your API key (not committed)
```

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | ✅ Yes | Your OpenAI API key |

---

## Tech Stack

| Layer | Technology |
|---|---|
| PDF Parsing | `pdfplumber` + `PyMuPDF` (fallback) |
| Chunking | LangChain `RecursiveCharacterTextSplitter` |
| Embeddings | OpenAI `text-embedding-3-small` |
| Vector DB | `Chroma` (local persistent) |
| LLM | `gpt-4o-mini` |
| Orchestration | LangChain LCEL |
=======
# policy-decodeAI
>>>>>>> 22e4288314707c3b2e950d47ad9809b1c316cf35
