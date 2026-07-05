# Synthetic Dataset Overview — Climate × Health Initiative (South & SE Asia)

> **All data in this dataset is fictional and created for demonstration only.** Grantee names,
> locations, amounts, reports, and results are invented. Any resemblance to real organizations
> is coincidental. This simulates a foundation's grants data (the kind that would live in **Fluxx**)
> so an AI agent can be built and demonstrated without access to real, private grant data.

## What this models

A foundation commits **$10 million in grants per grantmaking cycle (year-long)** at the intersection
of **climate and health**, focused on **South & Southeast Asia**, guided by a **seven-year Theory of
Change**. This dataset represents one such cycle: **20 grants totalling $10 million**. The Theory of
Change spans a **7-year horizon**, but the grants in this dataset are **initial 24-month grants** — so
progress should be judged against the **Year-2 (interim) targets** in the ToC, not the 7-year goals. An Evaluation &
Learning (E&L) team wants to track whether the portfolio is on track against its **Theory of Change
(ToC)** — which outcomes are progressing (for their stage), where spending is going, whether
assumptions hold, and where more data or money is needed.

**Countries of focus:** India, Nepal, Sri Lanka, Vietnam, Indonesia, Thailand, Philippines,
Cambodia, plus a few regional grantees.

## Key terms

- **Fluxx** — the grants-management software many foundations use to record everything about their
  grants: grant records, grantee reports, due-diligence notes, attached documents, and the tagging of
  grants to Theory-of-Change outcomes and indicators. This dataset simulates the kind of data Fluxx
  holds.
- **General (operating) support** — unrestricted funding given to an organization as a whole, to use at
  its discretion in line with its mission.
- **Core support** — funding for a specific *program or body of work* within an organization that does
  more than one thing (not the whole org, not a single narrow project).
- **Project support** — funding restricted to a specific, defined project with set activities and a
  project budget.

## What Fluxx already does vs. what the AI agent adds

This distinction is the heart of the project's value.

**Fluxx already does (structured, from manual tagging):**
- How much money is spent **by outcome** and **by geography**.
- Which grants are **tagged or untagged** to outcomes and indicators.
- Quantitative progress **where an indicator value has already been entered by hand**.

**The AI agent adds (the qualitative work that today requires a human to read and synthesize):**
- Reads **grant reports, field reports, grantee check-in call notes, and contextual updates** to
  **track and fill in indicator progress from narrative evidence** — the part a human currently
  does by reading every document.
- Surfaces **qualitative trends, grantee achievements and challenges, and contextual shifts**
  (policy changes, climate events, administrative disruptions) that never appear in a tag.
- **Connects the dots into a story** that explains what is behind and *why*, whether assumptions
  still hold, and where to adjust money or collect more data.

In short: *Fluxx reports the numbers you've already entered; the agent reads the unstructured field
reality to update those numbers and tell you what they mean.*

## Files in this dataset

| File | What it holds | Fluxx equivalent |
|---|---|---|
| `theory_of_change.md` | 3 outcomes, each with a decision question, indicators, and assumptions | ToC / outcomes & indicators records |
| `grants.csv` | The 20 grants (metadata + tags) | Grant / request records |
| `grant_proposals.md` | A short proposal summary per grant (read to suggest tags) | Proposal documents / attachments |
| `grant_reports.md` | Grantee progress reports (read to update indicators) | Grantee report documents |
| `field_notes_and_checkins.md` | Check-in call notes, field reports, contextual updates (the qualitative material the agent mines) | Notes, call logs, attachments |

When the project is built, the **structured data** (`grants.csv`, the ToC) becomes tables in a
single **SQLite** file, and the **narratives** (proposals, reports, field notes) become documents
the agent reads — laid out the way Fluxx organizes grants + attachments.

## How the portfolio is structured

- **Total committed:** $10 million across **20 grants** (one grantmaking cycle, year-long).
- **Support types:** Core support, General operating support, Project support.
- **Sizes:** a few large ($1–1.5M), several mid ($500–750k), many small ($250–350k).
- **Tagging:** most grants are already tagged; **4 grants (G013, G017, G019, G020) are newly
  approved and left untagged** — these are the inputs for the agent's "suggest a tag" job.

## Deliberately seeded findings (so a good analysis has something to surface)

The reports and field notes are written so the agent's analysis will surface the following:

1. **Outcome 1 (resilient health systems) — indicators progressing, but the outcome is at risk.**
   Facilities are adopting resilience plans and workers are being trained (I1.1, I1.2 on track),
   **but few facilities actually *used* the plans during a real climate event (I1.4 low)** — which
   challenges **Assumption A1.3 ("plans get used, not just written")**. The activity is happening;
   the intended **outcome** (a system that responds during a real event) is not yet materializing.
2. **Outcome 2 (community & frontline preparedness) — behind.** Early-warning alerts are issued
   but rarely acted upon (I2.3 low), and in several places preparedness committees are **not forming
   at all — stalled by frequent bureaucratic/administrative changes and operating-context
   disruptions** (I2.1 well behind). This challenges **Assumption A2.2 ("early warnings translate
   into action")**. Outcome 2 is also **under-resourced** relative to its targets — a candidate for
   "where to put more money."
3. **Outcome 3 (evidence & policy) — progressing well.** Several 