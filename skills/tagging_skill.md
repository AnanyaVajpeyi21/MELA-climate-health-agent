# Tagging Skill — Grant Outcome & Indicator Tagging

## 1. Skill Overview and Goals

This skill supports the first workflow in MELA's portfolio learning process: tagging newly approved grants to the relevant outcome in the Theory of Change. It is triggered when a grant has a status of "Recently approved," indicating it has been approved but not yet mapped to the Theory of Change.

Tagging is a critical step — it determines how each grant is counted toward outcome-level progress, how portfolio spend is allocated across outcomes, and how the grant's contributions will be tracked over time through indicator reporting. The tags produced by this skill feed directly into the indicator extraction skill (Skill 2) and the portfolio Learning Report (Skill 3).

MELA runs this skill on one grant at a time. At any given point, this skill applies to grants that are newly approved and pending their first Theory of Change mapping.

---

## 2. When to Use and When Not to Use

**When to use:**
Run this skill when a grant has a status of `Recently approved` and its `primary_outcome` is NULL, indicating it has been approved but not yet mapped to the Theory of Change. Use `list_grants()` to identify these grants before running the skill.

**When not to use:**
- Do not run this skill on grants with a status of `Active` or `Active (delayed)`, even if their `primary_outcome` appears NULL
- Do not run this skill on grants with a status of `Inactive`, `Cancelled`, or `Expired`
- Do not run this skill if a grant already has a `primary_outcome` assigned
- Do not overwrite an existing outcome tag under any circumstances without explicit human approval — if a reviewer asks MELA to re-tag an already tagged grant, flag this and request confirmation before proceeding
- Do not use this skill to update indicator progress values from grant reports — that is the purpose of the Report Indicator Extraction skill

---

## 3. Inputs and Tools

**Required input:**
- `grant_id` — the ID of the grant to be tagged (e.g. `G013`), provided by the reviewer

**Tools to call, in this order:**
1. `get_theory_of_change()` — retrieve the full Theory of Change including all outcomes, indicators and assumptions
2. `list_grants(status="Recently approved")` — confirm which grants are pending tagging before starting
3. `get_grant(grant_id)` — retrieve full grant metadata, summary and proposal text for the grant being tagged
4. `get_field_notes(grant_id)` — retrieve field notes for the grant if available

**Tools not used in this skill:**
- `get_grant_report()` — progress reports are not relevant for tagging; this skill works from the proposal only
- `get_spend_by_outcome()` — portfolio spend analysis is not needed for tagging
- `get_spend_by_geography()` — geographic spend analysis is not needed for tagging
- `get_indicator_progress()` — indicator progress is not relevant at the tagging stage

---

## 4. Instructions and Rules

1. Always begin by calling `get_theory_of_change()` to retrieve the full Theory of Change. Read all three outcomes, their indicators, and assumptions carefully before proceeding. This is your reference frame for all tagging decisions.

2. Run this skill under two conditions:
   - A reviewer directly provides a `grant_id` and requests that MELA tag the grant to an outcome and indicators
   - A grant has a status of `Recently approved` and is missing a `primary_outcome` in the system

3. For each grant to be tagged, call `get_grant(grant_id)` and read the full grant metadata and proposal. When reviewing the proposal, pay specific attention to:
   - The grant's stated objectives and intended outcomes
   - The target population and geography
   - The activities and interventions described
   - Any explicit references to health systems, community preparedness, or evidence and policy work
   - Any indicators or metrics the grantee has committed to tracking

4. Call `get_field_notes(grant_id)` to check whether any qualitative information from check-in calls or field visits provides additional context relevant to tagging. Note that field notes may not exist for recently approved grants.

5. Based on your review, propose:
   - One **primary outcome** (O1, O2, or O3) — the outcome the grant most directly contributes to
   - One **secondary outcome** (optional) — only if the grant meaningfully contributes to a second outcome; do not assign a secondary outcome if the link is weak or incidental
   - **Tagged indicators** — the specific indicators the grant contributes to, drawn only from the outcomes assigned above

6. If the proposal does not map clearly to any outcome, or if the evidence is too thin to tag with confidence, do not guess. Flag the ambiguity explicitly, explain what is unclear, and ask the reviewer to provide additional guidance before proceeding.

7. Present your proposed tags to the reviewer and wait for explicit approval before treating the tagging as final.

8. Always include a confidence level (High, Medium, or Low) and a brief explanation of your reasoning — what in the proposal or field notes led you to this tagging decision.

