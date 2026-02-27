"""
citation.py — Citation extraction and pretty-printing utilities.

Usage:
    from app.citation import format_answer
    format_answer(result_dict)
"""

from typing import Any, Dict, List

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()

# Decision → color mapping
DECISION_STYLES = {
    "YES": ("green", "✅ COVERED"),
    "NO": ("red", "❌ NOT COVERED"),
    "UNCERTAIN": ("yellow", "⚠️  UNCERTAIN"),
}


def format_citations(citations: List[Dict[str, Any]]) -> str:
    """
    Convert the citations list to a clean human-readable string.
    Used for CLI output and testing.
    """
    if not citations:
        return "No citations found."

    lines = []
    for i, cite in enumerate(citations, 1):
        page = cite.get("page", "?")
        section = cite.get("section", "Unknown Section")
        excerpt = cite.get("excerpt", "").strip()
        lines.append(f"[{i}] Page {page} | {section}")
        if excerpt:
            lines.append(f'    "{excerpt}"')
    return "\n".join(lines)


def format_answer(result: Dict[str, Any], question: str = "") -> None:
    """
    Pretty-print the structured RAG answer to the terminal using Rich.
    """
    decision = result.get("decision", "UNCERTAIN").upper()
    explanation = result.get("explanation", "No explanation provided.")
    citations = result.get("citations", [])

    style, label = DECISION_STYLES.get(decision, ("white", decision))

    # ── Header ────────────────────────────────────────────────────────────────
    if question:
        console.print(f"\n[bold]Question:[/bold] [italic]{question}[/italic]\n")

    # ── Decision Panel ────────────────────────────────────────────────────────
    console.print(
        Panel(
            f"[{style} bold]{label}[/{style} bold]",
            title="[bold]Coverage Decision[/bold]",
            border_style=style,
            expand=False,
        )
    )

    # ── Explanation ───────────────────────────────────────────────────────────
    console.print(Panel(explanation, title="[bold]Explanation[/bold]", border_style="blue"))

    # ── Citations Table ───────────────────────────────────────────────────────
    if citations:
        table = Table(
            title="📄 Policy Citations",
            box=box.ROUNDED,
            show_lines=True,
            header_style="bold magenta",
        )
        table.add_column("#", style="dim", width=3)
        table.add_column("Page", style="cyan", width=6)
        table.add_column("Section", style="yellow", max_width=30)
        table.add_column("Excerpt", style="white", max_width=60)

        for i, cite in enumerate(citations, 1):
            table.add_row(
                str(i),
                str(cite.get("page", "?")),
                cite.get("section", "—"),
                cite.get("excerpt", "—")[:200],
            )
        console.print(table)
    else:
        console.print("[dim]No citations extracted.[/dim]")


def extract_citation_string(result: Dict[str, Any]) -> str:
    """
    Return a compact citation string suitable for API responses or logging.
    Example: "Page 5 (SURGICAL BENEFITS): 'Orthopedic procedures including...'"
    """
    citations = result.get("citations", [])
    if not citations:
        return ""
    parts = []
    for cite in citations:
        page = cite.get("page", "?")
        section = cite.get("section", "")
        excerpt = cite.get("excerpt", "")[:100]
        parts.append(f"Page {page} ({section}): '{excerpt}'")
    return " | ".join(parts)
