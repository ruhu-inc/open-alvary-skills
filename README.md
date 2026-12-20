# Open Alvary Plugin & Agent Skills

Search and verify African legislation, treaties, regional instruments, and case law inside your AI assistant using the hosted [Open Alvary](https://open.alvary.ai) read-only MCP server and portable Agent Skills.

For plain-English setup instructions across supported AI apps and developer tools, visit **[https://open.alvary.ai/connect](https://open.alvary.ai/connect)**.

## Before You Connect

1. **Create a free Starter account** at [https://open.alvary.ai/console](https://open.alvary.ai/console).
2. **Choose your active jurisdiction** under **Plan and limits** at [https://open.alvary.ai/console/access](https://open.alvary.ai/console/access). The free Starter plan covers one active jurisdiction (Nigeria by default) plus continental and regional instruments (`aa-*`), with up to 60 requests per minute and 4 concurrent requests.
3. **Connect your AI tool** to the hosted Streamable HTTP MCP endpoint:

```text
https://api.open.alvary.ai/mcp
```

You can review or revoke connected AI apps at any time at [https://open.alvary.ai/console/apps](https://open.alvary.ai/console/apps).

## Install the Plugin & Skills

This repository ships thin host manifests pointing to a single shared `skills/` directory and the hosted `https://api.open.alvary.ai/mcp` endpoint:

- **Claude Code:** Run `/plugin install open-alvary --marketplace ruhu-inc/open-alvary-skills` (Claude Code 2.1.275+, uses `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`), or follow the Claude steps at [https://open.alvary.ai/connect](https://open.alvary.ai/connect).
- **Codex:** Install using `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`, or run `codex mcp add open-alvary --url https://api.open.alvary.ai/mcp`.
- **Antigravity:** Run `agy plugin install https://github.com/ruhu-inc/open-alvary-skills` (uses `plugin.json` and `mcp.json`; standalone `mcp_config.json` is also included).
- **Additional host manifests & enterprise setup (preview, pending live verification):**
  - **Microsoft 365 Copilot & Copilot Studio:** See [`clients/ENTERPRISE-SETUP.md`](clients/ENTERPRISE-SETUP.md) for Streamable HTTP + OAuth 2.0 setup guidance.
  - **GitHub Copilot (VS Code):** Copy [`clients/vscode-copilot.mcp.json`](clients/vscode-copilot.mcp.json) to `.vscode/mcp.json` (`"type": "http"` remote Streamable HTTP).
  - **Google Gemini Enterprise & Gemini App:** See [`clients/ENTERPRISE-SETUP.md`](clients/ENTERPRISE-SETUP.md) for Streamable HTTP + OAuth 2.0 setup guidance.
  - **Gemini CLI:** Create a free Starter API key at [https://open.alvary.ai/console/keys](https://open.alvary.ai/console/keys), set `export OPEN_ALVARY_API_KEY=YOUR_API_KEY`, and run `gemini extensions install https://github.com/ruhu-inc/open-alvary-skills` (uses `gemini-extension.json` and loads all three skills; Gemini CLI does not yet support OAuth CIMD).
  - **Claude Cowork:** Uses `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
  - **ChatGPT (Business / Enterprise):** Currently deferred pending OAuth client verification; see [`clients/ENTERPRISE-SETUP.md`](clients/ENTERPRISE-SETUP.md).
  - **Cursor:** Uses `.cursor-plugin/plugin.json` and `mcp.json`.
- **Custom MCP clients:** Point any Streamable HTTP MCP client at `https://api.open.alvary.ai/mcp` (see [https://open.alvary.ai/docs/ai-tools](https://open.alvary.ai/docs/ai-tools)).

## Included Agent Skills

| Skill | Purpose |
|---|---|
| `skills/best-practices/SKILL.md` | Shared rulebook and orientation: coverage checks, cleared text vs. records without a published text, withdrawal handling, Starter jurisdiction notices, rate-limit pacing, and routing. |
| `skills/legal-research/SKILL.md` | Multi-step workflow for researching African statutes, regulations, treaties, regional instruments, and case law with currentness, relationship, and language-authority checks. |
| `skills/verify-citations/SKILL.md` | Rate-limit-aware workflow for auditing citations, exact quotations, and legal status in an existing memo, brief, or contract using six fixed verification statuses. |

## Important Boundaries

- **Official published copy always prevails:** Open Alvary is a read-only public legal catalogue. Always verify consequential legal positions against the official gazetted or court-published copy.
- **Cleared text vs. records without a published text:** Some catalogued records include openly redistributable cleared text, while others are records without a published text (metadata, rights status, and official links only). Absence of a published text does not grant reuse rights.
- **Not legal advice:** Open Alvary tools and skills provide verified legal text, metadata, and provenance — never legal advice.
- **Targeted retrieval only:** Retrieve only the specific provisions needed to answer a question rather than harvesting an entire statute section by section.

## Development & Verification

```bash
python -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest tests/test_package.py
```

## Support & License

- Documentation: [https://open.alvary.ai/docs/ai-tools](https://open.alvary.ai/docs/ai-tools)
- Privacy policy: [https://open.alvary.ai/privacy](https://open.alvary.ai/privacy)
- Contact: `hello@ruhu.ai`
- License: [MIT](LICENSE)