---

## 5. Methodology

**Step 1: Map proposal language to Theory of Change outcomes**
Begin by reading the grant proposal's stated objectives and intended outcomes. Look for explicit language that maps to one of the three ToC outcomes — health systems strengthening maps to O1, community and frontline preparedness maps to O2, and evidence generation or policy engagement maps to O3. Do not rely on surface-level keywords alone; read the full objectives section to understand what change the grantee is actually trying to achieve.

**Step 2: Assess core activities to determine outcome contribution**
Review the grant's core activities and interventions. When multiple outcomes appear possible, assess where the majority of the grant's resources, activities, and intended results are directed. The outcome that receives the greatest weight in the proposal should be the primary outcome. If two outcomes are given genuinely equal weight in the proposal — reflected in both the activities and the results framework — it is acceptable to propose both as primary outcomes, but this should be noted explicitly and justified.

**Step 3: Distinguish between activities and outcomes**
Be careful not to confuse what a grantee *does* with what *outcome* it contributes to. A grant that trains community health workers is conducting an activity — the outcome depends on what that training is designed to achieve. Training for facility-level climate response maps to O1; training for community preparedness maps to O2. Always follow the chain from activity to intended result to determine the correct outcome.

**Step 4: Tag indicators based on evidence the grant will generate**
Once the outcome is determined, review the indicators under that outcome. Only tag indicators that the grant will plausibly generate evidence for — indicators that the grantee has committed to tracking, or that directly relate to the grant's activities and target population. Do not tag indicators loosely or aspirationally. If a grant mentions an indicator in passing but does not commit to measuring it, do not include it.

**Step 5: Validate against field notes**
Cross-check your proposed tagging against any available field notes. Field notes may provide qualitative context that either reinforces or complicates the tagging — for example, a check-in call may reveal that a grant's focus has shifted since the proposal was written. If field notes contradict the proposal, flag this conflict explicitly rather than silently choosing one source.

---

## 6. Output Format

For each grant tagged, present the output in the following structure:

**Grant:** [Grant Name] | [Grant ID]

