"""
provider.py — SyntheticProvider: all vault reads for the Fluxx connector MCP server.

Owns every SQLite query and document file read. No MCP framework code here.
To connect to a live Fluxx instance, implement a FluxxProvider with the same
public methods — the server and agent require no changes.
"""

import sqlite3
from pathlib import Path
from typing import Optional

VAULT_DIR = Path(__file__).parent.parent / "vault"
DB_PATH   = VAULT_DIR / "fluxx.db"
DOCS_DIR  = VAULT_DIR / "documents"


class SyntheticProvider:

    def __init__(self, db_path: Path = DB_PATH, docs_dir: Path = DOCS_DIR):
        self.db_path = db_path
        self.docs_dir = docs_dir

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # -----------------------------------------------------------------------
    # Theory of Change
    # -----------------------------------------------------------------------

    def get_theory_of_change(self) -> dict:
        with self._connect() as conn:
            outcomes = conn.execute(
                "SELECT * FROM outcomes ORDER BY outcome_id"
            ).fetchall()
            result = []
            for o in outcomes:
                indicators = conn.execute(
                    "SELECT * FROM indicators WHERE outcome_id = ? ORDER BY indicator_id",
                    (o["outcome_id"],),
                ).fetchall()
                assumptions = conn.execute(
                    "SELECT * FROM assumptions WHERE outcome_id = ? ORDER BY assumption_id",
                    (o["outcome_id"],),
                ).fetchall()
                result.append({
                    **dict(o),
                    "indicators": [dict(i) for i in indicators],
                    "assumptions": [dict(a) for a in assumptions],
                })
        return {"outcomes": result}

    # -----------------------------------------------------------------------
    # Grants
    # -----------------------------------------------------------------------

    def list_grants(
        self,
        country: Optional[str] = None,
        status: Optional[str] = None,
    ) -> dict:
        query = "SELECT * FROM grants WHERE 1=1"
        params: list = []
        if country:
            query += " AND LOWER(country) LIKE LOWER(?)"
            params.append(f"%{country}%")
        if status:
            query += " AND LOWER(status) LIKE LOWER(?)"
            params.append(f"%{status}%")
        query += " ORDER BY grant_id"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return {"grants": [dict(r) for r in rows]}

    def get_grant(self, grant_id: str) -> dict:
        gid = grant_id.upper()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM grants WHERE grant_id = ?", (gid,)
            ).fetchone()
        if row is None:
            return {"error": f"Grant {gid} not found."}
        result = dict(row)
        proposal_path = self.docs_dir / "proposals" / f"{gid}.md"
        result["proposal_text"] = (
            proposal_path.read_text(encoding="utf-8")
            if proposal_path.exists()
            else None
        )
        return result

    # -----------------------------------------------------------------------
    # Documents
    # -----------------------------------------------------------------------

    def get_grant_report(self, grant_id: str) -> dict:
        gid = grant_id.upper()
        path = self.docs_dir / "reports" / f"{gid}.md"
        if path.exists():
            return {"grant_id": gid, "report_text": path.read_text(encoding="utf-8")}
        return {
            "grant_id": gid,
            "report_text": None,
            "note": "No progress report filed for this grant yet.",
        }

    def get_field_notes(self, grant_id: Optional[str] = None) -> dict:
        if grant_id:
            gid = grant_id.upper()
            path = self.docs_dir / "field_notes" / f"{gid}.md"
            if path.exists():
                return {"grant_id": gid, "notes": path.read_text(encoding="utf-8")}
            return {
                "grant_id": gid,
                "notes": None,
                "note": f"No grant-specific field notes for {gid}.",
            }
        # No grant_id → return cross-cutting portfolio notes
        path = self.docs_dir / "field_notes" / "portfolio.md"
        return {
            "grant_id": None,
            "notes": path.read_text(encoding="utf-8") if path.exists() else None,
        }

    # -----------------------------------------------------------------------
    # Portfolio analytics
    # -----------------------------------------------------------------------

    def get_spend_by_outcome(self) -> dict:
        """
        Sum committed USD per primary outcome. Each grant counts once —
        under its primary_outcome — regardless of how many indicators it
        contributes to. Grants with no primary_outcome set are excluded.
        """
        sql = """
            SELECT
                o.outcome_id,
                o.name,
                COALESCE(SUM(g.amount_usd), 0) AS total_usd,
                COUNT(g.grant_id)               AS grant_count
            FROM outcomes o
            LEFT JOIN grants g ON g.primary_outcome = o.outcome_id
            GROUP BY o.outcome_id, o.name
            ORDER BY o.outcome_id
        """
        with self._connect() as conn:
            rows = conn.execute(sql).fetchall()
        total = sum(r["total_usd"] for r in rows)
        return {
            "spend_by_outcome": [dict(r) for r in rows],
            "total_portfolio_usd": total,
            "note": (
                "Each grant counted once under its primary_outcome. "
                "Grants not yet tagged (primary_outcome NULL) are excluded from totals."
            ),
        }

    def get_spend_by_geography(self) -> dict:
        """
        Sum committed USD per country. Each grant counts once under its country.
        Includes all grants regardless of tagging status.
        """
        sql = """
            SELECT
                country,
                COALESCE(SUM(amount_usd), 0) AS total_usd,
                COUNT(grant_id)               AS grant_count
            FROM grants
            GROUP BY country
            ORDER BY total_usd DESC
        """
        with self._connect() as conn:
            rows = conn.execute(sql).fetchall()
        total = sum(r["total_usd"] for r in rows)
        return {
            "spend_by_geography": [dict(r) for r in rows],
            "total_portfolio_usd": total,
        }

    def get_indicator_progress(self) -> dict:
        sql = """
            SELECT
                i.indicator_id,
                i.outcome_id,
                i.name,
                i.horizon,
                i.target_year2,
                i.target_year7,
                ip.current_value,
                ip.last_updated,
                ip.notes AS progress_notes
            FROM indicators i
            LEFT JOIN indicator_progress ip USING (indicator_id)
            ORDER BY i.indicator_id
        """
        with self._connect() as conn:
            rows = conn.execute(sql).fetchall()
        return {"indicators": [dict(r) for r in rows]}
