# Security Scan Report — 2026-12-26 (v0.21.3 merge)

Target: repository root. Merge of origin/main (4 commits, v0.21.3), merge commit d1e0d25.
Scheduled run (notebooklm-origin-check).

## Merge

- `utils/cdp.py`: upstream metadata grace wait kept; fork SEC-007 debug logging kept in the poll exception handler.
- `tests/cli/test_setup_wizard.py`: upstream switched a Gemini CLI fixture to Cursor; fork `nosec B108` kept.
- Tests: 3295 passed, 40 skipped. Wizard end-to-end: 42/42 passed from a copy in a path without spaces.
  In the repository path 18 of them fail: the test driver writes a `#!<python>` shebang, which cannot contain spaces.

## Tools

| Tool | Result |
|---|---|
| Gitleaks | No leaks (1063 commits) |
| Bandit (src, scripts) | 0 High, 0 Medium, 60 Low |
| Bandit (tests, medium+) | 22 Medium (B108) before fix, 0 after |
| Semgrep (owasp-top-ten, python, secrets) | 0 findings; 2 files over 0.3 MB skipped |
| Trivy | `uv.lock`: 0 vulnerabilities. Stale local worktree lockfile: see triage |
| OSV-Scanner | 0 issues, 99 packages |
| TruffleHog (git) | 0 verified, 8 unverified |
| mcp-exfil-scan | 0/100, clean |
| config-audit | 29 Critical, 9 High, 73 Medium, mostly machine-wide plugins and skills outside this repository |
| skill-audit (data/SKILL.md) | 75/100 keyword heuristics |
| skillspector (no LLM, data/) | 100/100 heuristic score |
| mcps-audit | 15 Critical, 226 High, 653 Medium, 3 Low; pattern matches, not triaged one by one |

Not run: CodeQL (no workflow), mcp-scan (opt-in), skillspector LLM mode, Jev triage (opt-in).

## Fixed

- Added `nosec B108` to the test lines that use mocked `/tmp` path strings. Test-only; no runtime change.

## Triage / left by design

- Bandit Low: left by design.
- TruffleHog: unverified URI hits in older reports under `docs/`.
- Trivy: `.claude/worktrees/great-grothendieck-d2ff01/uv.lock` (old local worktree, not part of the
  repository) has docutils 0.22.4 (CVE-2026-144963 High, CVE-2026-144966 Medium) and pypdf 6.21.4
  (CVE-2026-150312 High). The tracked `uv.lock` is clean.
- skill-audit, skillspector: heuristics on `src/notebooklm_tools/data`; this merge changed only the version
  in `SKILL.md` and `AGENTS_SECTION.md`.
- mcps-audit: only the AS-001 Critical hits shown in its summary were checked (`scripts/inject_cookies_and_inspect.py`,
  `scripts/inspect_upload_dom.py`): browser-side JavaScript in developer scripts. The rest is not verified.

## Independent validation

- Codex (read-only): no regression in the conflict resolutions, no live Gemini CLI references.
- Jev: `verified` (0.83) that the fork's `cdp.py` delta adds no control-flow change.