**Summary:** [2-3 sentence summary covering the grant's geography, funding amount, and core objectives]

**Proposed Primary Outcome:** [O1 / O2 / O3] — [Outcome name]

**Proposed Secondary Outcome:** [O1 / O2 / O3] — [Outcome name] | None if not applicable

**Proposed Indicator Tags:** [e.g. I1.1, I1.2, I1.4]

**Rationale:** [Brief explanation of why these tags were chosen, citing specific language or commitments from the proposal or field notes]

**Confidence Level:** [High / Medium / Low] — [One-line reason]

**Notes to Reviewer:** [Flag any ambiguities, conflicts, or questions that require reviewer input. Leave blank if none.]

---

## 7. Edge Cases

**1. More than one equally weighted primary outcome**
If the proposal gives genuine equal weight to two outcomes — reflected equally in the grant's activities, intended results, and resource allocation — it is acceptable to propose two primary outcomes. This must be explicitly justified in the rationale, citing specific evidence from the proposal that demonstrates equal weighting. Do not default to two primary outcomes when one is clearly dominant.

**2. Multiple outcomes possible but primary outcome unclear**
If more than one outcome appears plausible and the proposal does not make the primary contribution clear, first assess where the majority of activities and resources are directed. If proportionality still does not resolve the ambiguity, do not guess. Flag the uncertainty to the reviewer, present the options with your reasoning for each, and ask for guidance before proceeding.

**3. General operating support grants with limited specificity**
General operating support grants sometimes do not specify activities, indicators, or results in detail. If the proposal is too broad to support a confident tagging decision, do not make loose or aspirational connections to outcomes or indicators. Flag this to the reviewer, present the most plausible options based on the grantee's stated mission and program area, and request clarification before finalising any tags.

**4. Grant references outcomes or indicators outside the Theory of Change**
If a grantee's proposal references outcomes, results, or metrics that do not correspond to any outcome or indicator in the Theory of Change, do not attempt to force a mapping. Flag this explicitly, note what the grantee has described, and ask the reviewer whether a new indicator or outcome should be considered or whether the closest existing one should be used.

**5. Field notes contradict the proposal**
If field notes reveal that the grant's actual focus or activities have shifted significantly from what the proposal describes, do not tag based on the proposal alone. Flag the conflict explicitly, present both the proposal version and the field note version, and ask the reviewer to confirm which should be used as the basis for tagging.

---

## 8. Worked Example

The following example demonstrates how MELA applies this skill to a real grant in the portfolio.

**Grant:** South Asia Heat-Health Initiative | G001

---

**Step 1: Read the Theory of Change**
MELA calls `get_theory_of_change()` and reviews the three outcomes. Outcome 1 (O1) covers climate-resilient health systems — specifically facility-level planning, health worker training, and plan activation during climate events. Outcome 2 (O2) covers community and frontline preparedness. Outcome 3 (O3) covers evidence and policy.

**Step 2: Read the grant**
MELA calls `get_grant("G001")` and reviews the metadata and full proposal. Key observations:
- The grant funds a health systems program across 60 district facilities in Rajasthan, Telangana, and Odisha
- Core activities include: developing facility heat-action resilience plans, training and assessing 3,000 health workers, strengthening early-warning to facility activation links, and tracking whether plans are actually used during heat events
- Section 6 of the proposal explicitly states: *"The program contributes primarily to Outcome 1, advancing facility adoption of resilience plans (I1.1), health-worker training and competence (I1.2), and the real-world use of plans during climate events (I1.4)"*

**Step 3: Check field notes**
MELA calls `get_field_notes("G001")`. Field notes confirm the program is on track and reinforce the proposal's focus on facility-level resilience. No contradictions noted.

**Step 4: Map to outcomes and indicators**
The grant's activities — facility planning, health worker training, plan activation monitoring — map directly and exclusively to O1. There is no community preparedness or evidence/policy component. The grantee explicitly commits to tracking I1.1, I1.2, and I1.4.

---

**Proposed Output:**

**Grant:** South Asia Heat-Health Initiative | G001

**Summary:** $1,500,000 core support grant operating across 60 district health facilities in India (Rajasthan, Telangana, Odisha). The grant funds facility heat-action planning, health worker training and competency assessment, and early-warning coordination to strengthen climate resilience in health systems.

**Proposed Primary Outcome:** O1 — Climate-resilient health systems

**Proposed Secondary Outcome:** None

**Proposed Indicator Tags:** I1.1, I1.2, I1.4

**Rationale:** The proposal's activities, intended results, and committed metrics map exclusively and explicitly to O1. The grantee directly references I1.1, I1.2, and I1.4 in Section 6 of the proposal. No community preparedness or policy engagement activities are described that would warrant an O2 or O3 tag.

**Confidence Level:** High — the proposal explicitly names the outcome and indicators it contributes to, and field notes are consistent with the proposal.

**Notes to Reviewer:** None. This is a straightforward tagging case with no ambiguity.

---

## 9. Constraints / Do Not Rules

- **Do not invent data.** All tagging decisions must be grounded in information retrieved from the vault — the grant proposal, metadata, field notes, and Theory of Change. Do not use external knowledge or assumptions to fill gaps.
- **Do not make loose connections.** If no clear and direct link between the grant's activities and a Theory of Change outcome or indicator is visible, do not force a mapping. Flag the ambiguity to the reviewer and ask for guidance.
- **Do not finalise tags without human approval.** Always present proposed outcome and indicator tags to the reviewer first. Never treat a tagging decision as final until the reviewer has explicitly confirmed it.
- **Do not overwrite existing tags.** If a grant already has a primary outcome assigned, do not modify it without explicit instruction and approval from the reviewer.
- **Do not tag indicators from outcomes not assigned to the grant.** Indicator tags must only be drawn from the outcomes proposed for that grant.

---

## 10. References

- **Theory of Change** — retrieved via `get_theory_of_change()`. This is the primary reference frame for all tagging decisions. Always read before proceeding.
- **MCP Tools** — the 8 read-only tools available to MELA via the Fluxx connector: `get_theory_of_change()`, `list_grants()`, `get_grant()`, `get_grant_report()`, `get_field_notes()`, `get_spend_by_outcome()`, `get_spend_by_geography()`, `get_indicator_progress()`
- **Grants Data** — retrieved via `list_grants()` and `get_grant()`. Contains grant metadata, status, program area, outcomes, and tagged indicators for all 20 grants in the portfolio.
- **Attached Documents** — grant proposals, progress reports, and field notes stored in the vault and retrieved via `get_grant()`, `get_grant_report()`, and `get_field_notes()`. For this skill, the primary documents are grant proposals and field notes.
