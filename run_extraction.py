"""
run_extraction.py — Workflow 2: Report Indicator Extraction

Loads the extraction skill and runs MELA on a single grant.

Usage:
    python run_extraction.py          # defaults to G001
    python run_extraction.py G007     # extract a specific grant
"""

import asyncio
import sys
from pathlib import Path

from agent import run

# AGENT SKILLS: load the report-indicator-extraction skill (the E&L methodology
# authored as a Markdown document) and inject its full text into the task below,
# so MELA follows it step by step. This is where the "Agent Skills" concept is applied.
SKILL_DOC = (Path(__file__).parent / "skills" / "extraction_skill.md").read_text(encoding="utf-8")


async def extract_grant(grant_id: str) -> None:
    task = f"""
You are running the Report Indicator Extraction skill.

Below is the full skill document with your instructions, methodology, and output format:

{SKILL_DOC}

---

Your task: Extract indicator progress for grant {grant_id} from its available progress report and field notes.

Follow the skill document above — read the Theory of Change first, then retrieve the grant and its tagged indicators, then review the progress report and field notes, and propose indicator values in the specified output format.
"""
    print(f"\n{'=' * 60}")
    print(f"MELA — Extraction Workflow | Grant: {grant_id}")
    print(f"{'=' * 60}\n")

    result = await run(task)
    print(result)


if __name__ == "__main__":
    grant_id = sys.argv[1].upper() if len(sys.argv) > 1 else "G001"
    asyncio.run(extract_grant(grant_id))
