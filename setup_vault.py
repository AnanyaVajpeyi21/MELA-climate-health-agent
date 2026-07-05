#!/usr/bin/env python3
"""
setup_vault.py — Phase 1: build the synthetic Fluxx data vault.

Creates:
  vault/fluxx.db          — SQLite with ToC + grant metadata
                            (no outcome/indicator tags; no extracted indicator values)
  vault/documents/
    proposals/G001.md … G020.md   — copied from data/
    reports/G001.md … (reports that exist)  — parsed from data/grant_reports.md
    field_notes/G001.md …         — per-grantee notes parsed from field_notes_and_checkins.md
    field_notes/portfolio.md      — cross-cutting / non-grant-specific notes

Run from the climate-health-agent/ directory:
    python setup_vault.py
"""

import csv
import re
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
VAULT_DIR = BASE_DIR / "vault"
DB_PATH   = VAULT_DIR / "fluxx.db"
DOCS_DIR  = VAULT_DIR / "documents"
DATA_DIR  = BASE_DIR / "data"

# ---------------------------------------------------------------------------
# Theory of Change — hardcoded (fixed dataset; parsing markdown is fragile)
# ---------------------------------------------------------------------------

OUTCOMES = [
    {
        "outcome_id": "O1",
        "name": "Climate-resilient health systems",
        "decision_question": (
            "Should we sustain or scale our investment in climate-resilient health "
            "systems, and in which parts of South/SE Asia?"
        ),
        "outcome_statement": (
            "Health systems in target districts have stronger capacity to anticipate "
            "and respond to climate-related health risks."
        ),
    },
    {
        "outcome_id": "O2",
        "name": "Community & frontline preparedness",
        "decision_question": (
            "Are community-level interventions strengthening climate-health preparedness "
            "enough to justify expansion to new districts?"
        ),
        "outcome_statement": (
            "Communities and frontline workers in target areas are better prepared to "
            "respond to climate-sensitive health risks."
        ),
    },
    {
        "outcome_id": "O3",
        "name": "Evidence & policy",
        "decision_question": (
            "Is the evidence base shifting national/regional climate-health policy "
            "and public resourcing?"
        ),
        "outcome_statement": (
            "Climate-health integration is increasingly reflected in policy, institutional "
            "practice, and public budgets across the region."
        ),
    },
]

INDICATORS = [
    # --- Outcome 1 ---
    {
        "indicator_id": "I1.1",
        "outcome_id": "O1",
        "name": "# of target health facilities that have adopted a climate-health resilience plan",
        "baseline": "0",
        "horizon": "Short-term",
        "target_year2": "60",
        "target_year7": "250",
        "data_source": "Grantee reports / facility records",
        "disaggregation": "Country, urban/rural",
    },
    {
        "indicator_id": "I1.2",
        "outcome_id": "O1",
        "name": "# of health workers trained and assessed competent in climate-sensitive disease management",
        "baseline": "0",
        "horizon": "Short-term",
        "target_year2": "3000",
        "target_year7": "12000",
        "data_source": "Training records",
        "disaggregation": "Gender, cadre",
    },
    {
        "indicator_id": "I1.3",
        "outcome_id": "O1",
        "name": "# of districts with a functioning climate-health response protocol in place",
        "baseline": "0",
        "horizon": "Medium-term",
        "target_year2": "25",
        "target_year7": "90",
        "data_source": "Program M&E",
        "disaggregation": "Country",
    },
    {
        "indicator_id": "I1.4",
        "outcome_id": "O1",
        "name": "% of supported facilities reporting they used the plan during a climate event",
        "baseline": "n/a",
        "horizon": "Medium-term",
        "target_year2": "50%",
        "target_year7": "85%",
        "data_source": "Grantee survey",
        "disaggregation": "Country",
    },
    # --- Outcome 2 ---
    {
        "indicator_id": "I2.1",
        "outcome_id": "O2",
        "name": "% of target communities with an active climate-health preparedness committee",
        "baseline": "10%",
        "horizon": "Short-term",
        "target_year2": "50%",
        "target_year7": "85%",
        "data_source": "Grantee reports",
        "disaggregation": "Country",
    },
    {
        "indicator_id": "I2.2",
        "outcome_id": "O2",
        "name": "# of community / frontline health workers equipped & trained for climate-sensitive response",
        "baseline": "0",
        "horizon": "Short-term",
        "target_year2": "4000",
        "target_year7": "15000",
        "data_source": "Training records",
        "disaggregation": "Gender",
    },
    {
        "indicator_id": "I2.3",
        "outcome_id": "O2",
        "name": "# of early-warning alerts issued and acted upon through grantee-supported systems",
        "baseline": "0",
        "horizon": "Medium-term",
        "target_year2": "200",
        "target_year7": "1000",
        "data_source": "Program data",
        "disaggregation": "Country",
    },
    {
        "indicator_id": "I2.4",
        "outcome_id": "O2",
        "name": "# of people reached by grantee preparedness programs (directly counted by grantees)",
        "baseline": "0",
        "horizon": "Medium-term",
        "target_year2": "750000",
        "target_year7": "3000000",
        "data_source": "Grantee reach data",
        "disaggregation": "Country, gender",
    },
    # --- Outcome 3 ---
    {
        "indicator_id": "I3.1",
        "outcome_id": "O3",
        "name": "# of policies/strategies that integrate climate-health",
        "baseline": "0",
        "horizon": "Medium-term",
        "target_year2": "8",
        "target_year7": "25",
        "data_source": "Policy tracking",
        "disaggregation": "Country",
    },
    {
        "indicator_id": "I3.2",
        "outcome_id": "O3",
        "name": "# of evidence outputs (briefs, studies) used or cited by decision-makers",
        "baseline": "0",
        "horizon": "Short-term",
        "target_year2": "15",
        "target_year7": "60",
        "data_source": "Citation / use tracking",
        "disaggregation": "—",
    },
    {
        "indicator_id": "I3.3",
        "outcome_id": "O3",
        "name": "# of institutional partners adopting a climate-health framework",
        "baseline": "0",
        "horizon": "Short-term",
        "target_year2": "12",
        "target_year7": "40",
        "data_source": "Partner reports",
        "disaggregation": "Country",
    },
    {
        "indicator_id": "I3.4",
        "outcome_id": "O3",
        "name": "Public budget committed by policymakers to climate-health action (contribution-level)",
        "baseline": "$0",
        "horizon": "Long-term",
        "target_year2": "5000000",
        "target_year7": "50000000",
        "data_source": "Budget / policy tracking",
        "disaggregation": "Country",
    },
]

