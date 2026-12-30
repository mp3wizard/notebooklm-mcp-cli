# Security Scan Report — 2026-12-30 (v0.21.5 merges)

Target: repository root. Scheduled run (notebooklm-origin-check).
Scope: merge commit 5fc3aba (collection null arguments, release action bump), plus the earlier unpushed
v0.21.5 merge ff3b1a6, which had no report. No merge conflicts.

## Tools

| Tool | Result |
|---|---|
| Gitleaks | No leaks (1082 commits) |
| Bandit (src, scripts) | 0 High, 0 Medium, 60 Low |
| Semgrep (owasp-top-ten, python, secrets) | 0 findings; 2 files over 0.3 MB skipped |
| Trivy | `uv.lock`: 0 vulnerabilities. Stale local worktree lockfile: see triage |
| OSV-Scanner | 0 issues, 99 packages |
| TruffleHog (git) | 0 verified, 10 unverified |
| mcp-exfil-scan | 0/100, clean |
| config-audit | 24 Critical, 9 High, 67 Medium; the listed entries are machine-wide settings, plugins and skills outside this repository (not triaged one by one) |
| skill-audit | data/SKILL.md 75/100 keyword heuristics, not verified as false positives; notebooklm-cli.skill 0/100 |
| skillspector (no LLM, data/) | 100/100, documentation heuristics, not verified as false positives |
| mcps-audit | 905 findings against 904 at ff3b1a6 (already includes the v0.21.5 merge); pre-existing entries, Critical and High included, not reviewed one by one. Changed files only: one new AS-010 Medium on the new test file (heuristic: no logging in a test), false positive |

Scanners ran on 5fc3aba, before the fix commit. The fixes were covered by tests, Ruff, Jev and Codex.

Not run: CodeQL (no workflow), mcp-scan, skillspector LLM mode and Jev triage (all opt-in).

## Fixed (found by Codex review of the v0.21.5 merge)

- High: an alias named like a UUID took priority over the real ID, so `nlm chats delete <UUID> --confirm`
  could delete another notebook's chat history. `AliasManager.resolve` now returns UUIDs unchanged.
- Medium: an ID that was not in the notebook list fell back to title substring matching.
  `services/chats.py` no longer matches titles for UUID input.
- Medium (correctness): tags saved under an alias name were orphaned once `tag add/remove` resolved aliases.
  They now move to the notebook ID.
- Three regression tests in `tests/cli/test_alias_safety.py`.

## Open

- Codex P2, rated Low here because it predates the merge and is a correctness issue, not a security one: tags saved under an alias stay there if `tag remove` is given the UUID. Passing the alias moves them.
- Open items from earlier reports (see 2026-12-28) were not re-checked.

## Triage / left by design

- Bandit Low: left by design.
- TruffleHog: unverified URI hits are dummy credentials in `tests/test_base_url_resolution.py` and older reports.
- Trivy: `.claude/worktrees/great-grothendieck-d2ff01/uv.lock` (old local worktree, not part of the repository)
  has docutils 0.22.4 (CVE-2026-144963 High, CVE-2026-144966 Medium) and pypdf 6.21.4 (CVE-2026-150312 High).
  The tracked `uv.lock` is clean.

## Independent validation

- Codex (read-only): the collection/release merge has no finding and keeps fork hardening; the v0.21.5 merge
  raised the three findings above; its review of the fixes found no High; one P2 (tag remove by UUID), rated Low here (first attempt timed out).
- Jev: merge diff does not weaken a control (`verified`, 0.66, flagged for review, covered by Codex);
  v0.21.5 `src` diff (`verified`, 0.72, flagged; Codex found the issues above); fix diff (`verified`, 0.97).
- Tests: 3367 passed, 45 skipped. Ruff lint clean after one import-order fix; `ruff format --check` still
  flags `services/sharing.py`, which this change does not touch.

The working tree also held an uncommitted change (`services/cross_notebook.py`,
`tests/cli/test_notebook_aliases.py`) that was present during scans and tests and is not part of this commit.
