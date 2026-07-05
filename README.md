# MELA, the Monitoring, Evaluation & Learning Agent
*An AI agent that helps a small evaluation and learning team track a grantmaking portfolio against its Theory of Change.*

MELA is an interactive AI agent built to support a small, stretched Evaluation and Learning (E&L) team at a globally-focused foundation. It reads the foundation's grant data, including proposals, progress reports, and field notes, to help assess how a grantmaking portfolio is progressing against its seven-year Theory of Change: which outcomes are on track, where spending is going, and where the evidence is thin. MELA proposes; the humans decide.

---

## The problem

A global foundation runs its grantmaking at the intersection of climate and health across selected countries in South and Southeast Asia, guided by a seven-year Theory of Change. All grant records, including grant amount, grant type, proposals, and progress reports, are stored in a grants-management system called Fluxx. Fluxx also houses the Theory of Change itself, its outcomes and indicators, and each grant is tagged to the outcome and indicator it is intended to advance. This tagging is what lets the team track progress against the seven-year timeline and check whether the assumptions behind the Theory of Change are holding.

Fluxx handles the structured side of this work well: it lets the team tag each grant to an outcome, store indicator values, and produce basic analytics such as how much is being spent by country or by outcome. But the most important work still depends on people. Someone has to read every proposal to decide which outcome a grant should be tagged to, comb through each progress report to find and record indicator progress, and periodically make sense of everything collected to write the qualitative narrative reports that tell senior leadership what the grantmaking has actually achieved. For a small, stretched E&L team, this reading and synthesis is slow, repetitive, and easy to fall behind on.

This is the work MELA takes on. It reads the proposals, reports, and field notes, proposes which outcome and indicators each grant should be tagged to, proposes indicator progress drawn from the narratives, and connects the dots across the portfolio to produce a Learning Report every six months. MELA does the reading and the first-pass synthesis; the E&L team reviews, decides, and signs off.

---

## The solution

MELA supports three connected workflows that together make up the E&L team's portfolio-learning cycle. In each, MELA does the reading and proposes an output; a human reviews and decides.

1. **Grant tagging.** When a new grant is approved and entered into Fluxx, MELA reviews its proposal, maps it against the Theory of Change, and proposes the outcome and indicators the grant is intended to contribute to, with a rationale and a confidence level for the reviewer to approve.

2. **Indicator extraction.** When a grant's progress report enters the system, MELA reviews it alongside any field notes or program-officer check-in notes to assess how the grant is performing against its tagged outcomes and indicators. It then proposes indicator updates, citing the exact evidence, for the team to review and record.

3. **Portfolio Learning Report.** Every six months, MELA combs through all active grants that have reported at least once, any field scans or contextual documents the team has provided, and portfolio-wide spend and grant details, to produce a portfolio Learning Report. The report synthesizes trends in outcome and indicator progress, key grantee achievements, and where the Theory of Change assumptions are holding well or may need adjustment.

---

## Architecture

MELA has four components. Data flows in one direction: the vault holds the data, the MCP server exposes it as read-only tools, the ADK agent reads through those tools and reasons over the data guided by its skills, and every output is a proposal for a human to approve.

![MELA architecture](architecture.png)

1. **Synthetic data vault (simulates Fluxx).** Built on SQLite, it holds the structured data (the Theory of Change, grant metadata) as database tables, and the narratives (proposals, progress reports, field notes) as separate document files. This mirrors how a real Fluxx instance separates grant records from their attached documents.

2. **MCP server (the "Fluxx connector").** This is the agent's only path to the vault. It exposes eight read-only tools that the agent calls to run the workflows. It is built with a swappable data provider, so the synthetic vault can later be replaced with a real Fluxx connection without changing the agent or the skills.

3. **ADK agent (MELA).** The orchestrator, built on Google's Agent Development Kit and running on the Gemini 2.5 Flash model. It holds MELA's system prompt (its identity, scope, and guardrails), connects to the MCP tools, and routes each request to the right workflow.

4. **Agent Skills.** Three Markdown files, one per workflow (tagging, indicator extraction, and the Learning Report), that are loaded into the agent at run time. Each skill gives MELA the specific instructions, methodology, and rules for that workflow.

---

## Project structure

