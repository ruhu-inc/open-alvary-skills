# Enterprise & Organisation MCP Setup Guide

This guide summarises how organisations connect Open Alvary's read-only remote MCP server (`https://api.open.alvary.ai/mcp`) across major workplace AI platforms.

For live verified consumer and agent hosts, always check **[https://open.alvary.ai/connect](https://open.alvary.ai/connect)** and **[https://open.alvary.ai/docs/ai-tools](https://open.alvary.ai/docs/ai-tools)**.

## Shared Connection Parameters

| Setting | Value |
|---|---|
| **Remote MCP URL** | `https://api.open.alvary.ai/mcp` |
| **Transport** | Streamable HTTP (`POST` only; `GET`/`DELETE` return `405 Method Not Allowed`) |
| **Protocols** | MCP `2026-07-28` (`server/discover`) and `2025-06-18` (`initialize`, `2025-03-26` compatible) |
| **Discovery (RFC 9728)** | `https://api.open.alvary.ai/.well-known/oauth-protected-resource/mcp` |
| **Scope** | `corpus:read` (read-only public catalogue, cleared full texts, relationships, legal changes, and change feed) |
| **Account & Organisation Control** | Manage plan jurisdictions at `/console/access` and revoke connected apps at `/console/apps` |

---

## 1. Claude (Team, Enterprise, Desktop, Web, Mobile & Cowork)

- **Status:** Claude Web/Desktop/Mobile and Claude Code are **verified** (`Verified publisher` badge via OAuth CIMD). Claude Cowork is **preview** pending live verification.
- **Organisation setup (Claude Web / Team / Enterprise):**
  1. Open **Settings → Connectors** (or **Plugins → Add custom connector**).
  2. Add `https://api.open.alvary.ai/mcp`.
  3. Sign in to Open Alvary in your browser, select the organisation, and approve read-only `corpus:read` access.
- **Claude Code / Claude Cowork (with Agent Skills):** Install from `ruhu-inc/open-alvary-skills` (uses `.claude-plugin/plugin.json` and `claude-plugin/.claude-plugin/plugin.json`).

---

## 2. Microsoft 365 Copilot & Copilot Studio *(Preview — Enterprise Setup)*

- **Status:** **Preview** pending live enterprise OAuth and schema verification.
- **Target surface:** Microsoft 365 Copilot (Word, Teams, Outlook, M365 Chat) via **Microsoft Copilot Studio** custom MCP connector or Microsoft 365 Declarative Agent.
- **Transport:** Select **Streamable HTTP** pointing at `https://api.open.alvary.ai/mcp` (do not use legacy SSE-only transport).
- **Authentication:** OAuth 2.0 Authorization Code flow with scope `corpus:read`.
  - Because Copilot Studio OAuth connectors may omit the RFC 8707 `resource` query parameter, ensure your OAuth client configuration targets the `https://api.open.alvary.ai/mcp` resource/audience so Open Alvary's organisation approval screen issues an organisation-bound token.
  - Enable **Generative Orchestration** on the Copilot Studio agent so it discovers all 14 read-only Open Alvary tools.
- **GitHub Copilot (VS Code — developer surface, Preview):** Copy [`clients/vscode-copilot.mcp.json`](vscode-copilot.mcp.json) into `.vscode/mcp.json` (or your user MCP settings). VS Code connects over Streamable HTTP (`"type": "http"`) and initiates browser OAuth 2.1 discovery automatically.

---

## 3. Google Gemini (Antigravity, Gemini Enterprise, Gemini App & Gemini CLI)

- **Antigravity:** **Verified** (`agy plugin install https://github.com/ruhu-inc/open-alvary-skills`, OAuth CIMD).
- **Gemini Enterprise (Google Workspace / Agentspace — Preview):**
  - Configure a remote **Streamable HTTP** MCP server at `https://api.open.alvary.ai/mcp`.
  - Configure OAuth 2.0 with scope `corpus:read`, targeting the `https://api.open.alvary.ai/mcp` resource/audience, using Google's managed redirect URI (`https://vertexaisearch.cloud.google.com/oauth-redirect`) with an approved pre-registered client.
- **Gemini App (`gemini.google.com` — Preview):** Add `https://api.open.alvary.ai/mcp` as a custom Streamable HTTP app once enabled for your Google account tier and region.
- **Gemini CLI (Preview):** Uses `gemini-extension.json` with a Bearer API key (`OPEN_ALVARY_API_KEY` from `/console/keys`) until OAuth CIMD or a pre-registered loopback OAuth client is verified.

---

## 4. OpenAI (Codex & ChatGPT Business / Enterprise)

- **Codex:** **Verified** (`codex mcp add open-alvary --url https://api.open.alvary.ai/mcp` + `codex mcp login open-alvary`, OAuth CIMD).
- **ChatGPT (Plus, Business & Enterprise):** **Deferred** pending permanent OAuth `private_key_jwt` or pre-registered PKCE client verification on Open Alvary's identity provider. Check [https://open.alvary.ai/connect](https://open.alvary.ai/connect) for current availability.

---

## Governance & Legal-Safety Reminders

- **Official copy prevails:** Open Alvary is a read-only public legal catalogue; always verify consequential legal positions against the official gazetted or court-published copy.
- **Revocation:** Organisation owners and admins can disconnect any connected AI app immediately at [https://open.alvary.ai/console/apps](https://open.alvary.ai/console/apps).
- **Plan scope:** Starter covers one active jurisdiction plus continental and regional instruments (`aa-*`). Organisation owners can switch jurisdictions or upgrade under **Plan and limits** at [https://open.alvary.ai/console/access](https://open.alvary.ai/console/access).
