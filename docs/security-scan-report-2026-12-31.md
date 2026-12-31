# Security scan report, 2026-12-31

Version 0.21.5 (Unreleased). Scope: merge of upstream [#467](https://github.com/jacob-bd/gemini-notebook-mcp-cli/pull/467)
plus the fork's alias resolution in batch and cross-notebook name lists. Scanners ran on 1b342f6, before fix 0d07466.

| Tool | Result |
|---|---|
| Gitleaks | 0 leaks (history) |
| Bandit (src, scripts) | 0 High, 0 Medium, 60 Low |
| Semgrep (owasp-top-ten, python, secrets) | 0 findings; files over 300 KB skipped |
| Trivy | `uv.lock`: 0 vulnerabilities. Stale local worktree lockfile: see triage |
| OSV-Scanner | `uv.lock`: no issues |
| TruffleHog (git) | 0 verified, 10 unverified |
| config-audit | 21 Critical, 9 High, 64 Medium, almost all in user-level plugins and settings outside this repository; CLAUDE.md Medium entries are keyword matches |
| mcp-exfil-scan | clean, 0/100 |
| skill-audit | data/SKILL.md rated CRITICAL by keyword heuristics, not verified as false positives; file unchanged in this merge |
| skillspector (no LLM, data/) | 100/100, 22 documentation heuristics, not verified as false positives; files unchanged |
| mcps-audit (src/notebooklm_tools/mcp only) | 0 Critical, 7 High, 74 Medium pattern matches, not reviewed one by one; directory unchanged |

Not run: CodeQL (no workflow), mcp-scan, skillspector LLM mode and Jev triage (all opt-in).

## Fixed (found by Codex review)

- High: a notebook titled like another notebook's ID could be selected, and deleted by `batch delete`, when the
  real target was not in the list. Alias targets and UUIDs are no longer matched against titles.
- Two edge cases of that fix: a self-referencing alias and an alias value with surrounding spaces.

## Open

- Medium, predates this merge: MCP `batch` delete accepts `confirm=True` without `approved_ids`
  (open since 2026-12-28; requiring it changes the MCP contract).
- Behaviour change, intended: a saved alias now wins over a title of the same text, so
  `nlm batch delete --notebooks <name> --confirm` targets the aliased notebook.
- Open items from earlier reports were not re-checked.

## Triage / left by design

- Bandit Low: left by design.
- TruffleHog: unverified URI hits are dummy credentials in `tests/test_base_url_resolution.py` and older reports.
- Trivy: `.claude/worktrees/great-grothendieck-d2ff01/uv.lock` (old local worktree, not part of the repository)
  has docutils 0.22.4 (CVE-2026-144963 High, CVE-2026-144966 Medium) and pypdf 6.21.4 (CVE-2026-150312 High).

## Independent validation

- Codex (read-only): no finding on the default-language merge; 1 High and 2 Medium on alias resolution (High fixed,
  one Medium intended, one pre-existing and open). Re-review confirmed the High fixed and raised the two edge cases,
  fixed afterwards with tests but not re-reviewed by Codex.
- Jev: merge behaviour and each fix `verified`.
- Tests: 3373 passed, 45 skipped. Ruff lint clean.