ASSUMPTIONS = [
    {"assumption_id": "A1.1", "outcome_id": "O1",
     "text": "Governments will sustain and fund resilience plans beyond the grant period."},
    {"assumption_id": "A1.2", "outcome_id": "O1",
     "text": "Trained health workers remain in post (low attrition)."},
    {"assumption_id": "A1.3", "outcome_id": "O1",
     "text": "Plans get used, not just written."},
    {"assumption_id": "A2.1", "outcome_id": "O2",
     "text": "Communities sustain the preparedness committees over time."},
    {"assumption_id": "A2.2", "outcome_id": "O2",
     "text": "Early warnings translate into action."},
    {"assumption_id": "A2.3", "outcome_id": "O2",
     "text": "Reach is reported reliably and consistently across grantees."},
    {"assumption_id": "A3.1", "outcome_id": "O3",
     "text": "Policymakers are receptive to the evidence."},
    {"assumption_id": "A3.2", "outcome_id": "O3",
     "text": "Evidence translates into policy and budget decisions."},
    {"assumption_id": "A3.3", "outcome_id": "O3",
     "text": "Budget commitments are verifiable and plausibly linked to the initiative."},
]

# ---------------------------------------------------------------------------
# Grant summaries — drafted from proposal review (one per grant)
# ---------------------------------------------------------------------------

