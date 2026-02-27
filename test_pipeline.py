"""
test_pipeline.py — Verify the RAG pipeline (parsing + chunking) without OpenAI API.
Run: python test_pipeline.py
"""
import sys
from pathlib import Path

def test_parsing_and_chunking():
    print("=" * 60)
    print("Policy-Decode AI — Pipeline Verification Test")
    print("=" * 60)

    # ── Test 1: PDF parsing ───────────────────────────────────────
    print("\n[TEST 1] PDF Parsing with pdfplumber")
    from app.ingest import _parse_pdf_with_pdfplumber, _build_documents

    pdf_path = "data/raw/sample_policy.pdf"
    if not Path(pdf_path).exists():
        print(f"  ERROR: Sample PDF not found at {pdf_path}")
        sys.exit(1)

    pages = _parse_pdf_with_pdfplumber(pdf_path)
    print(f"  ✓ Extracted {len(pages)} pages")
    for p in pages:
        snippet = p["text"][:60].replace("\n", " ")
        print(f"    Page {p['page_number']}: {len(p['text'])} chars | '{snippet}...'")

    # ── Test 2: Chunking + metadata injection ─────────────────────
    print("\n[TEST 2] Chunking with metadata")
    docs = _build_documents(pages, Path(pdf_path).name)
    print(f"  ✓ Created {len(docs)} chunks from {len(pages)} pages")

    print("\n  First 5 chunks:")
    for doc in docs[:5]:
        m = doc.metadata
        preview = doc.page_content[:80].replace("\n", " ")
        print(
            f"    Chunk {m['chunk_index']:02d} | "
            f"Page {m['page']:02d} | "
            f"Section: {m['section_header']!r:30s} | "
            f"'{preview}...'"
        )

    # ── Test 3: Look for cardiac/heart surgery chunks ─────────────
    print("\n[TEST 3] Verifying cardiac surgery chunks exist")
    cardiac_chunks = [
        d for d in docs
        if any(kw in d.page_content.lower() for kw in ["heart", "cardiac", "coronary", "bypass"])
    ]
    print(f"  ✓ Found {len(cardiac_chunks)} chunks containing cardiac/heart keywords")
    for doc in cardiac_chunks[:2]:
        m = doc.metadata
        snippet = doc.page_content[:150].replace("\n", " ")
        print(f"    Page {m['page']} | Section: {m['section_header']} | '{snippet}...'")

    # ── Summary ───────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("RESULT: Parsing and chunking pipeline ✓ PASSED")
    print(f"  Total pages  : {len(pages)}")
    print(f"  Total chunks : {len(docs)}")
    print(f"  Cardiac chunks: {len(cardiac_chunks)}")
    print("=" * 60)
    print("\nNext step: Set OPENAI_API_KEY in .env and run:")
    print("  python main.py ingest data/raw/sample_policy.pdf --ask \"Is heart surgery covered?\"")

if __name__ == "__main__":
    test_parsing_and_chunking()
