"""
server.py — Fluxx connector MCP server.

Exposes 8 read-only tools over the synthetic Fluxx vault.
Launched as a subprocess by the ADK agent; communicates over stdio.

To test manually:
    cd mcp_server
    python server.py
"""

import sys
from pathlib import Path

# Ensure provider.py is importable regardless of launch directory
sys.path.insert(0, str(Path(__file__).parent))

from mcp.server.fastmcp import FastMCP
from provider import SyntheticProvider

mcp      = FastMCP("fluxx-connector")
provider = SyntheticProvider()

# ---------------------------------------------------------------------------
# The 8 read-only tools (each wraps one provider method).
# SECURITY BY DESIGN: only get_*/list_* (read) tools are exposed here.
# No create/update/delete tool exists, so the agent physically cannot modify
# a grant record, send anything, or take real-world action — it can only read.
# ---------------------------------------------------------------------------


@mcp.tool()
def get_theory_of_change() -> dict:
    """
    Return the full Theory of Change: all three outcomes with their indicators
    (baseline, horizon, Year-2 interim target, Year-7 target) and assumptions.
    Always call this first when tagging a grant or producing the Learning Report —
    it is the reference frame for all progress judgements.
    """
    return provider.get_theory_of_change()


@mcp.tool()
def list_grants(country: str = "", status: str = "") -> dict:
    """
    List all grants with metadata and summaries.
    Optionally filter by country (e.g. 'India') or status (e.g. 'Recently approved').
    Both filters are partial-match and case-insensitive.
    primary_outcome and secondary_outcome are null until tagged by the agent.
    """
    return provider.list_grants(
        country=country or None,
        status=status or None,
    )


@mcp.tool()
def get_grant(grant_id: str) -> dict:
    """
    Return full metadata and proposal text for a single grant (e.g. 'G001').
    Use this to read the proposal when tagging a grant to an outcome and indicators.
    """
    return provider.get_grant(grant_id)


@mcp.tool()
def get_grant_report(grant_id: str) -> dict:
    """
    Return the progress report text for a grant, if one has been filed.
    Use this to extract indicator evidence and proposed updates (workflow 2).
    Returns null report_text with a note if no report exists yet.
    """
    return provider.get_grant_report(grant_id)


@mcp.tool()
def get_field_notes(grant_id: str = "") -> dict:
    """
    Return qualitative field notes for a specific grant (check-in calls, field visits).
    If no grant_id is given, returns cross-cutting portfolio notes instead
    (contextual updates, cross-grantee trends, data-needs flags).
    """
    return provider.get_field_notes(grant_id=grant_id or None)


@mcp.tool()
def get_spend_by_outcome() -> dict:
    """
    Return total USD committed per outcome and the portfolio total.
    Each grant is counted once under its primary_outcome.
    Grants not yet tagged (primary_outcome null) are excluded — so this
    becomes meaningful after workflow 1 (tagging) has run.
    """
    return provider.get_spend_by_outcome()


@mcp.tool()
def get_spend_by_geography() -> dict:
    """
    Return total USD committed per country and the portfolio total.
    Each grant is counted once under its country.
    Unlike get_spend_by_outcome, this includes all grants regardless of tagging status,
    so it is useful for geographic allocation analysis at any point in the workflow.
    """
    return provider.get_spend_by_geography()


@mcp.tool()
def get_indicator_progress() -> dict:
    """
    Return all 12 indicators with Year-2 and Year-7 targets alongside
    whatever current values have been manually entered into the vault.
    Null current_value means not yet entered — the agent should propose
    an update from the relevant grant report (workflow 2).
    """
    return provider.get_indicator_progress()


if __name__ == "__main__":
    mcp.run()