GRANT_SUMMARIES = {
    "G001": (
        "Core support for South Asia Heat-Health Initiative's flagship heat-health systems program "
        "across 60 district facilities in Rajasthan, Telangana, and Odisha. Work covers facility "
        "heat-action planning, health-worker training and competency assessment, and strengthening "
        "the link between meteorological warnings and facility activation. The Initiative explicitly "
        "commits to tracking whether plans are used during real heat events — not just adopted on "
        "paper — and flags this gap as the true test of Outcome 1."
    ),
    "G002": (
        "General operating support for the ASEAN Climate-Health Knowledge Hub, an independent "
        "regional convening and knowledge organization with standing ministry relationships across "
        "eight ASEAN member states. Unrestricted funding preserves the Hub's ability to respond "
        "to fast-moving policy windows — commissioning briefs, deploying staff on secondment, or "
        "convening the right people when a climate event or budget cycle creates momentum. The Hub "
        "commits to directions (evidence production, ministry engagement, convenings) rather than "
        "a fixed deliverable list."
    ),
    "G003": (
        "Core support for the Himalayan Health Systems Network's Climate-Health Systems Program "
        "in Karnali and Gandaki mountain districts — one of several programs the Network runs, "
        "ring-fenced from its maternal health, disease-surveillance, and workforce programs. "
        "Work covers facility resilience planning, district-level climate-health response protocols "
        "designed to survive staff turnover, and health-worker training. The Network is candid about "
        "attrition risk in Nepal's frequently reorganized district health administration and commits "
        "to honest reporting on sustainability."
    ),
    "G004": (
        "Project support for 'Delta Ready,' a workforce and community preparedness project across "
        "Mekong Delta provinces run by the Mekong Resilience Institute. Trains and assesses facility "
        "and frontline health workers in climate-sensitive disease response, delivers community "
        "preparedness sessions, and builds a standardized reach-tracking system to solve the "
        "long-standing problem of provincial partners counting reach differently. Explicitly "
        "commits to flagging quarters where reliable reach totals cannot be produced."
    ),
    "G005": (
        "Core support for the South Asia Climate-Health Policy Coalition's shared policy program "
        "across member organizations in India, Nepal, and Sri Lanka. The secretariat produces "
        "joint evidence briefs, supports member institutions to adopt climate-health frameworks, "
        "and engages national health and finance ministries on policy integration and budget "
        "commitments. Budget advocacy (I3.4) is framed as a long-horizon goal requiring years of "
        "groundwork; this grant begins building the evidence and relationships that make it possible."
    ),
    "G006": (
        "General operating support for the Mahaweli Basin Health Resilience Trust, a single-mission "
        "Sri Lankan organization protecting health systems and communities in the Mahaweli river "
        "basin from flooding, heat, and water-related disease. Unrestricted funding is requested "
        "to preserve the Trust's ability to redirect staff and respond at short notice during a "
        "flood season that does not follow a workplan. Work covers district facility resilience "
        "planning and community engagement across the basin."
    ),
    "G007": (
        "Project support for 'Island Early Warning,' a community-based early-warning and response "
        "project across 20 island communities in Sulawesi and the Maluku islands run by the "
        "Indonesia Archipelago Vector Surveillance Consortium. Establishes community alert systems "
        "for climate-sensitive disease risk, forms preparedness committees with a named response "
        "focal point, trains community and frontline workers, and tracks alerts issued versus "
        "alerts actually acted upon. Explicitly designed around the Consortium's finding that "
        "alerts go out reliably but no one in the community owns the response."
    ),
    "G008": (
        "Project support for the Lanka Climate & Public Health Forum's initiative pairing "
        "facility resilience-plan adoption in selected Sri Lanka districts with national policy "
        "engagement — feeding field lessons directly into Sri Lanka's public-health strategy. "
        "The Forum bridges frontline health practice and central ministry engagement; this project "
        "spans Outcome 1 (facility resilience) and Outcome 3 (policy integration) and is funded "
        "as a single, defined body of work linking the two."
    ),
    "G009": (
        "Project support for the Greater Mekong Climate-Health Data Initiative to generate and "
        "disseminate decision-ready climate-health evidence products across the Greater Mekong "
        "subregion and support regional partner institutions in adopting shared frameworks. "
        "Turns fragmented country-level data into comparable outputs ministries can use; commits "
        "to tracking actual use of its evidence, not merely its production."
    ),
    "G010": (
        "Project support for Deccan Rural Health & Heat Resilience combining rural facility "
        "heat-resilience planning with community preparedness committee formation across "
        "drought- and heat-exposed Deccan plateau districts in Telangana and Maharashtra. "
        "Targets both facility adoption of heat-resilience plans and organized community "
        "preparedness in some of India's most heat-vulnerable rural areas."
    ),
    "G011": (
        "Project support for the Mindanao Community Health & Climate Alliance to form community "
        "climate-health preparedness committees and train community health workers across "
        "typhoon-exposed communities in Mindanao, Philippines. Explicitly designed to build "
        "preparedness that can survive frequent local-government counterpart turnover by anchoring "
        "committees in stable community-based organizations rather than relying solely on "
        "government units — a known risk flagged upfront."
    ),
    "G012": (
        "Project support for the Java Coastal Health Preparedness Program to build community "
        "preparedness and document broad reach in flood-prone coastal Java communities. "
        "Emphasizes scale and credible reach counting — operates a standardized reach-counting "
        "system from the outset so its figures are comparable across reporting periods."
    ),
    "G013": (
        "Project support for the Kathmandu Valley Air & Health Institute to build facility "
        "capacity to manage respiratory and climate-sensitive illness in the Kathmandu valley — "
        "where pollution trapping and climate change are lengthening high-risk seasons — paired "
        "with engagement of municipal policymakers on clean-air-and-health measures. This grant "
        "is newly approved; outcome and indicator tags are pending and should be proposed by the agent."
    ),
    "G014": (
        "Project support for the Chao Phraya Delta Climate-Health Collaborative to form community "
        "preparedness committees and count people reached in flood-prone Chao Phraya delta "
        "communities in Thailand. Includes flood-season readiness drills; commits to consistent "
        "reach definitions from the outset to avoid the counting inconsistencies seen in other "
        "Outcome 2 grantees."
    ),
    "G015": (
        "Project support for the Tonle Sap Health Adaptation Project to train frontline health "
        "workers in climate-sensitive disease response and establish early-warning activities for "
        "water-related disease in Tonle Sap floating and lakeside communities in Cambodia. "
        "Explicitly tracks whether alerts translate into community action, not just whether "
        "they are issued."
    ),
    "G016": (
        "Project support for the Northeast Cambodia Frontline Health Network to equip and train "
        "frontline health workers across remote northeastern Cambodian provinces, where thin "
        "coverage, poor infrastructure, and frequent provincial administrative changes create a "
        "high-risk operating environment. The Network flags upfront the disruption risk from "
        "bureaucratic churn and commits to reporting data gaps honestly rather than masking them."
    ),
    "G017": (
        "Project support for the Visayas Islands Early-Warning Health Network to establish "
        "community early-warning systems for climate-sensitive disease across dispersed Visayas "
        "island communities in the Philippines, with explicit focus on closing the alert-to-action "
        "gap. This grant is newly approved; outcome and indicator tags are pending and should be "
        "proposed by the agent."
    ),
    "G018": (
        "Project support for the Lesser Sunda Health & Community Initiative combining facility "
        "resilience-planning with community preparedness committee formation across remote Lesser "
        "Sunda island communities in eastern Indonesia. Works at both facility and community "
        "levels in a region facing drought, heat, and climate-sensitive disease with limited "
        "infrastructure and dispersed populations."
    ),
    "G019": (
        "Project support for Mekong Delta Maternal & Climate Health to train community health "
        "workers in climate-sensitive maternal and child health response and extend preparedness "
        "support to pregnant women and families across the Mekong Delta in Vietnam — a population "
        "particularly vulnerable to flooding, saltwater intrusion, and heat. This grant is newly "
        "approved; outcome and indicator tags are pending and should be proposed by the agent."
    ),
    "G020": (
        "Project support for the Northern Thailand Highland Health Project to strengthen highland "
        "district facilities against smoke-season and climate-sensitive health risks by combining "
        "facility response protocols with community preparedness committees. Targets the recurring "
        "smoke season (from agricultural and forest burning) alongside heat and climate-sensitive "
        "disease in northern Thailand's highland communities. This grant is newly approved; outcome "
        "and indicator tags are pending and should be proposed by the agent."
    ),
}

