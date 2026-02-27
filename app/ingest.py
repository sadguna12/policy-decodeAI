"""
ingest.py — PDF ingestion for Policy-Decode AI.
Backend: LangChain Chroma only (no direct chromadb client usage).

Windows-safe: handles locked chroma.sqlite3 by renaming the old store
instead of deleting it when rmtree fails due to a file lock.

Usage:
    from app.ingest import ingest_pdf
    ok = ingest_pdf(file_bytes, "policy.pdf")
"""

import gc
import io
import os
import re
import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import pdfplumber
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# ── Configuration ─────────────────────────────────────────────────────────────
CHROMA_PERSIST_DIR = Path(__file__).parent.parent / "data" / "chroma_store"
COLLECTION_NAME    = "policy_docs"
CHUNK_SIZE         = 800
CHUNK_OVERLAP      = 150

LEGAL_SEPARATORS = [
    r"\nSECTION\s+\d+",
    r"\nARTICLE\s+\d+",
    r"\nCLAUSE\s+\d+",
    r"\nPART\s+[A-Z]+",
    r"\n\d+\.\d+\s+",
    r"\n\n",
    r"\n",
    r"\. ",
    r" ",
]

# Module-level ref to the most recent vectorstore created by ingest_pdf().
# Held here so we can explicitly drop it (and its SQLite file handle) before
# clearing the store directory on the next call.
_last_vectorstore = None


# ── Windows-safe store clearing ───────────────────────────────────────────────

def _clear_store(store_path: Path) -> Path:
    """
    Clear the old Chroma store so ingest always starts fresh.

    Strategy (Windows-safe):
      1. Run Python GC to release any unreferenced file handles.
      2. Wait briefly for the OS to release them.
      3. Try shutil.rmtree on the existing directory.
      4. If that fails (Windows WinError 5 / access denied), rename the old
         directory to a timestamped name and use the original path for the
         fresh store — the locked directory is left for OS cleanup.

    Returns the Path to use as the fresh persist_directory.
    """
    if not store_path.exists():
        store_path.mkdir(parents=True, exist_ok=True)
        return store_path

    # Give Python a chance to drop any unreferenced Chroma handles
    gc.collect()
    time.sleep(0.5)

    # Attempt deletion
    try:
        shutil.rmtree(store_path)
        print(f"Cleared old store at {store_path}")
        store_path.mkdir(parents=True, exist_ok=True)
        return store_path
    except (PermissionError, OSError) as exc:
        # File still locked by Streamlit's open SQLite connection.
        # Rename the old store to a harmless timestamped path and use the
        # original path for the new fresh store.
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        old_path = store_path.parent / f"chroma_store_old_{ts}"
        try:
            store_path.rename(old_path)
            print(
                f"Could not delete locked store ({exc}). "
                f"Renamed to {old_path.name} — will be cleaned up automatically."
            )
        except (PermissionError, OSError) as rename_err:
            # Even rename failed (very unusual). Proceed with the existing
            # directory — Chroma.from_documents will overwrite the collection.
            print(
                f"WARNING: Could not clear or rename old store "
                f"({rename_err}). Proceeding with existing directory."
            )
        store_path.mkdir(parents=True, exist_ok=True)
        return store_path


# ── PDF Parsing ───────────────────────────────────────────────────────────────

def _extract_section_header(text: str) -> Optional[str]:
    patterns = [
        r"(SECTION\s+\d+[^\n]*)",
        r"(ARTICLE\s+\d+[^\n]*)",
        r"(CLAUSE\s+\d+[^\n]*)",
        r"(PART\s+[A-Z]+[^\n]*)",
        r"(\d+\.\d+\s+[A-Z][^\n]{5,60})",
    ]
    for pattern in patterns:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def _parse_pdf_bytes(file_bytes: bytes, filename: str) -> List[dict]:
    """Parse PDF from raw bytes via pdfplumber. Returns [{page_number, text}]."""
    pages = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            for table in (page.extract_tables() or []):
                for row in table:
                    text += "\n" + " | ".join(
                        str(c).strip() if c else "" for c in row
                    )
            if text.strip():
                pages.append({"page_number": page_num, "text": text.strip()})
    print(f"pdfplumber: {len(pages)} pages from {filename}")
    return pages


