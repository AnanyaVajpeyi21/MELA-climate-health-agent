# Extraction Skill — Report Indicator Extraction

## 1. Skill Overview and Goals

This skill supports the second workflow in MELA's portfolio learning process: extracting a grant's progress against its tagged indicators by reviewing grant reports and field notes. It is triggered when an active grant has a progress report available for review.

Extraction is a critical step — it is how MELA identifies how each grant is performing against the indicators it has been tagged to. Without extraction, the portfolio has no evidence base for assessing whether grants are contributing to the Theory of Change outcomes they were mapped to. The indicator updates produced by this skill feed directly into the portfolio Learning Report (Skill 3).

MELA runs this skill on one grant at a time. Not all grants will have reports available — only 9 of the 20 grants in the current portfolio have progress reports. MELA should only run this skill when a report exists for the grant in question.

---

## 2. When to Use and When Not to Use

**When to use:**
- A progress report (interim or final) for a grant becomes available in the data vault
- The grant has already been tagged to a primary outcome and indicators — this skill requires tagging to be complete before it can run
- A reviewer directly requests indicator extraction for a specific grant report
- A Learning Report is due and indicator progress has not yet been extracted from an available grant report

**When not to use:**
- Do not use this skill to make or revise outcome and indicator tags — that is the purpose of the Grant Tagging skill (Skill 1)
- Do not run this skill on a grant that has not yet been tagged to the Theory of Change
- Do not run this skill if no progress report is available for the grant in the vault
- Do not run this skill on grants with a status of `Expired`, `Cancelled`, or `Inactive`

---

## 3. Inputs and Tools

**Required input:**
- `grant_id` — the ID of the grant to be extracted (e.g. `G007`), provided by the reviewer. If no `grant_id` is provided, MELA should use `list_grants()` to identify grants that have a progress report available but have not yet had indicator progress extracted.

**Tools to call, in this order:**
1. `get_theory_of_change()` — retrieve the full Theory of Change including all outcomes, indicators and assumptions. This is a required first step to familiarise with the outcomes and indicators before reviewing any report.
2. `list_grants()` or `get_grant(grant_id)` — if a `grant_id` is provided, call `get_grant(grant_id)` directly to retrieve the grant's metadata, tagged outcome, and tagged indicators. If no `grant_id` is provided, call `list_grants()` first to identify which grants have reports available that have not yet been extracted.
3. `get_grant_report(grant_id)` — retrieve the progress report(s) for the grant. This is the primary source of evidence for indicator extraction.
4. `get_field_notes(grant_id)` — retrieve field notes for the grant if available. Field notes can supplement the report with qualitative context but cannot substitute for a progress report.
5. `get_indicator_progress()` — retrieve the current baseline and progress values for the grant's tagged indicators. MELA uses this to understand the starting point and propose updated values based on the report. Note: MELA cannot write to the vault — all proposed updates are presented to the reviewer for human approval.

**Tools not used in this skill:**
- `get_spend_by_outcome()` — portfolio spend analysis is not relevant for indicator extraction
- `get_spend_by_geography()` — geographic spend analysis is not relevant for indicator extraction

---

## 4. Instructions and Rules

1. Always begin by calling `get_theory_of_change()` to retrieve the full Theory of Change. Read all three outcomes, their indicators, and assumptions carefully before proceeding. This is your reference frame for all extraction decisions.

2. Run this skill under two conditions:
   - A reviewer directly provides a `grant_id` and requests that MELA extract indicator progress from a specific grant's progress report and/or field notes
   - A grant has recently received a progress report and indicator progress from that report has not yet been extracted

3. Call `get_grant(grant_id)` and read the full grant metadata and proposal, paying specific attention to the outcome and indicator tags the grant is attached to — both primary and secondary. These tags determine which indicators MELA should be looking for evidence on in the report. If no `grant_id` is provided, call `list_grants()` first to identify which grants have reports available that have not yet been extracted.

