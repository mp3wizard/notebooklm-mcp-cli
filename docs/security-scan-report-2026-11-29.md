# Security Scan Report — 2026-11-29

**Target:** notebooklm-mcp-cli (post-merge origin/main, v0.16.11)  **Git HEAD:** e02ae1c (merge of origin/main e72fd0d)
**Standard:** OWASP APTS-aligned
**Scope:** repository working tree. Bandit on `src`, `scripts`, `tests`, `desktop-extension`; Semgrep on git-tracked files not excluded by `.semgrepignore`; global `~/.claude` rows from config-audit are listed but out of scope.

## Result
No code, dependency or secret finding at Medium or above from Bandit, Semgrep, Trivy, OSV-Scanner, Gitleaks or TruffleHog. The heuristic skill and MCP scanners report the same counts as on 2026-11-28. No fix was needed and no dependency changed. Open findings from earlier reviews remain (see below).

## Coverage
| Tool | Ran? | Version | Result / skip reason |
|---|---|---|---|
| Gitleaks | OK | 8.30.1 | 996 commits, no leaks |
| Bandit | OK | 1.9.4 | 0 High, 0 Medium, 4952 Low; 189 potential issues skipped by `# nosec` |
| Semgrep | OK | pipx | owasp-top-ten (140 files), python (140), secrets (264): 0 findings. Files over 300 KB and `.semgrepignore` entries are skipped |
| Trivy | OK | 0.76.1 | `uv.lock`: 0 vulnerabilities (dev dependencies suppressed by default) |
| OSV-Scanner | OK | 2.7.0 | `uv.lock`: 98 packages, 0 vulnerabilities |
| TruffleHog | OK | 3.99.7 | git history: 0 verified, 8 unverified |
| config-audit | OK | bundled | see below |
| mcp-exfil-scan | OK | bundled | 0/100, CLEAN |
| skill-audit | OK | bundled | `.skill` 0/100; `data/SKILL.md` 75/100 |
| skillspector | OK | 2.13.0 `--no-llm` | `data/`: 23 issues, score 100/100; inspection partial |
| mcps-audit | OK | npx cache (`--offline`) | `src`: 446 heuristic hits. It overwrote the tracked `mcps-audit-report.pdf`, which was restored |
| CodeQL | N/A | - | no CodeQL workflow |
| mcp-scan, skillspector LLM mode, Jev triage of findings | SKIPPED | - | opt-in, no user to consent |

## Findings by severity (scanners)
| Severity | Code / dependency / secret tools | Heuristic skill and MCP tools (repo scope) |
|---|---|---|
| Very High / Critical | 0 | mcps-audit 3; `data/SKILL.md` skill-audit rating |
| High | 0 | mcps-audit 100; skillspector 14 |
| Medium | 0 | mcps-audit 341; skillspector 8; config-audit 10 rows |
| Low / Info | Bandit 4952; TruffleHog 8 unverified | mcps-audit 2; skillspector 1 |

- **Bandit Low (left by design):** `src` total 45, unchanged (B101 3, B105 2, B106 1, B110 16, B112 1, B404 4, B603 14, B607 4). The +30 since 11-28 are in tests: 22 in the new `tests/test_cdp_process_lifecycle.py`, 8 from the fork's redirect-guard tests.
- **TruffleHog:** all 8 are URI-detector hits in older `docs/security-scan-report-*.md` files (a placeholder example URL). Not a credential.
- **mcps-audit, skillspector, skill-audit:** counts match the [2026-11-28](security-scan-report-2026-11-28.md) run; triaged as false positive or by design in the [2026-11-27 report](security-scan-report-2026-11-27.md). Rows were not re-reviewed one by one. The only change to `data/` is the version string.
- **config-audit:** 64 Medium, 15 Critical, 8 High, 17 Low. Of these, 10 Medium rows are repo documentation wording (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, unchanged); the rest are user-global `~/.claude` and out of scope.

## Merge
One conflicted file, `utils/cdp.py` (3 hunks). Took upstream's stderr capture, process reaping and stream closing; kept the fork's `# nosec` notes and the debug log when `kill()` fails. `git diff origin/main` on the file shows only those fork additions.

The pending fork hardening from 11-28 (redirect guard, `Secure` cookies) was committed as `3352ec0` before the merge.

## Verification
- `uv run pytest -q`: 2809 passed, 40 skipped.
- `ruff check`: passed. `ruff format --check`: one file, `mcp/tools/auth.py`, already differed from upstream and was left as is.
- Jev: Chrome stderr is drained by a background thread keeping the last 65536 bytes (verified, 0.98); the fork's `cdp.py` differences do not remove upstream's stream closing or wait calls (verified, 0.91).
- Codex read-only review (`codex exec -s read-only`) of `git diff 3352ec0 e02ae1c`: no confirmed security or correctness defect; the conflict resolution keeps upstream behaviour. Codex did not run the full pytest file or test on real Windows (read-only constraint); the full suite result above is from this run.

## Notes from the Codex review (not fixed)
| Severity | Location | Note |
|---|---|---|
| Info | `utils/cdp.py:231` | The last Chrome stderr line is returned unredacted in the startup-failure hint. Same behaviour before this merge; no evidence normal Chrome prints credentials there |
| Info | `tests/test_cdp_process_lifecycle.py:93`, `:114` | No tests for stderr-reader startup failure, `terminate`/`kill` exceptions or a failing final wait, concurrent `close()`, empty stderr or invalid UTF-8 |

## Open from earlier reviews (not fixed)
This merge does not change the affected files.
- 5 Medium from the [2026-11-28 report](security-scan-report-2026-11-28.md): viewer sign-in detection (2) and test coverage (1) in download code, unvalidated upload URL (`core/sources.py`), unchecked auth and RotateCookies redirects (`core/base.py`, `core/cookie_rotation.py`).
- 6 from the [2026-11-27 report](security-scan-report-2026-11-27.md) (1 High, 4 Medium, 1 Low) in `services/research.py`, `services/_research_import_guard.py` and `services/downloads.py`.

## Audit log
`/tmp/css-scan-20261129T060613Z.jsonl`, 14 tool runs recorded.
