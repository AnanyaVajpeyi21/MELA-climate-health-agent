"""
run_tagging.py — Workflow 1: Grant Outcome & Indicator Tagging

Loads the tagging skill and runs MELA on a single grant.

Usage:
    python run_tagging.py          # defaults to G013
    python run_tagging.py G017     # tag a specific grant
"""

import asyncio
import sys
from pathlib import Path

from agent import run

# AGENT SKILLS: load the tagging skill (the E&L methodology authored as a
# Markdown document) and inject its full text into the task below, so MELA
# follows it step by step. This is where the "Agent Skills" concept is applied.
SKILL_DOC = (Path(__file__).parent / "skills" / "tagging_skill.md").read_text(encoding="utf-8")


async def tag_grant(grant_id: str) -> None:
    task = f"""
You are running the Grant Outcome & Indicator Tagging skill.

Below is the full skill document with your instructions, methodology, and output format:

{SKILL_DOC}

---

Your task: Tag grant {grant_id} to the Theory of Change.

Follow the skill document above — read the Theory of Change first, then retrieve the grant, then propose the outcome and indicator tags in the specified output format.
"""
    print(f"\n{'=' * 60}")
    print(f"MELA — Tagging Workflow | Grant: {grant_id}")
    print(f"{'=' * 60}\n")

    result = await run(task)
    print(result)


if __name__ == "__main__":
    grant_id = sys.argv[1].upper() if len(sys.argv) > 1 else "G013"
    asyncio.run(tag_grant(grant_id))