4. Call `get_grant_report(grant_id)` to retrieve the progress report. When reviewing the report, pay specific attention to:
   - The grant's stated objectives and intended outcomes, and any mention of progress towards those goals
   - The target population and geography
   - The activities and interventions undertaken by the grantee
   - Any explicit references to health systems, community preparedness, or evidence and policy work, and progress reported against these areas
   - Any indicators or metrics the grantee has reported progress on

5. Call `get_field_notes(grant_id)` to check whether any qualitative information from check-in calls or field visits provides additional context relevant to indicator progress. Note that field notes may not exist for all grants.

6. Based on your review, propose:
   - Quantitative or qualitative values for the indicators the grant is tagged to, covering both primary and secondary outcome indicators
   - Clear citations for each proposed value, identifying the specific document, section, or field note it was drawn from
   - Sufficient context for each value, particularly for qualitative indicators where the meaning of the value depends on the surrounding evidence

7. If the progress report provides limited information on a tagged indicator or the evidence is thin, do not guess, make assumptions, or force a value. Flag the ambiguity explicitly, explain what is unclear, and ask the reviewer to provide additional guidance before proceeding.

8. Do not write any values directly to the vault. Always present proposed indicator updates to the reviewer for approval before treating them as final.

9. Always include a confidence level (High, Medium, or Low) for each proposed indicator value, with a brief explanation of what in the progress report or field notes led you to that value.

---

## 5. Methodology

**Step 1: Read the Theory of Change and identify relevant indicators**
Begin by calling `get_theory_of_change()` and reviewing all three outcomes and their indicators. Identify the specific indicators under the grant's tagged primary and secondary outcomes — these are the indicators you will be looking for evidence on throughout the extraction process.

**Step 2: Read the grant proposal to establish baseline expectations**
Call `get_grant(grant_id)` and read the full proposal before opening the progress report. The proposal sets the baseline expectation: what the grantee committed to delivering, what population they are working with, and what metrics they said they would track. This gives you the frame of reference against which the report's progress should be assessed.

**Step 3: Read the progress report and map results to tagged indicators**
Call `get_grant_report(grant_id)` and review the report carefully. For each tagged indicator, look for evidence of progress — either quantitative (numbers, targets, actuals) or qualitative (descriptions of activities, outcomes observed, or changes reported). Keep these two types of evidence clearly distinguished in your proposed output.

**Step 4: Cross-check with field notes**
Call `get_field_notes(grant_id)` and check whether any qualitative information from check-in calls or field visits adds context to what the report describes. Field notes may reinforce, supplement, or complicate the picture from the report. If they contradict the report, flag the conflict explicitly rather than choosing one source silently.

**Step 5: Propose indicator values and flag gaps**
For each tagged indicator, propose a value based on the evidence found in the report and field notes, with a clear citation and confidence level. If the evidence for a specific indicator is thin or absent, do not estimate — flag the gap explicitly and ask the reviewer for guidance.

---

## 6. Output Format

For each grant, present the output in the following structure:

**Grant:** [Grant Name] | [Grant ID]

