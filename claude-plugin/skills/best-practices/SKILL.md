---
name: best-practices
license: MIT
description: Shared rulebook and orientation for Open Alvary MCP tools. Use when asked what Open Alvary covers, whether Open Alvary can answer a legal question, or as Step 1 before legal-research and verify-citations.
---

# Open Alvary Best Practices

Use this skill as the baseline rulebook whenever working with Open Alvary MCP tools, and whenever a user asks what Open Alvary covers or whether Open Alvary is the right tool for a task.

## 1. Check Coverage Before Making Scope Claims

- Always call `get_coverage` before stating which jurisdictions, document classes, or counts of records Open Alvary holds.
- Never assume Open Alvary holds every statute, regulation, treaty, or judgment in a jurisdiction.
- Absence of search results or an `unavailable` response means Open Alvary does not hold or serve a matching public record within your plan's active jurisdictions — it never proves that a law does not exist.

## 2. Distinguish Cleared Text from Records Without a Published Text

- Open Alvary holds two kinds of public records:
  - **Cleared text:** records whose full legal text has been cleared and published for open reading and verification.
  - **Records without a published text:** catalogue entries with bibliographic details, legal-status metadata, rights status, and links to the official source, without published full text.
- Always refer to those entries in plain language as **records without a published text** (even when raw tool JSON uses an internal counter key), and never describe any plan or record class in shorthand that implies reduced rights or bulk reuse.
- Records without a published text do not grant text reuse rights. When a relevant instrument is a record without a published text, direct the user to the official source link and do not reconstruct its wording from memory.

## 3. Grounding, Accuracy, and Official-Copy Rule

- **The official published copy always prevails** over any catalogue summary, excerpt, or AI output. State this clearly in substantive answers.
- **Never invent citations, section numbers, dates, or quotations.** Never fill missing subsections, schedules, or treaty articles from model memory.
- **Quote only the exact words returned** by `get_anchor`, `retrieve_evidence`, or `search_text`.
- **Never present amended text as current law:** when any returned provision carries `unapplied_changes` (or when `check_claim` returns an `oa-receipt-2` receipt with status `matches_as_published`), a later law changed those words after the published text was captured. Call `get_legal_changes` (with `locator` where applicable) or read the referenced `amending_anchor_id`, and tell the user clearly that the published wording is not current.
- **Never give legal advice.** Provide verified statutory, regulatory, treaty, or case-law text, provenance, and recorded status so the user or qualified legal counsel can apply it.

## 4. Handle `withdrawn` vs. `unavailable` Correctly

- `withdrawn` (from `get_source`, `get_anchor`, or `check_currentness`) means the record or text was previously public and has been withdrawn. **Stop serving that record and its text immediately**, inform the user that it has been withdrawn, and do not quote cached text from it.
- `unavailable` means the requested record or part is not publicly held under that identifier. Do not treat `unavailable` as proof that the law was repealed or never enacted.

## 5. Respect Plan Scope, Jurisdiction Notices, and Rate Limits

- **Scoped plans and Starter notices:** The free Starter plan covers one active jurisdiction plus continental and regional instruments (`aa-*`). When a search omits a jurisdiction filter on a scoped plan, Open Alvary narrows the search to the organisation's active jurisdiction(s) plus `aa-*` and appends a coverage notice. Surface that notice clearly to the user.
- **Out-of-plan refusals:** If a tool returns `jurisdiction_not_included`, explain which active jurisdiction(s) the plan covers and tell the user that an organisation owner can change the active jurisdiction or plan under **Plan and limits** at `https://open.alvary.ai/console/access` (`/console/access`).
- **Rate-limit pacing:** Pace tool calls within Starter limits (**60 requests per minute**, at most **4 concurrent calls**).
- **Clean stop on `429`:** If a request returns HTTP `429` or `rate_limited`, stop issuing further tool calls immediately, report any work already completed, and state the retry wait time (see `/docs/errors#rate_limited`).

## 6. No Whole-Act Harvesting

- Retrieve only the specific provisions needed to answer the user's question.
- Refuse requests to fetch an entire Act, code, or treaty section by section using repeated `get_anchor` calls. If a single provision triggers `result_too_large`, direct the user to read it on Open Alvary or the official published source.

## 7. Know When Open Alvary Is Not the Right Tool

State clearly when Open Alvary cannot answer a request, including:

- Non-African jurisdictions or domestic laws outside current coverage reported by `get_coverage`.
- Legal advice, litigation strategy, contract drafting opinions, or applying law to private facts.
- Unpublished bills, internal agency drafts, or secondary commentary not held in the catalogue.
- Judging whether a free-form paraphrase is legally equivalent to a statute (`check_claim` checks exact quoted words only).
- Verifying court hierarchy or comparative judicial authority where Open Alvary exposes no court-register or jurisdiction-detail MCP tool — explain the missing capability and abstain rather than guessing from search rank or model memory.

## 8. Route to the Appropriate Task Skill

- For multi-step research on African statutes, regulations, treaties, regional instruments, or judgments, follow `../legal-research/SKILL.md` (`legal-research`).
- For auditing citations, exact quotations, and legal currentness in an existing memo, brief, or contract, follow `../verify-citations/SKILL.md` (`verify-citations`).
