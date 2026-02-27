"""
retriever.py — Loads the Chroma store via LangChain only (no direct chromadb client).

Usage:
    from app.retriever import get_vectorstore, get_retriever, retrieve
"""

import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

# ── Configuration ─────────────────────────────────────────────────────────────
CHROMA_PERSIST_DIR = Path(__file__).parent.parent / "data" / "chroma_store"
COLLECTION_NAME    = "policy_docs"
TOP_K              = 5


def _get_embeddings() -> GoogleGenerativeAIEmbeddings:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY not found. Add it to your .env file and restart."
        )
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=api_key,
        transport="rest",
    )


def get_vectorstore(
    collection_name: str = COLLECTION_NAME,
    persist_dir: str | None = None,
) -> Chroma:
    """
    Load the persisted Chroma vector store.
    LangChain manages the chromadb client internally via persist_directory=.
    Raises RuntimeError if the store does not exist yet.
    """
    if persist_dir is None:
        persist_dir = str(CHROMA_PERSIST_DIR)

    store_path = Path(persist_dir)
    if not (store_path / "chroma.sqlite3").exists():
        raise RuntimeError(
            f"No Chroma store found at '{persist_dir}'. "
            "Please upload and ingest a PDF first."
        )

    return Chroma(
        collection_name   = collection_name,
        embedding_function= _get_embeddings(),
        persist_directory = persist_dir,     # LangChain creates the client internally
    )


def get_retriever(
    collection_name: str = COLLECTION_NAME,
    persist_dir: str | None = None,
    top_k: int = TOP_K,
):
    """Return a LangChain retriever backed by the Chroma store."""
    return get_vectorstore(collection_name, persist_dir).as_retriever(
        search_type  = "similarity",
        search_kwargs= {"k": top_k},
    )


def retrieve(
    query:    str,
    retriever = None,
    top_k:    int  = TOP_K,
    verbose:  bool = False,
) -> List[Document]:
    """Run similarity search and return top-K Documents."""
    if retriever is None:
        retriever = get_retriever(top_k=top_k)

    docs = retriever.invoke(query)

    if verbose:
        print(f'\nRetrieved {len(docs)} chunks for: "{query}"')
        for i, d in enumerate(docs, 1):
            m = d.metadata
            print(
                f"  [{i}] Page {m.get('page','?')} | "
                f"Section: {m.get('section_header','N/A')}"
            )
            print(f"    {d.page_content[:100].replace(chr(10),' ')}…\n")

    return docs
