"""Automated manifest parity, schema, skill contract, and standing-rule tests."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path

import jsonschema
import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MCP_ENDPOINT = "https://api.open.alvary.ai/mcp"
HOMEPAGE = "https://open.alvary.ai/connect"
REPO_URL = "https://github.com/ruhu-inc/open-alvary-skills"
SERVER_SCHEMA_URI = "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"
EXPECTED_NAME = "open-alvary"
EXPECTED_VERSION = "1.0.0"
EXPECTED_AUTHOR = {
    "name": "Ruhu, Inc.",
    "email": "hello@ruhu.ai",
    "url": "https://open.alvary.ai",
}

ALL_MANIFEST_PATHS = (
    ROOT / "plugin.json",
    ROOT / "mcp.json",
    ROOT / "mcp_config.json",
    ROOT / "gemini-extension.json",
    ROOT / "server.json",
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".claude-plugin" / "marketplace.json",
    ROOT / ".codex-plugin" / "plugin.json",
    ROOT / ".agents" / "plugins" / "marketplace.json",
    ROOT / ".cursor-plugin" / "plugin.json",
)

SKILL_NAMES = ("best-practices", "legal-research", "verify-citations")

FIXED_VERIFICATION_STATUSES = (
    "Quote verified",
    "Paraphrase — read passage",
    "Repealed / Amended",
    "Record without published text — check official copy",
    "Withdrawn",
    "Not held in Open Alvary",
)

EXPLICIT_NON_TOOL_ALLOWLIST = frozenset(
    {
        "as_of",
        "oa-receipt-1",
        "oa-receipt-2",
        "aa-*",
        "unapplied_changes",
        "amending_anchor_id",
        "matches_as_published",
    }
)
SNAKE_CASE_RE = re.compile(r"^[a-z][a-z0-9_]*_[a-z0-9_]*$")
HTTP_STATUS_RE = re.compile(r"^\d{3}$")

URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
DOCS_PATH_RE = re.compile(r"/docs/[A-Za-z0-9_./#-]*")
STANDALONE_ALVARY_RE = re.compile(r"(?<!Open )\bAlvary\b")
COMMERCIAL_ALVARY_RE = re.compile(r"\bcommercial\s+alvary\b", re.IGNORECASE)
METADATA_ONLY_RE = re.compile(r"\bmetadata-only\b", re.IGNORECASE)
BULK_OR_MIRROR_RE = re.compile(r"\bbulk[- ]download\b|\bmirror(ing|ed|s)?\b", re.IGNORECASE)
PLAN_SCOPE_LINE_RE = re.compile(
    r"\b(starter|plan|plans|tier|tiers|allowance|allowances|limit|limits|scope|jurisdiction|pro|team)\b",
    re.IGNORECASE,
)
COUNTRY_RE = re.compile(r"\bcountry\b", re.IGNORECASE)
COUNTRY_ALLOWLIST_RE = re.compile(r"\bcountry['’]s\s+law\b|\bbilling\s+country\b", re.IGNORECASE)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, flags=re.DOTALL)
    assert match is not None, f"{path} is missing valid YAML frontmatter"
    meta = yaml.safe_load(match.group(1))
    assert isinstance(meta, dict), f"{path} frontmatter must parse as a YAML mapping"
    return meta, match.group(2)


def test_root_manifests_and_shared_metadata() -> None:
    plugin = _load_json(ROOT / "plugin.json")
    mcp = _load_json(ROOT / "mcp.json")
    mcp_config = _load_json(ROOT / "mcp_config.json")
    gemini = _load_json(ROOT / "gemini-extension.json")
    server = _load_json(ROOT / "server.json")

    # Root plugin.json omits $schema for cross-harness compatibility
    assert "$schema" not in plugin
    assert plugin["name"] == EXPECTED_NAME
    assert plugin["version"] == EXPECTED_VERSION
    assert plugin["homepage"] == HOMEPAGE
    assert plugin["repository"] == REPO_URL
    assert plugin["license"] == "MIT"
    assert plugin["author"] == EXPECTED_AUTHOR
    assert plugin["logo"] == "assets/logo.svg"
    assert plugin["skills"] == "./skills"
    assert plugin["mcpServers"] == "./mcp.json"

    prompts = plugin["suggestedPrompts"]
    assert isinstance(prompts, list) and len(prompts) == 3
    assert all(isinstance(p, str) and len(p.strip()) >= 20 for p in prompts)

    shared_description = plugin["description"]
    assert isinstance(shared_description, str)
    assert 1 <= len(shared_description) <= 100

    # Exact remote endpoint wiring per host format
    assert mcp == {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
        "mcpServers": {
            "open-alvary": {
                "type": "streamable-http",
                "url": MCP_ENDPOINT,
            }
        },
    }
    assert mcp_config == {
        "mcpServers": {
            "open-alvary": {
                "serverUrl": MCP_ENDPOINT,
            }
        }
    }
    assert gemini == {
        "name": EXPECTED_NAME,
        "version": EXPECTED_VERSION,
        "description": shared_description,
        "mcpServers": {
            "open-alvary": {
                "httpUrl": MCP_ENDPOINT,
                "headers": {
                    "Authorization": "Bearer ${OPEN_ALVARY_API_KEY}",
                },
            }
        },
    }

    assert server["$schema"] == SERVER_SCHEMA_URI
    assert server["name"] == "ai.alvary.open/open-alvary"
    assert server["version"] == EXPECTED_VERSION
    assert server["description"] == shared_description
    assert server["websiteUrl"] == HOMEPAGE
    assert server["remotes"] == [{"type": "streamable-http", "url": MCP_ENDPOINT}]
    assert server["repository"] == {"url": REPO_URL, "source": "github"}


def test_host_compatibility_manifests_parity() -> None:
    plugin = _load_json(ROOT / "plugin.json")
    shared_description = plugin["description"]
    assert len(shared_description) <= 100

    claude_plugin = _load_json(ROOT / ".claude-plugin" / "plugin.json")
    assert set(claude_plugin) >= {
        "name",
        "version",
        "description",
        "author",
        "homepage",
        "repository",
        "license",
        "skills",
        "mcpServers",
    }
    assert claude_plugin["name"] == EXPECTED_NAME
    assert claude_plugin["version"] == EXPECTED_VERSION
    assert claude_plugin["description"] == shared_description
    assert claude_plugin["author"] == EXPECTED_AUTHOR
    assert claude_plugin["homepage"] == HOMEPAGE
    assert claude_plugin["repository"] == REPO_URL
    assert claude_plugin["license"] == "MIT"
    assert claude_plugin["skills"] == "./skills"
    assert claude_plugin["mcpServers"] == "./mcp.json"

    claude_marketplace = _load_json(ROOT / ".claude-plugin" / "marketplace.json")
    assert claude_marketplace["name"] == EXPECTED_NAME
    assert claude_marketplace["owner"] == {"name": "Ruhu, Inc.", "email": "hello@ruhu.ai"}
    assert claude_marketplace["plugins"] == [
        {
            "name": EXPECTED_NAME,
            "source": "./",
            "description": shared_description,
            "version": EXPECTED_VERSION,
        }
    ]

    codex_plugin = _load_json(ROOT / ".codex-plugin" / "plugin.json")
    assert set(codex_plugin) >= {"name", "version", "description", "skills", "mcpServers"}
    assert codex_plugin["name"] == EXPECTED_NAME
    assert codex_plugin["version"] == EXPECTED_VERSION
    assert codex_plugin["description"] == shared_description
    assert codex_plugin["skills"] == "./skills"
    assert codex_plugin["mcpServers"] == "./mcp.json"

    agents_marketplace = _load_json(ROOT / ".agents" / "plugins" / "marketplace.json")
    assert agents_marketplace["name"] == EXPECTED_NAME
    assert agents_marketplace["plugins"] == [
        {
            "name": EXPECTED_NAME,
            "source": "./",
            "description": shared_description,
            "version": EXPECTED_VERSION,
        }
    ]

    cursor_plugin = _load_json(ROOT / ".cursor-plugin" / "plugin.json")
    assert set(cursor_plugin) >= {
        "name",
        "displayName",
        "logo",
        "version",
        "description",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "skills",
        "mcpServers",
    }
    assert cursor_plugin["name"] == EXPECTED_NAME
    assert cursor_plugin["displayName"] == "Open Alvary"
    assert cursor_plugin["logo"] == "assets/logo.svg"
    assert cursor_plugin["version"] == EXPECTED_VERSION
    assert cursor_plugin["description"] == shared_description
    assert cursor_plugin["author"] == EXPECTED_AUTHOR
    assert cursor_plugin["homepage"] == HOMEPAGE
    assert cursor_plugin["repository"] == REPO_URL
    assert cursor_plugin["license"] == "MIT"
    assert isinstance(cursor_plugin["keywords"], list) and len(cursor_plugin["keywords"]) >= 3
    assert cursor_plugin["skills"] == "./skills"
    assert cursor_plugin["mcpServers"] == "./mcp.json"

    # Dedicated Claude Directory subfolder stays in sync with root skills & endpoint
    cd_root = ROOT / "claude-plugin"
    cd_plugin = _load_json(cd_root / ".claude-plugin" / "plugin.json")
    assert cd_plugin["name"] == EXPECTED_NAME
    assert cd_plugin["version"] == EXPECTED_VERSION
    assert cd_plugin["description"] == shared_description
    assert cd_plugin["homepage"] == HOMEPAGE
    assert cd_plugin["privacyPolicyUrl"] == "https://open.alvary.ai/privacy"
    assert cd_plugin["repository"] == REPO_URL
    assert cd_plugin["license"] == "MIT"
    assert cd_plugin["skills"] == "./skills"
    assert cd_plugin["mcpServers"] == "./.mcp.json"

    cd_mcp = _load_json(cd_root / ".mcp.json")
    assert cd_mcp == {
        "mcpServers": {
            "open-alvary": {
                "type": "http",
                "url": MCP_ENDPOINT,
            }
        }
    }
    for skill_name in SKILL_NAMES:
        assert (cd_root / "skills" / skill_name / "SKILL.md").read_bytes() == (
            ROOT / "skills" / skill_name / "SKILL.md"
        ).read_bytes()
    assert (cd_root / "assets" / "logo.png").read_bytes() == (ROOT / "assets" / "logo.png").read_bytes()
    assert (cd_root / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()

    vscode_mcp = _load_json(ROOT / "clients" / "vscode-copilot.mcp.json")
    assert vscode_mcp == {
        "servers": {
            "open-alvary": {
                "type": "http",
                "url": MCP_ENDPOINT,
            }
        }
    }


def test_branding_assets_present_and_valid() -> None:
    svg_path = ROOT / "assets" / "logo.svg"
    png_path = ROOT / "assets" / "logo.png"

    svg_text = svg_path.read_text(encoding="utf-8")
    assert 'viewBox="0 0 64 64"' in svg_text
    assert "#1a1a1a" in svg_text
    assert "#cda06b" in svg_text

    png_bytes = png_path.read_bytes()
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", png_bytes[16:24])
    assert (width, height) == (512, 512)


def test_server_json_validates_offline_against_vendored_schema() -> None:
    schema = _load_json(ROOT / "contract" / "server.schema.json")
    server = _load_json(ROOT / "server.json")

    assert schema.get("$id") == SERVER_SCHEMA_URI

    # Validate using the schema's declared validator and Draft 2020-12 compatibility
    validator_cls = jsonschema.validators.validator_for(schema)
    validator_cls.check_schema(schema)
    validator_cls(schema, format_checker=FormatChecker()).validate(server)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(server)


def test_tools_snapshot_structure_and_ordering() -> None:
    snapshot = _load_json(ROOT / "contract" / "tools-snapshot.json")
    assert snapshot["schema_version"] == 1

    tools = snapshot["tools"]
    assert len(tools) == 14
    names = [t["name"] for t in tools]
    assert names == sorted(names), "tools in contract/tools-snapshot.json must be in lexicographic order"

    for tool in tools:
        assert set(tool) == {"name", "required_args", "optional_args"}
        req = tool["required_args"]
        opt = tool["optional_args"]
        assert req == sorted(req)
        assert opt == sorted(opt)
        assert not (set(req) & set(opt)), f"overlapping required/optional args on {tool['name']}"

    error_codes = snapshot["error_codes"]
    assert len(error_codes) == 35
    assert error_codes == sorted(error_codes)
    assert len(set(error_codes)) == 35


def test_skills_frontmatter_and_workflow_requirements() -> None:
    skill_dirs = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    assert skill_dirs == sorted(SKILL_NAMES)

    for skill_name in SKILL_NAMES:
        skill_path = ROOT / "skills" / skill_name / "SKILL.md"
        meta, body = _parse_frontmatter(skill_path)
        assert meta["name"] == skill_name
        assert meta["license"] == "MIT"
        assert isinstance(meta["description"], str) and len(meta["description"].strip()) >= 20
        assert body.strip()

    for task_skill in ("legal-research", "verify-citations"):
        _, body = _parse_frontmatter(ROOT / "skills" / task_skill / "SKILL.md")
        step1_match = re.search(r"##\s+Step\s+1\b.*?(?=\n##\s+Step\s+2\b)", body, flags=re.DOTALL)
        assert step1_match is not None, f"{task_skill} missing Step 1 section"
        assert "../best-practices/SKILL.md" in step1_match.group(0)

    _, verify_body = _parse_frontmatter(ROOT / "skills" / "verify-citations" / "SKILL.md")
    for status in FIXED_VERIFICATION_STATUSES:
        assert f"`{status}`" in verify_body, f"verify-citations missing fixed status {status!r}"
    for required_token in ("`get_legal_changes`", "`unapplied_changes`", "`oa-receipt-2`", "`matches_as_published`"):
        assert required_token in verify_body, f"verify-citations missing {required_token}"

    _, research_body = _parse_frontmatter(ROOT / "skills" / "legal-research" / "SKILL.md")
    for required_token in ("`get_legal_changes`", "`unapplied_changes`", "`amending_anchor_id`"):
        assert required_token in research_body, f"legal-research missing {required_token}"


def test_skills_backticked_tokens_match_tools_snapshot() -> None:
    snapshot = _load_json(ROOT / "contract" / "tools-snapshot.json")
    known_tools = {tool["name"] for tool in snapshot["tools"]}
    known_errors = set(snapshot["error_codes"])
    allowed_snake_case = known_tools | known_errors | {"as_of"}

    referenced_tools: set[str] = set()
    unknown_tokens: list[str] = []

    for skill_name in SKILL_NAMES:
        skill_path = ROOT / "skills" / skill_name / "SKILL.md"
        _, body = _parse_frontmatter(skill_path)
        body_no_fences = re.sub(r"```.*?```", "", body, flags=re.DOTALL)

        for token in re.findall(r"`([^`\n]+)`", body_no_fences):
            if token in known_tools:
                referenced_tools.add(token)
            if token in EXPLICIT_NON_TOOL_ALLOWLIST:
                continue
            if token.startswith(("/", "../", "./", "https://")) or HTTP_STATUS_RE.fullmatch(token):
                continue
            if SNAKE_CASE_RE.fullmatch(token) and token not in allowed_snake_case:
                unknown_tokens.append(f"{skill_name}: `{token}`")

    assert not unknown_tokens, f"Unknown backticked snake_case tokens: {unknown_tokens}"
    assert referenced_tools == known_tools, f"Unreferenced tools: {known_tools - referenced_tools}"


def test_standing_rules_wording() -> None:
    files_to_scan = [
        *ALL_MANIFEST_PATHS,
        ROOT / "README.md",
        ROOT / "clients" / "ENTERPRISE-SETUP.md",
        ROOT / "clients" / "vscode-copilot.mcp.json",
        ROOT / "claude-plugin" / "README.md",
        ROOT / "claude-plugin" / ".claude-plugin" / "plugin.json",
        ROOT / "claude-plugin" / ".mcp.json",
        *(ROOT / "skills" / name / "SKILL.md" for name in SKILL_NAMES),
    ]

    violations: list[str] = []
    for path in files_to_scan:
        rel = path.relative_to(ROOT)
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped_urls = URL_RE.sub("", line)
            stripped_docs = DOCS_PATH_RE.sub("", stripped_urls)

            if STANDALONE_ALVARY_RE.search(stripped_urls):
                violations.append(f"{rel}:{lineno}: standalone Alvary mention: {line.strip()}")
            if COMMERCIAL_ALVARY_RE.search(line):
                violations.append(f"{rel}:{lineno}: commercial Alvary mention: {line.strip()}")
            if METADATA_ONLY_RE.search(line):
                violations.append(f"{rel}:{lineno}: forbidden 'metadata-only' phrase: {line.strip()}")
            if BULK_OR_MIRROR_RE.search(stripped_docs):
                violations.append(f"{rel}:{lineno}: forbidden bulk-download/mirror phrase: {line.strip()}")
            if PLAN_SCOPE_LINE_RE.search(line):
                scrubbed = COUNTRY_ALLOWLIST_RE.sub("", line)
                if COUNTRY_RE.search(scrubbed):
                    violations.append(f"{rel}:{lineno}: use 'jurisdiction' not 'country': {line.strip()}")

    assert not violations, "\n".join(violations)
