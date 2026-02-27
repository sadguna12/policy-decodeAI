"""
chain.py — Builds the LangChain RAG chain:
  Retriever → Prompt → Gemini LLM → JSON Output Parser
"""

import json
import os
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_google_genai import ChatGoogleGenerativeAI

from app.retriever import get_retriever, retrieve

load_dotenv()

# ── Configuration ─────────────────────────────────────────────────────────────
PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "qa_prompt.txt"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_prompt_template() -> str:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def _format_docs(docs: list) -> str:
    formatted = []
    for i, doc in enumerate(docs, 1):
        meta = doc.metadata
        page = meta.get("page", "?")
        section = meta.get("section_header", "UNKNOWN")
        text = doc.page_content.strip()
        formatted.append(
            f"--- CHUNK {i} ---\n"
            f"Page: {page}\n"
            f"Section: {section}\n"
            f"Text:\n{text}\n"
        )
    return "\n".join(formatted)


def _parse_llm_json(raw: str) -> Dict[str, Any]:
    raw = raw.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        lines = raw.split("\n")
        inner = lines[1:]
        if inner and inner[-1].strip() == "```":
            inner = inner[:-1]
        raw = "\n".join(inner)

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "decision": "UNCERTAIN",
            "explanation": f"Unparseable model response: {raw[:300]}",
            "citations": [],
        }


# ── LLM Loader ────────────────────────────────────────────────────────────────

def _load_llm(model: str = "gemini-1.5-flash", temperature: float = 0.2):
    """Load a Gemini LLM, raising clearly if the API key is missing."""
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No Gemini API key found. "
            "Set GEMINI_API_KEY in your .env file and restart."
        )
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=api_key,
        temperature=temperature,
        convert_system_message_to_human=True,
    )


# ── Chain Builders ────────────────────────────────────────────────────────────

def _make_chain(llm, top_k: int = 5):
    """Assemble a retriever → prompt → LLM → StrOutputParser chain."""
    retriever = get_retriever(top_k=top_k)
    prompt_template = _load_prompt_template()
    prompt = ChatPromptTemplate.from_template(prompt_template)

    return (
        {
            "context": retriever | _format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )


def build_chain(top_k: int = 5):
    """
    Build and return the full RAG chain using gemini-1.5-flash.
    """
    llm = _load_llm(model="gemini-1.5-flash", temperature=0.2)
    return _make_chain(llm, top_k=top_k)


# ── Public API ────────────────────────────────────────────────────────────────

def ask(
    question: str,
    chain=None,
    return_raw_docs: bool = False,
) -> Dict[str, Any]:
    """
    Run a question through the RAG chain. Returns:
      { decision, explanation, citations, [raw_docs] }

    Falls back to gemini-2.0-flash on quota/API errors, then to
    a retrieval-only answer if both models fail.
    """
    if chain is None:
        chain = build_chain()

    def _is_quota_error(e: Exception) -> bool:
        msg = str(e).lower()
        return any(k in msg for k in ("resource_exhausted", "quota", "429", "rate"))

    # ── Primary call ──────────────────────────────────────────────────────────
    raw_response = None
    try:
        raw_response = chain.invoke(question)

    except Exception as primary_exc:
        if _is_quota_error(primary_exc):
            # ── Quota fallback: try gemini-2.0-flash ──────────────────────────
            try:
                fallback_llm = _load_llm(model="gemini-2.0-flash", temperature=0.2)
                fallback_chain = _make_chain(fallback_llm, top_k=5)
                raw_response = fallback_chain.invoke(question)
            except Exception:
                # Both models quota-exhausted → retrieval-only answer
                docs = retrieve(question, verbose=False)
                if not docs:
                    return {
                        "decision": "UNCERTAIN",
                        "explanation": (
                            "AI is temporarily unavailable (quota exceeded) "
                            "and no relevant policy sections were found."
                        ),
                        "citations": [],
                    }
                top = docs[0]
                return {
                    "decision": "REFER POLICY",
                    "explanation": (
                        "AI temporarily unavailable. "
                        f"Relevant excerpt:\n\n{top.page_content[:400]}"
                    ),
                    "citations": [{
                        "page": top.metadata.get("page", "?"),
                        "section": top.metadata.get("section_header", "UNKNOWN"),
                        "excerpt": top.page_content[:200],
                    }],
                }
        else:
            return {
                "decision": "UNCERTAIN",
                "explanation": f"An error occurred while querying the AI: {primary_exc}",
                "citations": [],
            }

    # ── Parse JSON response ───────────────────────────────────────────────────
    result = _parse_llm_json(raw_response)

    if return_raw_docs:
        result["raw_docs"] = retrieve(question, verbose=False)

    return result