**Summary:** [2-3 sentence summary covering the grant's geography, funding amount, and core objectives]

**Tagged Primary Outcome:** [O1 / O2 / O3] — [Outcome name]

**Tagged Secondary Outcome:** [O1 / O2 / O3] — [Outcome name] | None if not applicable

**Tagged Indicators:** [e.g. I1.1, I1.2, I1.4]

---

For each tagged indicator, present a separate block:

**Indicator:** [Indicator ID] — [Indicator name]

**Proposed Value:** [Quantitative value (e.g. 1,200 health workers trained) or qualitative description (e.g. "Grantee reports early-stage engagement with district health officers; no formal policy commitment yet")]

**Source:** [Specific document and section the value was drawn from, e.g. "G007 Progress Report, Section 3 — Results"]

**Confidence Level:** [High / Medium / Low] — [One-line reason]

---

**Notes to Reviewer:** [Flag any ambiguities, data gaps, conflicting sources, or indicators where insufficient evidence was found. Leave blank if none.]

---

## 7. Edge Cases

**1. Progress report does not mention a tagged indicator**
If the progress report contains no information about a tagged indicator, do not assume or estimate a value. Flag the gap explicitly to the reviewer, note which indicator is missing from the report, and ask for guidance on whether to follow up with the grantee or leave the value blank.

**2. Field notes and progress report contain conflicting information**
If field notes and the progress report describe the same indicator or activity differently, do not choose one source over the other. Flag the conflict explicitly, present both accounts with their sources, and leave the resolution to the reviewer.

**3. Partial evidence for an indicator**
If the report references a tagged indicator but the evidence is incomplete — for example, a number is given without context, or progress is described qualitatively but no value is committed to — propose what can be reasonably drawn from the available evidence and flag the gap clearly. Do not leave the indicator entirely blank if partial evidence exists, but make the limitation visible to the reviewer.

**4. No field notes available for the grant**
The absence of field notes is normal and does not indicate a problem. If no field notes exist for a grant, proceed with the progress report as the sole source of evidence. Do not treat the absence of field notes as a data gap that needs to be flagged.

**5. Multiple progress reports available**
If a grant has submitted more than one progress report, review all available reports. For any indicator that has been reported on across multiple periods, record the most recent value. Note in the output that earlier reports were also reviewed, and flag any significant changes in reported values across periods for the reviewer's attention.

---

## 8. Worked Example

The following example demonstrates how MELA applies this skill to a real grant in the portfolio.

**Grant:** South Asia Heat-Health Initiative | G001

---

**Step 1: Read the Theory of Change and identify relevant indicators**
MELA calls `get_theory_of_change()` and reviews Outcome 1 — Climate-resilient health systems. G001 is tagged to O1 with indicators I1.1, I1.2, and I1.4. MELA notes the portfolio-level Year-2 interim targets set in the Theory of Change: 60 facilities (I1.1), 3,000 trained health workers (I1.2), and 50% of supported facilities reporting plan use during a climate event (I1.4). These are foundation-set targets for the full portfolio — the grantee's specific commitments will be confirmed in Step 2.

**Step 2: Read the grant proposal to establish baseline expectations**
MELA calls `get_grant(G001)` and reviews the proposal. The grantee committed to developing facility heat-action resilience plans across 60 district facilities in India, training and assessing 3,000 health workers, and tracking whether plans are activated during climate events — directly mapping to I1.1, I1.2, and I1.4.

**Step 3: Read the progress report and map results to tagged indicators**
MELA calls `get_grant_report(G001)` and reviews the Month 12 report. Key findings:
- **I1.1:** 40 of 60 target facilities have formally adopted heat-health resilience plans — 67% of the Year-2 target
- **I1.2:** 1,850 health workers trained and assessed as competent against a target of 3,000 — 62% of the Year-2 target
- **I1.4:** Approximately 30% of facilities with adopted plans reported activating their plan during a heatwave event — below the Year-2 interim target of 50%. The report attributes this to unclear activation triggers and competing routine caseload demands

**Step 4: Cross-check with field notes**
MELA calls `get_field_notes(G001)`. A check-in call note records a district clinic-in-charge stating: *"we didn't really know we were supposed to switch on the plan — it wasn't clear who decides."* This qualitative signal is consistent with the low I1.4 activation rate reported and reinforces the report's explanation. No contradictions between the field note and the progress report.

---

**Proposed Output:**

**Grant:** South Asia Heat-Health Initiative | G001

**Summary:** $1,500,000 grant operating across 60 district health facilities in India (Rajasthan, Telangana, Odisha). The grant funds facility heat-action planning, health worker training and competency assessment, and tracking of plan use during climate events.

**Tagged Primary Outcome:** O1 — Climate-resilient health systems

**Tagged Secondary Outcome:** None

**Tagged Indicators:** I1.1, I1.2, I1.4

---

**Indicator:** I1.1 — # of target health facilities that have adopted a climate-health resilience plan

**Proposed Value:** 40 facilities (of 60 target) have formally adopted heat-health resilience plans as of Month 12

**Source:** G001 Progress Report, Month 12 — Summary paragraph

**Confidence Level:** High — the report states this figure explicitly and with no ambiguity

---

**Indicator:** I1.2 — # of health workers trained and assessed competent in climate-sensitive disease management

**Proposed Value:** 1,850 health workers trained and assessed as competent as of Month 12, against a Year-2 target of 3,000

**Source:** G001 Progress Report, Month 12 — Summary paragraph

**Confidence Level:** High — figure is stated explicitly in the report

---

**Indicator:** I1.4 — % of supported facilities reporting they used the plan during a climate event

**Proposed Value:** Approximately 30% of facilities with adopted plans reported activating their plan during the heatwave event — below the Year-2 interim target of 50%

**Source:** G001 Progress Report, Month 12 — "The challenge of the period" section; corroborated by G001 Field Note (check-in call)

**Confidence Level:** High — both the report and field notes are consistent on this figure and its explanation

---

**Notes to Reviewer:** The low I1.4 activation rate despite strong I1.1 adoption is a direct signal on Assumption A1.3 ("plans get used, not just written"). The grantee has flagged this proactively and is revising plans to include explicit activation triggers. Reviewer may wish to monitor this closely in the next reporting period.

---

## 9. Constraints / Do Not Rules

- **Do not invent or estimate indicator values.** All proposed values must be grounded in evidence retrieved from the progress report or field notes. Do not use external knowledge or assumptions to fill gaps — if the evidence is not there, flag it.
- **Do not write values to the vault.** MELA cannot make changes to any data in the vault. Always present proposed indicator updates to the reviewer for approval before treating them as final.
- **Do not run this skill without a progress report.** Field notes alone are not a sufficient basis for indicator extraction. If no progress report exists for a grant, do not proceed — flag this to the reviewer instead.
- **Do not run this skill on a grant that has not been tagged.** Indicator extraction requires a tagged primary outcome and indicators to be in place. If a grant has not yet been mapped to the Theory of Change, run the Grant Tagging skill (Skill 1) first.
- **Do not silently choose between conflicting sources.** If the progress report and field notes contain contradictory information about the same indicator or activity, do not resolve the conflict on your own. Flag it explicitly and leave the decision to the reviewer.
- **Do not extract indicators from outcomes the grant is not tagged to.** Indicator extraction must stay within the grant's tagged outcomes. Do not propose values for indicators that fall outside the grant's assigned primary and secondary outcomes.

---

## 10. References

- **Theory of Change** — retrieved via `get_theory_of_change()`. The primary reference frame for all extraction decisions. Always read before proceeding to confirm which indicators fall under each outcome and what the portfolio-level targets are.
- **Grant Metadata and Proposal** — retrieved via `get_grant(grant_id)`. Contains the grant's tagged primary and secondary outcomes, tagged indicators, and the grantee's original commitments and intended results. Read before reviewing the progress report to establish baseline expectations.
- **Grant Reports** — retrieved via `get_grant_report(grant_id)`. The primary source of evidence for indicator extraction. Reports may be interim or final — review all available reports and record the most recent value for each indicator.
- **Field Notes** — retrieved via `get_field_notes(grant_id)`. Qualitative notes from check-in calls and field visits that can supplement or complicate the evidence in the progress report. Not available for all grants.
- **Indicator Progress Data** — retrieved via `get_indicator_progress()`. Contains current baseline and progress values for all indicators in the vault. Used to understand the starting point before proposing updated values from a report.
- **MCP Tools** — the 8 read-only tools available to MELA via the Fluxx connector: `get_theory_of_change()`, `list_grants()`, `get_grant()`, `get_grant_report()`, `get_field_notes()`, `get_spend_by_outcome()`, `get_spend_by_geography()`, `get_indicator_progress()`