```
climate-health-agent/
├── agent.py                  The ADK agent (MELA): Gemini model, system prompt, MCP tools
├── chat.py                   Interactive chat session with MELA
├── setup_vault.py            Builds the synthetic vault (run this first)
├── requirements.txt          Python dependencies
├── architecture.svg          Architecture diagram (editable source)
├── architecture.png          Architecture diagram (rendered)
│
├── mcp_server/
│   ├── server.py             The MCP "Fluxx connector": exposes 8 read-only tools
│   └── provider.py           Reads data from the vault (swappable for real Fluxx)
│
├── skills/                   The 3 Agent Skills (methodology as Markdown)
│   ├── tagging_skill.md
│   ├── extraction_skill.md
│   └── learning_report_skill.md
│
├── run_tagging.py            Workflow 1: tag a grant
├── run_extraction.py         Workflow 2: extract indicator progress from a report
├── run_learning_report.py    Workflow 3: produce the portfolio Learning Report
│
├── data/                     Source synthetic data (CSV + Markdown)
│   ├── grants.csv
│   ├── theory_of_change.md
│   ├── dataset_overview.md
│   ├── proposal_G001.md … proposal_G020.md
│   ├── grant_reports.md
│   └── field_notes_and_checkins.md
│
└── vault/                    Built by setup_vault.py (the "Fluxx" the agent reads)
    ├── fluxx.db              SQLite database
    └── documents/            proposals / reports / field_notes
```

---

## Setup and how to run

All commands below are run in a **terminal** (on Windows, **PowerShell**). Cloning the repository only downloads the files; MELA starts when you run one of the commands below.

### Prerequisites
- Python 3.14 (the version this project was developed and tested on; Python 3.10+ should also work)
- A free Gemini API key (from Google AI Studio)

### Setup

1. **Clone the repository** and open the project folder in PowerShell.

2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

3. **Set your Gemini API key.** MELA reads the key from an environment variable named `Google_API_KEY_Capstone_Agent`. On Windows, set it in PowerShell with:
   ```
   setx Google_API_KEY_Capstone_Agent "your-api-key-here"
   ```
   Then close and reopen PowerShell so the new variable is available. (Never commit your key to the repository.)

4. **Build the synthetic data vault:**
   ```
   python setup_vault.py
   ```
   This creates the SQLite database (`vault/fluxx.db`) and the document folders from the source files in `data/`. Run this once before running any workflow.

When you then run MELA (below), the script automatically loads the three Agent Skills and starts the MCP server for you, so there are no separate commands to start the server or load the skills. The MCP server is built for the synthetic vault but is swappable to connect to a real Fluxx instance when available.

### How to run

Run any of these in PowerShell.

For a quick, single task:
```
python run_tagging.py G013          # propose tags for a grant
python run_extraction.py G001       # extract indicator progress from a report
python run_learning_report.py       # produce the portfolio Learning Report
```

For interactive review work:
```
python chat.py
```
Here the reviewer talks to MELA in a back-and-forth conversation, asking it to tag a grant, following up, challenging a proposal, or asking it to run another workflow, all in one continuous thread. This interactive mode is what makes MELA a thought partner rather than a one-shot tool, and it keeps the human in the loop on every step.

---

## Guardrails and responsible design

MELA was built with the following guardrails:

1. **Read-only by design (enforced in two layers).** MELA can access, review, and synthesize data from the vault, but it cannot write to or change anything in the data vault ("Fluxx"). This is enforced in two places. First, in the code: the MCP server (`mcp_server/server.py`) exposes only read tools (`get_*` and `list_*`), and the data provider (`mcp_server/provider.py`) only ever reads, so there is no mechanism for MELA to alter a record even if it tried. Second, in the system prompt (`agent.py`), MELA is explicitly instructed that it cannot change data and must present every output as a proposal. A human reviewer approves each output and enters it into Fluxx themselves.

2. **Synthetic data only.** All data in the repository is fictional dummy data and does not represent or reproduce any real organization, grant, or person. It exists only to demonstrate what a Fluxx vault looks like and the kind of data MELA reviews. This is stated in `data/dataset_overview.md`.

3. **Evidence-cited, no invented values.** The system prompt and the skills require MELA to cite the exact source text for every proposed value, and to flag a data gap rather than guess. This curbs hallucinated progress.

4. **Propose, don't act (human in the loop).** Every tag and indicator update is a proposal accompanied by a confidence level (High, Medium, or Low). MELA never has the final word on a record; the E&L team reviews and decides.

5. **No secrets in code.** The Gemini API key is read from an environment variable, never hardcoded, and `.gitignore` excludes `.env` and key files from the repository.

---

## Future direction

MELA is built to move from synthetic data to a real Fluxx instance with minimal change. All data access lives in `mcp_server/provider.py`, which is kept deliberately separate from the MCP server (`mcp_server/server.py`). To connect to real Fluxx, only the provider needs to be swapped: a `FluxxProvider` would implement the same methods (calling the live Fluxx API instead of reading the local synthetic vault), and the server, the agent, and the skills would all stay exactly the same. `provider.py` documents this swap.
