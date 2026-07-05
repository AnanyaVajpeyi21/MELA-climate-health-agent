"""
chat.py — Interactive multi-turn chat with MELA

Starts a persistent session so the reviewer can have a back-and-forth
conversation with MELA — asking follow-up questions, responding to MELA's
requests, and running any of the three workflows interactively.

Usage:
    python chat.py

Type 'exit' or 'quit' to end the session.
"""

import asyncio
import os
from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StdioConnectionParams, StdioServerParameters
from google.genai import types

# Fail with a clear, actionable message if the key isn't set, instead of a
# raw KeyError — so anyone running this (e.g. a judge) knows exactly what to do.
api_key = os.environ.get("Google_API_KEY_Capstone_Agent")
if not api_key:
    raise SystemExit(
        "Missing API key. Please set the environment variable "
        "'Google_API_KEY_Capstone_Agent' to your Gemini API key "
        "(get a free key from Google AI Studio). See the README for setup steps."
    )
os.environ["GOOGLE_API_KEY"] = api_key

SERVER_PATH = str(Path(__file__).parent / "mcp_server" / "server.py")


# AGENT SKILLS: each skill is the E&L methodology authored as a Markdown
# document in skills/ (tagging, extraction, learning report). load_skill reads
# one in; the three are assembled into CHAT_SYSTEM_NOTE below and appended to
# the agent's instructions — this is where the "Agent Skills" concept is applied.
def load_skill(name: str) -> str:
    path = Path(__file__).parent / "skills" / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def load_context_documents() -> str:
    context_dir = Path(__file__).parent / "context"
    docs = []
    for f in sorted(context_dir.glob("*")):
        if f.suffix.lower() in (".txt", ".md") and f.is_file():
            docs.append(f"=== {f.name} ===\n{f.read_text(encoding='utf-8')}")
    if not docs:
        return ""
    joined = "\n\n".join(docs)
    return f"\n---\n\nADDITIONAL CONTEXT DOCUMENTS (provided by the E&L team)\n\n{joined}\n"


TAGGING_SKILL = load_skill("tagging_skill.md")
EXTRACTION_SKILL = load_skill("extraction_skill.md")
LEARNING_REPORT_SKILL = load_skill("learning_report_skill.md")
CONTEXT_DOCS = load_context_documents()

CHAT_SYSTEM_NOTE = f"""
---

SKILL REFERENCE

The following skill documents are available to guide your work:

=== SKILL 1: GRANT OUTCOME & INDICATOR TAGGING ===
{TAGGING_SKILL}

=== SKILL 2: REPORT INDICATOR EXTRACTION ===
{EXTRACTION_SKILL}

=== SKILL 3: PORTFOLIO LEARNING REPORT ===
{LEARNING_REPORT_SKILL}

When the reviewer asks you to run a skill, follow the relevant skill document above.
{CONTEXT_DOCS}"""


async def chat() -> None:
    mcp_toolset = McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="python",
                args=[SERVER_PATH],
            )
        )
    )

    from agent import SYSTEM_PROMPT
    agent = LlmAgent(
        model="gemini-2.5-flash",
        name="climate_health_el_agent",
        instruction=SYSTEM_PROMPT + CHAT_SYSTEM_NOTE,
        tools=[mcp_toolset],
    )

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="climate_health_el_agent",
        user_id="el_team",
    )
    runner = Runner(
        agent=agent,
        app_name="climate_health_el_agent",
        session_service=session_service,
    )

    context_dir = Path(__file__).parent / "context"
    context_files = sorted(f.name for f in context_dir.glob("*") if f.suffix.lower() in (".txt", ".md") and f.is_file())

    print("\n" + "=" * 60)
    print("MELA — Interactive Chat")
    print("Type 'exit' or 'quit' to end the session.")
    if context_files:
        print(f"Context documents loaded: {', '.join(context_files)}")
    else:
        print("No context documents loaded. Drop .txt or .md files into the context/ folder and restart to include them.")
    print("=" * 60 + "\n")

    while True:
        try:
            user_input = input("Reviewer: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSession ended.")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Session ended.")
            break

        content = types.Content(role="user", parts=[types.Part(text=user_input)])
        response = ""
        async for event in runner.run_async(
            user_id="el_team",
            session_id=session.id,
            new_message=content,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    response = event.content.parts[0].text

        print(f"\nMELA: {response}\n")


if __name__ == "__main__":
    asyncio.run(chat())
