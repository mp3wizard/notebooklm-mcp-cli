# Security Scan Report — 2026-12-21 (v0.21.0 merge)

Target: repository root. Merge of origin/main (3 commits, v0.21.0), clean, no conflicts.
Scheduled run (notebooklm-origin-check). Tests after merge: 3177 passed, 40 skipped.

## Tools

| Tool | Result |
|---|---|
| Gitleaks | No leaks (1052 commits) |
| Bandit (src) | 0 High, 0 Medium, 45 Low |
| Semgrep (owasp-top-ten, python, secrets; src) | 0 findings |
| Trivy | 0 vulnerabilities (uv.lock) |
| OSV-Scanner | 0 issues, 99 packages |
| TruffleHog (git) | 0 verified, 8 unverified (see triage) |
| mcp-exfil-scan (src) | 0/100, clean |
| config-audit | 30 Critical / 9 High / 76 Medium, all on the machine-wide Claude config and plugins (outside this repository; not triaged) |
| skill-audit (bundled SKILL.md) | 75/100, keyword heuristics (see triage) |
| skillspector (--no-llm, data/) | 100/100, 13 High + 8 Medium (see triage); several analyzers reported "degraded" |

Not run: mcps-audit, CodeQL, mcp-scan (opt-in), Jev per-finding triage (opt-in).

## Triage

- TruffleHog: all 8 unverified hits are one documentation example URL quoted in older scan reports under `docs/`. Not a secret.
- skillspector (13 High, 8 Medium), all keyword matches on ordinary guidance in the bundled skill docs. No change.
  - High: all 13 lines predate this merge (`/clear`, keychain prompt, config path, "see references/...").
  - Medium, new in this merge (`SKILL.md:629`, `interactive-sites-guide.md:68`): describe the optional Sites prompt and its length limits.
  - Medium, older: `SKILL.md:1176` (pipeline YAML path), `command_reference.md:736` (documents the `--confirm` flag), `interactive-sites-guide.md:101` (attribution link), `studio-prompting-guide.md:104` and `:192` (notebook inspection / source selection without asking), `:344` (prompt advice).
- skill-audit "silent action" (Medium): the guidance says to infer style and prompt "silently" (new lines `SKILL.md:68`, `studio-prompting-guide.md:379`, plus older ones). It reduces clarifying questions only; `SKILL.md:68` keeps the `confirm=True` gate. No change.
- skill-audit "credential access": keyword match on auth documentation. No change.
- Bandit Low: left by design.

No confirmed finding at Medium or above in repository code; nothing fixed.

## Independent review of the upstream diff (src)

- Codex: one Low. `SKILL.md` suggests `focus_prompt=null` for Sites, but the MCP `studio_create` parameter is typed `str`, so an explicit null is rejected. Omitting it or passing `""` works. Upstream issue, left unfixed.
- Jev: "no security vulnerability" verified, but weak (confidence 0.35, input truncated, flagged for review).
