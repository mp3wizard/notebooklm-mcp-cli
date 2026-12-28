# Security Scan Report — 2026-12-28 (v0.21.4 merge)

Target: repository root. Merge of origin/main (15 commits, v0.21.4), merge commit 348e449, no conflicts.
Scheduled run (notebooklm-origin-check).

## Tools

| Tool | Result |
|---|---|
| Gitleaks | No leaks (1075 commits) |
| Bandit (src) | 0 High, 0 Medium, 46 Low |
| Bandit (tests, scripts, desktop-extension; medium+) | 0 findings |
| Semgrep (owasp-top-ten, python, secrets) | 0 findings; 2 files over 0.3 MB skipped |
| Trivy | `uv.lock`: 0 vulnerabilities. Stale local worktree lockfile: see triage |
| OSV-Scanner | 0 issues, 99 packages |
| TruffleHog (git) | 0 verified, 10 unverified |
| mcp-exfil-scan | 0/100, clean |
| config-audit | 27 Critical, 9 High, 70 Medium, 19 Low; every Critical/High entry is a machine-wide plugin or skill outside this repository (Medium entries not triaged) |
| skill-audit (data/SKILL.md) | "Critical risk" keyword heuristics |
| skillspector (no LLM, data/) | 100/100; 22 SARIF results, same rules and levels before and after the merge |
| mcps-audit | Clean `git archive`: 15 Critical, 225 High, 658 Medium, 3 Low. Pre-merge: 15 / 226 / 653 / 3 |

Not run: CodeQL (no workflow), mcp-scan (opt-in), skillspector LLM mode, Jev triage (opt-in).

## Fixed (found by Codex review, both in the upstream batch delete preview)

- Medium: a notebook title with newlines, ANSI escapes or bidi overrides could forge the list the user approves.
  Non-printable characters are now replaced with spaces in `cli/commands/batch.py`.
- Medium: deletion by tag listed titles cached in `tags.json`, which may be stale or caller-supplied.
  `services/batch.py` now shows the live title (no 100-notebook cap); covers CLI and MCP.
- Two regression tests added. Full suite: 3346 passed, 40 skipped. Wizard end-to-end not run (no setup or skill code changed).

## Open

- Medium (Codex, predates this merge): MCP `batch(action="delete")` accepts `confirm=True` without `approved_ids`,
  and CLI `--confirm` skips the preview. Left as upstream behaviour; requiring the IDs would change the API.
- Low (Codex): `rpc_id`, which may come from `NOTEBOOKLM_RPC_OVERRIDES`, still appears in DEBUG and retry logs.
- A tagged ID that is not in the notebook list keeps its cached title.
- Low (Codex, from the fix): deletion by tag now needs a successful notebook list call even with `--confirm`
  (fails closed). Emoji joined with a zero-width joiner show split in the preview.

## Triage / left by design

- Bandit Low: left by design.
- TruffleHog: unverified URI hits are dummy credentials in the new cases in `tests/test_base_url_resolution.py`
  and in older reports under `docs/`.
- Trivy: `.claude/worktrees/great-grothendieck-d2ff01/uv.lock` (old local worktree, not part of the
  repository) has docutils 0.22.4 (CVE-2026-144963 High, CVE-2026-144966 Medium) and pypdf 6.21.4
  (CVE-2026-150312 High). The tracked `uv.lock` is clean.
- skill-audit, skillspector: heuristic hits on `src/notebooklm_tools/data`, not new. Not verified as false positives.
- mcps-audit, compared by rule, severity, file and line text: 8 new entries, none Critical or High
  (7 AS-003 Medium on the word "delete" in confirmation-gated code and its tests, 1 AS-010 Medium on a test file).
  Pre-existing entries were not reviewed one by one.

## Independent validation

- Codex (read-only): no fork hardening lost in the merge; raised the findings above. Its review of the fix led to
  sanitizing the whole preview line and lifting the list cap; that last change was checked by the test suite only.
- Jev: merge diff (`core`, `utils`, `services`, `mcp`; not `cli`) does not weaken a security control (`contradicted`, 0.66, flagged for review, covered by the
  Codex review); fix diff only hardens the preview (`verified`, 0.97, run before the two follow-up changes).