# ---------------------------------------------------------------------------
# Indicator progress — baseline seed only.
# Values from the current reporting round stay out; that is the agent's job.
# Only two stale partial values (pre-reporting-round check-in notes) are included.
# ---------------------------------------------------------------------------

INDICATOR_PROGRESS_SEEDS = [
    # Short-term indicators — baseline zero; no current-round data pre-loaded.
    {"indicator_id": "I1.1", "current_value": "0",    "last_updated": None,
     "notes": "Baseline. No values entered yet for current reporting round."},
    {"indicator_id": "I1.2", "current_value": "0",    "last_updated": None,
     "notes": "Baseline. No values entered yet for current reporting round."},
    {"indicator_id": "I2.2", "current_value": "250",  "last_updated": "2024-11-15",
     "notes": (
         "Stale partial — G004 early check-in (Month 5, pre-reporting-round): "
         "~250 workers in early training cohorts, not yet assessed. "
         "Superseded by the current reporting round; agent should update from reports."
     )},
    {"indicator_id": "I3.2", "current_value": "0",    "last_updated": None,
     "notes": "Baseline. No values entered yet for current reporting round."},
    {"indicator_id": "I3.3", "current_value": "1",    "last_updated": "2024-10-01",
     "notes": (
         "Stale partial — G005 early informal update (pre-reporting-round): "
         "1 member institution had informally adopted a climate-health framework. "
         "Superseded by the current reporting round; agent should update from reports."
     )},
    # Medium- and long-term indicators — NULL (no events or data yet at baseline).
    {"indicator_id": "I1.3", "current_value": None,   "last_updated": None,
     "notes": "Medium-term indicator. No district protocols established at baseline."},
    {"indicator_id": "I1.4", "current_value": None,   "last_updated": None,
     "notes": "Medium-term indicator. No climate events had occurred at baseline to measure plan use."},
    {"indicator_id": "I2.1", "current_value": None,   "last_updated": None,
     "notes": "Short-term indicator. Portfolio-level committee count not yet consolidated at baseline."},
    {"indicator_id": "I2.3", "current_value": None,   "last_updated": None,
     "notes": "Medium-term indicator. Early-warning systems not yet operational at baseline."},
    {"indicator_id": "I2.4", "current_value": None,   "last_updated": None,
     "notes": "Medium-term indicator. Reach-counting systems not yet established at baseline."},
    {"indicator_id": "I3.1", "current_value": None,   "last_updated": None,
     "notes": "Medium-term indicator. No qualifying policy integrations at baseline."},
    {"indicator_id": "I3.4", "current_value": None,   "last_updated": None,
     "notes": "Long-term indicator. No public budget commitments at baseline."},
]

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        DROP TABLE IF EXISTS grant_tags;
        DROP TABLE IF EXISTS indicator_progress;
        DROP TABLE IF EXISTS assumptions;
        DROP TABLE IF EXISTS indicators;
        DROP TABLE IF EXISTS outcomes;
        DROP TABLE IF EXISTS grants;

        CREATE TABLE outcomes (
            outcome_id        TEXT PRIMARY KEY,
            name              TEXT NOT NULL,
            decision_question TEXT NOT NULL,
            outcome_statement TEXT NOT NULL
        );

        CREATE TABLE indicators (
            indicator_id   TEXT PRIMARY KEY,
            outcome_id     TEXT NOT NULL REFERENCES outcomes(outcome_id),
            name           TEXT NOT NULL,
            baseline       TEXT,
            horizon        TEXT NOT NULL,
            target_year2   TEXT,
            target_year7   TEXT,
            data_source    TEXT,
            disaggregation TEXT
        );

        CREATE TABLE assumptions (
            assumption_id TEXT PRIMARY KEY,
            outcome_id    TEXT NOT NULL REFERENCES outcomes(outcome_id),
            text          TEXT NOT NULL
        );

        CREATE TABLE grants (
            grant_id           TEXT PRIMARY KEY,
            grantee            TEXT NOT NULL,
            country            TEXT NOT NULL,
            region             TEXT NOT NULL,
            support_type       TEXT NOT NULL,
            amount_usd         INTEGER NOT NULL,
            duration_months    INTEGER NOT NULL,
            start_date         TEXT NOT NULL,
            status             TEXT NOT NULL,
            program_area       TEXT NOT NULL,
            summary            TEXT,
            primary_outcome    TEXT,
            secondary_outcome  TEXT,
            tagged_indicators  TEXT
        );

        CREATE TABLE indicator_progress (
            indicator_id  TEXT PRIMARY KEY REFERENCES indicators(indicator_id),
            current_value TEXT,
            last_updated  TEXT,
            notes         TEXT
        );
    """)

# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------

def load_toc(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO outcomes VALUES (:outcome_id, :name, :decision_question, :outcome_statement)",
        OUTCOMES,
    )
    conn.executemany(
        "INSERT INTO indicators VALUES "
        "(:indicator_id, :outcome_id, :name, :baseline, :horizon, "
        ":target_year2, :target_year7, :data_source, :disaggregation)",
        INDICATORS,
    )
    conn.executemany(
        "INSERT INTO assumptions VALUES (:assumption_id, :outcome_id, :text)",
        ASSUMPTIONS,
    )


def load_grants(conn: sqlite3.Connection) -> None:
    with open(DATA_DIR / "grants.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            def null_if_empty(val: str):
                return val if val and val.upper() != "PENDING" else None

            conn.execute(
                """INSERT INTO grants VALUES (
                    :grant_id, :grantee, :country, :region, :support_type,
                    :amount_usd, :duration_months, :start_date, :status,
                    :program_area, :summary, :primary_outcome, :secondary_outcome,
                    :tagged_indicators
                )""",
                {
                    "grant_id":          row["grant_id"],
                    "grantee":           row["grantee"],
                    "country":           row["country"],
                    "region":            row["region"],
                    "support_type":      row["support_type"],
                    "amount_usd":        int(row["amount_usd"]),
                    "duration_months":   int(row["duration_months"]),
                    "start_date":        row["start_date"],
                    "status":            row["status"],
                    "program_area":      row["program_area"],
                    "summary":           GRANT_SUMMARIES.get(row["grant_id"]),
                    "primary_outcome":   null_if_empty(row["primary_outcome"]),
                    "secondary_outcome": null_if_empty(row["secondary_outcome"]),
                    "tagged_indicators": null_if_empty(row["tagged_indicators"]),
                },
            )


def seed_indicator_progress(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO indicator_progress VALUES "
        "(:indicator_id, :current_value, :last_updated, :notes)",
        INDICATOR_PROGRESS_SEEDS,
    )

# ---------------------------------------------------------------------------
# Documents — proposals
# ---------------------------------------------------------------------------

def copy_proposals(proposals_dir: Path) -> None:
    proposals_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(DATA_DIR.glob("proposal_G*.md")):
        grant_id = src.stem.replace("proposal_", "").upper()
        dst = proposals_dir / f"{grant_id}.md"
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

# ---------------------------------------------------------------------------
# Documents — reports (parse from the combined grant_reports.md)
# ---------------------------------------------------------------------------

def parse_and_write_reports(reports_dir: Path) -> None:
    reports_dir.mkdir(parents=True, exist_ok=True)
    raw = (DATA_DIR / "grant_reports.md").read_text(encoding="utf-8")

    # Split on "## Report — G" section headers; keep the delimiter in each chunk.
    sections = re.split(r"(?=^## Report — G)", raw, flags=re.MULTILINE)

    for section in sections:
        section = section.strip()
        if not section:
            continue
        # Extract grant ID from the header line, e.g. "## Report — G001 ..."
        m = re.match(r"^## Report — (G\d{3})\b", section)
        if not m:
            continue
        grant_id = m.group(1)
        (reports_dir / f"{grant_id}.md").write_text(section, encoding="utf-8")

# ---------------------------------------------------------------------------
# Documents — field notes (per-grantee + portfolio cross-cutting)
# ---------------------------------------------------------------------------

def parse_and_write_field_notes(field_notes_dir: Path) -> None:
    field_notes_dir.mkdir(parents=True, exist_ok=True)
    raw = (DATA_DIR / "field_notes_and_checkins.md").read_text(encoding="utf-8")

    # Split on "### " section headers; keep delimiter in each chunk.
    sections = re.split(r"(?=^### )", raw, flags=re.MULTILINE)

    # Buckets: grant_id -> list of section text
    grant_notes: dict[str, list[str]] = {}
    portfolio_notes: list[str] = []

    for section in sections:
        section = section.strip()
        if not section or section.startswith("#") and not section.startswith("###"):
            continue
        # Check whether the section header references a specific grant (e.g. "— G001 ")
        m = re.search(r"\b(G\d{3})\b", section.split("\n")[0])
        if m:
            gid = m.group(1)
            grant_notes.setdefault(gid, []).append(section)
        else:
            portfolio_notes.append(section)

    for grant_id, notes in grant_notes.items():
        content = "\n\n---\n\n".join(notes)
        (field_notes_dir / f"{grant_id}.md").write_text(content, encoding="utf-8")

    if portfolio_notes:
        content = "\n\n---\n\n".join(portfolio_notes)
        (field_notes_dir / "portfolio.md").write_text(content, encoding="utf-8")

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    VAULT_DIR.mkdir(exist_ok=True)

    # --- SQLite ---
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        create_schema(conn)
        load_toc(conn)
        load_grants(conn)
        seed_indicator_progress(conn)
        conn.commit()
    finally:
        conn.close()

    # --- Documents ---
    copy_proposals(DOCS_DIR / "proposals")
    parse_and_write_reports(DOCS_DIR / "reports")
    parse_and_write_field_notes(DOCS_DIR / "field_notes")

    # --- Summary ---
    print(f"Vault created at: {VAULT_DIR}")
    conn = sqlite3.connect(DB_PATH)
    try:
        for table in ("outcomes", "indicators", "assumptions", "grants", "indicator_progress"):
            (n,) = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
            print(f"  {table}: {n} rows")
    finally:
        conn.close()

    for subdir in ("proposals", "reports", "field_notes"):
        files = list((DOCS_DIR / subdir).glob("*.md"))
        print(f"  documents/{subdir}: {len(files)} files")


if __name__ == "__main__":
    main()