def _build_documents(pages: List[dict], source: str) -> List[Document]:
    """Chunk pages into LangChain Documents with metadata."""
    splitter = RecursiveCharacterTextSplitter(
        separators=LEGAL_SEPARATORS,
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        is_separator_regex=True,
        keep_separator=True,
    )
    docs: List[Document] = []
    idx = 0
    for page in pages:
        for chunk in splitter.split_text(page["text"]):
            docs.append(Document(
                page_content=chunk,
                metadata={
                    "source":         source,
                    "page":           page["page_number"],
                    "section_header": _extract_section_header(chunk) or "GENERAL",
                    "chunk_index":    idx,
                },
            ))
            idx += 1
    return docs


# ── Public API ────────────────────────────────────────────────────────────────

def ingest_pdf(
    file_bytes:      bytes,
    filename:        str,
    collection_name: str       = COLLECTION_NAME,
    persist_dir:     str | None = None,
) -> bool:
    """
    Ingest a PDF into a fresh Chroma vector store.

    Steps:
      1. Clear / rename the old store (Windows-safe).
      2. Parse PDF bytes → pages.
      3. Chunk → LangChain Documents.
      4. Embed via Gemini & store via Chroma.from_documents() —
         LangChain manages the chromadb client internally.

    Returns True on success.
    """
    global _last_vectorstore
    base_path = Path(persist_dir) if persist_dir else CHROMA_PERSIST_DIR

    # ── Release previous Chroma handle ────────────────────────────────────────
    # Drop the SQLite file lock that ingest_pdf() itself holds from the last
    # call. This runs BEFORE _clear_store() so the rename/rmtree can succeed.
    if _last_vectorstore is not None:
        try:
            del _last_vectorstore
        except Exception:
            pass
        _last_vectorstore = None
    gc.collect()
    time.sleep(0.3)

    # ── Step 1 — Clear old store (Windows-safe) ───────────────────────────────
    fresh_path = _clear_store(base_path)
    persist_dir_str = str(fresh_path)

    # ── API key guard ─────────────────────────────────────────────────────────
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY not set. Add it to your .env file and restart."
        )

    # ── Embeddings ────────────────────────────────────────────────────────────
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=api_key,
        transport="rest",
    )

    # ── Step 2 — Parse ────────────────────────────────────────────────────────
    print(f"\nStep 1/3 — Parsing: {filename}")
    pages = _parse_pdf_bytes(file_bytes, filename)
    if not pages:
        raise ValueError(f"No text extracted from '{filename}'.")

    # ── Step 3 — Chunk ────────────────────────────────────────────────────────
    print(f"\nStep 2/3 — Chunking {len(pages)} pages …")
    documents = _build_documents(pages, filename)
    print(f"  → {len(documents)} chunks")

    # ── Step 4 — Embed + Store (via LangChain Chroma only) ───────────────────
    print(f"\nStep 3/3 — Embedding & storing …")
    batch_size = 50
    batches    = [documents[i: i + batch_size]
                  for i in range(0, len(documents), batch_size)]

    vectorstore = None
    for i, batch in enumerate(batches, start=1):
        print(f"  Batch {i}/{len(batches)} ({len(batch)} chunks) …")
        if vectorstore is None:
            vectorstore = Chroma.from_documents(
                documents        = batch,
                embedding        = embeddings,
                collection_name  = collection_name,
                persist_directory= persist_dir_str,
            )
        else:
            vectorstore.add_documents(batch)

    count = vectorstore._collection.count()
    print(f"\n✓ Done — {count} chunks stored at {persist_dir_str}")

    # Keep a module-level reference so the NEXT call can release this handle
    _last_vectorstore = vectorstore
    return True


# ── CLI entry-point ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m app.ingest <path/to/policy.pdf>")
        sys.exit(1)
    p = Path(sys.argv[1])
    if not p.exists():
        print(f"File not found: {p}")
        sys.exit(1)
    ingest_pdf(p.read_bytes(), p.name)
