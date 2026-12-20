---
name: verify-citations
license: MIT
description: Audit legal citations, exact quotations, and legal currentness in an existing memo, brief, or contract using Open Alvary MCP tools with conservative rate-limit pacing and six fixed verification statuses.
---

# Open Alvary Citation & Quote Verification

Follow this six-step workflow whenever auditing legal citations, statutory quotations, or legal-status claims in an existing memo, brief, filing, or contract.

## Step 1 — Read Best Practices First

Read and apply `../best-practices/SKILL.md` before issuing any tool calls. Enforce all grounding, rights, withdrawal, coverage, and non-advice rules throughout the audit.

## Step 2 — Extract All Citations Up Front and Pace Requests Conservatively

- Read the full draft first and extract every distinct legal citation, quoted passage, and claimed legal status into a checklist before making MCP tool calls.
- **Batch conservatively:** issue at most **2–3 concurrent tool calls** at a time and pace calls well inside Starter's **60 requests per minute** budget.
- **Stop cleanly on `429`:** if any call returns HTTP `429` or `rate_limited` mid-audit, **stop immediately** (do not retry in a tight loop). Output the verification table for all completed rows, list the remaining unchecked citations clearly, and state the retry wait time from the error response (see `/docs/errors#rate_limited`).

## Step 3 — Resolve Every Citation

- Call `resolve_citation` for each extracted citation (passing `as_of` and language whenever specified or implied by the draft).
- If `resolve_citation` returns multiple candidate works, language editions, or versions, report the ambiguity explicitly rather than silently choosing one.
- Inspect `get_source` when needed to check whether a matched record has cleared text, is a record without a published text, or is `withdrawn`.
- If a citation is unresolved, check `search_catalogue` and `get_coverage` before concluding it is `Not held in Open Alvary`. Never claim a cited law does not exist solely because Open Alvary does not hold it.
- If a tool returns `jurisdiction_not_included`, report that the citation falls outside the plan's active jurisdiction(s) and direct the user to `/console/access` to update **Plan and limits**.

## Step 4 — Verify Exact Quotes Strictly with `check_claim`

- Use `check_claim` **strictly for exact quoted words** (at least 40 normalised characters, or the full words of the cited part) and status as of date, returning a publisher-signed `oa-receipt-1` receipt (or an `oa-receipt-2` receipt with status `matches_as_published` where a later law changed the words checked).
- **Never mark `oa-receipt-2` (`matches_as_published`) as `Quote verified`:** a later law modified the provision after the published text was issued. Call `get_legal_changes` (or inspect `amending_anchor_id`), explain the unapplied amendment clearly, and classify the row as `Repealed / Amended`.
- Remember that `check_claim` does **not** judge whether a provision supports a paraphrase and does not give legal advice.
- If the draft contains a **paraphrase** (or a quote too short or too spread out for `check_claim`, triggering `quote_too_short` or `quote_too_spread`), fetch the exact text of the cited part with `get_anchor` or `retrieve_evidence` so the reader can compare the passage directly, and classify the row as `Paraphrase — read passage`.
- Never mark a paraphrase as `Quote verified`.

## Step 5 — Check Legal Currentness and Relationships

- For every resolved provision, run `check_currentness` (passing `as_of` and jurisdiction where applicable), `get_relationships`, and `get_legal_changes` (with `locator` where applicable) to detect repeals, substitutions, wording amendments, `unapplied_changes`, commencements, superseding enactments, or judicial treatments.
- If a multilingual instrument is cited, also call `list_expressions` to confirm the edition's language authority and prevailing-language rule.
- If `check_currentness`, `get_source`, or `get_anchor` returns `withdrawn`, classify the row as `Withdrawn` and advise stopping use of that text immediately.

## Step 6 — Output the Structured Verification Table

Present the audit results in a structured Markdown table with columns:

`Citation | Draft Quote / Claim | Status | Verified Reference & Official Link | Notes`

Every row **must** use exactly one of these six fixed statuses:

1. `Quote verified` — exact quoted words matched via `check_claim` (`oa-receipt-1` summary, SHA-256 hash, official URL, and date checked) with no `unapplied_changes` or superseding repeal/amendment conflicting with the claim.
2. `Paraphrase — read passage` — the draft paraphrases or summarises the provision (or quotes fewer than 40 normalised characters / a non-verbatim excerpt); provide the exact anchor reference, official URL, SHA-256 hash, and key text so the reader can check the wording.
3. `Repealed / Amended` — `check_currentness`, `get_relationships`, `get_legal_changes`, or an `oa-receipt-2` (`matches_as_published`) receipt shows the provision or instrument has been repealed, amended, or superseded as of the relevant date; name the repealing or amending instrument, `amending_anchor_id` (if returned), and effective date.
4. `Record without published text — check official copy` — Open Alvary catalogues the instrument as a record without a published text; provide the official URL so the reader can inspect the official text directly.
5. `Withdrawn` — Open Alvary reports the record or text as `withdrawn`; advise stopping use of the withdrawn text immediately.
6. `Not held in Open Alvary` — the instrument or part is not held in Open Alvary's current coverage (per `get_coverage`); verify directly against the official gazette or court publisher.

Close every audit by noting:

- The date checked (`as_of` or current UTC date) and whether any citations were left unchecked due to a `429` stop or `jurisdiction_not_included` refusal.
- That **the official published copy always prevails** and this verification table is not legal advice.
