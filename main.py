"""
main.py — CLI entry point for Policy-Decode AI RAG pipeline.

Usage:
  1. Ingest a PDF:
       python main.py ingest data/raw/policy.pdf

  2. Ask a question (uses already-ingested Chroma store):
       python main.py ask "Is heart surgery covered?"

  3. Ingest + immediately ask:
       python main.py ingest data/raw/policy.pdf --ask "Is heart surgery covered?"
"""

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console

load_dotenv()
console = Console()


def cmd_ingest(args):
    """Ingest a PDF into Chroma."""
    from app.ingest import ingest_pdf

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        console.print(f"[red]Error:[/red] File not found: {pdf_path}")
        sys.exit(1)

    ingest_pdf(str(pdf_path), force_reingest=args.force)

    if args.ask:
        console.print(f"\n[bold]Running test query:[/bold] {args.ask}\n")
        _run_query(args.ask)


def cmd_ask(args):
    """Ask a coverage question using the existing Chroma store."""
    _run_query(args.question, json_output=args.json)


def _run_query(question: str, json_output: bool = False):
    """Core query function used by both commands."""
    from app.chain import build_chain, ask
    from app.citation import format_answer

    try:
        chain = build_chain()
    except RuntimeError as e:
        console.print(f"[red]Error:[/red] {e}")
        console.print("[dim]Tip: Run 'python main.py ingest <path/to/pdf>' first.[/dim]")
        sys.exit(1)

    console.print("[dim]Querying policy… this may take a few seconds.[/dim]")
    result = ask(question, chain)

    if json_output:
        # Machine-readable output
        print(json.dumps(result, indent=2))
    else:
        # Pretty Rich terminal output
        format_answer(result, question=question)

    return result


def main():
    parser = argparse.ArgumentParser(
        prog="policy-decode",
        description="Policy-Decode AI — Health Insurance Policy Q&A with Citations",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # ── ingest command ────────────────────────────────────────────────────────
    ingest_parser = subparsers.add_parser(
        "ingest",
        help="Parse a PDF and build the Chroma vector store",
    )
    ingest_parser.add_argument("pdf", help="Path to the insurance policy PDF")
    ingest_parser.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Force re-ingestion even if Chroma store already exists",
    )
    ingest_parser.add_argument(
        "--ask",
        metavar="QUESTION",
        default=None,
        help="Immediately run a test query after ingestion",
    )

    # ── ask command ───────────────────────────────────────────────────────────
    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask a coverage question (requires prior ingestion)",
    )
    ask_parser.add_argument("question", help="Coverage question in natural language")
    ask_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output raw JSON instead of pretty-printed display",
    )

    args = parser.parse_args()

    if args.command == "ingest":
        cmd_ingest(args)
    elif args.command == "ask":
        cmd_ask(args)


if __name__ == "__main__":
    main()
