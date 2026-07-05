"""
run_learning_report.py — Workflow 3: Portfolio Learning Report

Loads the learning report skill and runs MELA across the full portfolio.

Usage:
    python run_learning_report.py
"""

import asyncio
from pathlib import Path

from agent import run

# AGENT SKILLS: load the portfolio-learning-report skill (the E&L methodology
# authored as a Markdown document) and inject its full text into the task below,
# so MELA follows it step by step. This is where the "Agent Skills" concept is applied.
SKILL_DOC = (Path(__file__).parent / "skills" / "learning_report_skill.md").read_text(encoding="utf-8")


async def learning_report() -> None:
    task = f"""
You are running the Portfolio Learning Report skill.

Below is the full skill document with your instructions, methodology, and output format:

{SKILL_DOC}

---

Your task: Produce a Portfolio Learning Report for the Climate x Health Initiative.

Follow the skill document above. Begin by asking the reviewer whether any additional field-wide contextual documents are available to incorporate. If none are provided, proceed with the data available in the vault.

No additional field-wide contextual documents are available at this time. Proceed using only the data available in the vault.

Note: 4 grants (G013, G017, G019, G020) are newly approved and not yet tagged. You may proceed with the Learning Report using the 16 tagged grants. Flag the untagged grants in the report as a data gap.

Then follow the methodology — read the Theory of Change, review all active grants and their tagged indicators, retrieve indicator progress, analyse portfolio spend, and produce the Learning Report in the structured markdown format specified in the skill document.
"""
    print(f"\n{'=' * 60}")
    print(f"MELA — Learning Report Workflow")
    print(f"{'=' * 60}\n")

    result = await run(task)
    print(result)


if __name__ == "__main__":
    asyncio.run(learning_report())
