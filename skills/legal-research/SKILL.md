---
name: legal-research
license: MIT
description: Research African statutes, regulations, treaties, regional instruments, and case law using Open Alvary MCP tools with currentness, relationship, and language-authority verification.
---

# Open Alvary Legal Research

Follow this seven-step workflow whenever researching African legislation, subsidiary legislation, treaties, regional instruments, or judicial decisions with Open Alvary.

## Step 1 — Read Best Practices First

Read and apply `../best-practices/SKILL.md` before issuing any tool calls. Enforce all coverage, grounding, withdrawal, pacing, and non-advice rules throughout the research session.

## Step 2 — Clarify Jurisdiction and Assessment Date (`as_of`)

- Confirm the target jurisdiction (for example Nigeria, Rwanda, Kenya, South Africa, or a regional body under `aa-*`) and whether the user needs the law in force today or on a historical `as_of` date (`YYYY-MM-DD`).
- Pass an explicit jurisdiction filter whenever the target jurisdiction is known.
- If a search omits a jurisdiction on a scoped plan and Open Alvary returns a coverage notice, or if a tool returns `jurisdiction_not_included`, tell the user immediately and point them to `/console/access` where an organisation owner can update the active jurisdiction or plan.

## Step 3 — Search Catalogue and Published Texts

- Use `search_catalogue` to locate candidate laws, treaties, and judgments by title, citation, or keywords (including records without a published text).
- Use `search_text` to search inside cleared published texts (passing `as_of`, jurisdiction, language, or applicable scope where helpful).
- If the user names a specific citation (such as an Act and section), call `resolve_citation` directly to obtain the exact source and anchor identifiers.
- **Zero-match rule:** If a search returns zero matches, call `get_coverage` before commenting on scope. Never state that a law does not exist simply because Open Alvary returned no results.

## Step 4 — Verify Legal Status and Relationships

Before relying on any statute, regulation, treaty, or judgment:

- Call `get_relationships` to check reviewed repeals, amendments, commencements, superseding laws, enabling legislation, judicial treatments, and treaty ratification or domestication links.
- Call `get_legal_changes` (passing `locator` for a specific provision and following `cursor` when paginated) to inspect reviewed substitutions, repeals, wording amendments, renumberings, and insertions affecting a source's text, and whether each published edition already incorporates them.
- Call `check_currentness` on every cited provision (with `as_of` and jurisdiction when relevant) to confirm whether the provision is unchanged, superseded by a newer version, `withdrawn`, or `unavailable`, and whether it was in force and binding on the target date.
- **Handle `unapplied_changes` explicitly:** if any returned passage or currentness result carries `unapplied_changes`, a later law changed its words after the published text was produced. Do not present those words as current law; inspect the referenced `amending_anchor_id` via `get_anchor` (or full history via `get_legal_changes`) and state the amendment provenance and inclusion status plainly.
- When tracking recent updates to a law or jurisdiction, you may also inspect `list_changes` and `get_change` (remembering these record catalogue commits, not every change in a jurisdiction's law).
- Note explicitly that absence of a recorded link, change, or treatment means none is recorded in Open Alvary, not that none exists or that the provision remains in force unaltered.

## Step 5 — Check Multilingual Editions and Language Authority

- For any multilingual instrument — including French, Kinyarwanda, English, Arabic, Portuguese, or bilingual regional treaties and statutes — call `list_expressions` to inspect every published language edition and the instrument's recorded prevailing-language rule.
- Report the recorded language authority of each edition you rely on (such as authoritative, equally authentic, official translation, or unofficial translation).
- **Never treat an unofficial or AI-generated translation as authoritative legal text.**

## Step 6 — Retrieve Exact Passages

- Fetch exact provisions with `retrieve_evidence` or `get_anchor`, and inspect source-level rights and withdrawal status with `get_source`.
- Quote only the exact words returned by Open Alvary.
- If `get_source` or `get_anchor` returns `withdrawn`, stop serving that record and its text immediately and inform the user.
- If a record has no published text, explain that it is a record without a published text, provide the official source link, and do not reconstruct the text from memory.
- Fetch only the specific provisions relevant to the question; never harvest an entire Act part-by-part.

## Step 7 — Deliver a Grounded Research Answer

Include all of the following for every cited provision:

1. **Instrument title, jurisdiction, and exact anchor/section reference** (for example `s. 24(1)(a)` or `art. 12`).
2. **Official published URL** (and Open Alvary link if returned).
3. **SHA-256 hash** of the retrieved text span (or verbatim verification receipt details when used).
4. **Recorded legal status, relationships, and date checked** (`as_of` or current UTC date), plus language authority for multilingual instruments.
5. **Clear disclaimers:** state that the official published copy always prevails and that the response is legal information, not legal advice.
