# Security Scan Report — 2026-12-11

**Target:** notebooklm-mcp-cli (post-merge origin/main, v0.18.2)  **Git HEAD at scan:** cea3859 (merge of origin/main 4b6fb95)
**Standard:** OWASP APTS-aligned
**Scope:** repository working tree. Bandit on `src`; Semgrep on git-tracked files in `src`, `scripts`, `desktop-extension`, `.github`; global `~/.claude` rows from config-audit are out of scope.

## Result
No code, dependency or secret finding at Medium or above from the dependency, SAST and secret scanners, so nothing was changed. The heuristic skill and MCP scanners still report their matches; the 5 added by this merge are false positive or by design. The Codex review found 4 Medium in upstream code, left open.

## Coverage
| Tool | Ran? | Version | Result / skip reason |
|---|---|---|---|
| Gitleaks | OK | 8.30.1 | 1017 commits, no leaks |
| Bandit | OK | 1.9.4 | `src`: 0 High, 0 Medium, 45 Low |
| Semgrep | OK | pipx | owasp-top-ten, python, secrets: 0 |
| Trivy | OK | 0.76.2 | `uv.lock`: 0 |
| OSV-Scanner | OK | 2.7.1 | 98 packages, no issues |
| TruffleHog | OK | 3.100.1 | git history: 0 verified, 8 unverified (placeholder URI in older reports) |
| config-audit | OK | bundled | 23 Critical, 12 High, 72 Medium, 21 Low; almost all from global `~/.claude`; repo rows are documentation wording |
| mcp-exfil-scan | OK | bundled | `src`: 0/100, CLEAN |
| skill-audit | OK | bundled | `data/SKILL.md` 75/100 (same as last scan); `.skill` 0/100 |
| skillspector | OK | 2.13.7 `--no-llm` | `data/`: 23 issues (13 High, 9 Medium, 1 Low), score 100/100; inspection partial |
| mcps-audit | OK | 1.0.0 | `src`: 3 Critical, 106 High, 349 Medium, 2 Low. The tracked `mcps-audit-report.pdf` it overwrites was restored |
| CodeQL | N/A | - | no CodeQL workflow |
| mcp-scan, skillspector LLM mode, Jev triage of findings | SKIPPED | - | opt-in, no user to consent |

Bundled scanner scripts passed their SHA256 check. Audit log: `/tmp/css-scan-20261211T024102Z.jsonl`, 13 tool runs.

## Fixed
Nothing.

## Left by design
- Bandit Low (45): B110 16, B603 14, B404 4, B607 4, B101 3, B105 2, B106 1, B112 1.
- mcps-audit, new against the pre-merge tree (458 to 460): 2 High AS-008, the `--confirm` options of site creation (`cli/commands/studio.py`, `cli/commands/verbs.py`). By design.
- skillspector, new against the pre-merge tree (20 to 23): EA2 Medium on the `--confirm` row in `references/command_reference.md`, OH3 Medium on prompt-length prose and AS3 Medium on an attribution link, both in `references/interactive-sites-guide.md`. False positive.
- Older heuristic hits were triaged in the [2026-11-27 report](security-scan-report-2026-11-27.md) and not re-reviewed one by one.

## Merge
One conflict, in `src/notebooklm_tools/data/SKILL.md`: upstream text kept, with the fork's "from context without asking" wording. All 5 version files read 0.18.2.

## Verification
- `uv run pytest -q`: 3024 passed, 40 skipped.
- `ruff check`: passed. `uv lock --locked`: passed.
- `uv run pytest -m wizard_e2e`: 41 passed on an export of cea3859 in a path without spaces. Run from the repository folder, 19 failed twice (`Could not run codex command: [Errno 2]` and timeouts) under high machine load. The cause (spaces in the path, or load) is not confirmed. The pre-merge tree also passed 41 from a path without spaces.
- Jev: new log lines expose no cookies, tokens or response bodies above DEBUG (`download.py` verified 0.88, `conversation.py` verified 0.83); new download URLs are validated or resolved first (verified 0.79, below the 0.8 threshold; confirmed by reading `_download_url_sync` and `_resolve_file_viewer_url`).
- Codex read-only review (`codex exec -s read-only`) of `git diff d62d2ed cea3859 -- src`: 4 Medium, below.

## Open from this review (not fixed, upstream code)
All four were checked by reading the code.

| Severity | Location | Issue | Suggested fix |
|---|---|---|---|
| Medium | `services/_research_import_guard.py` (`_env_auth_partition`) | The duplicate-import claim for env auth is keyed on session cookie values, so after a new sign-in an unconfirmed import can be sent again. Upstream added env-cookie auto-import on purpose (CHANGELOG 0.18.0); the fork had no stricter check of its own | Key on a stable account identity |
| Medium | `cli/commands/research.py` (`check_status`) | The wait loop stops on `no_research`, and calls the service without `max_wait`, so the grace period for a just-started task never applies. Upstream lists the early exit as intended; Codex reads it as a regression with `--task-id` | Retry `no_research` for an explicit task within the grace period |
| Medium | `services/research.py` (`_derive_cited_source_positions`) | With citation markers, every numbered line is stripped before bare URLs are read, so links in numbered body text are not counted as cited | Strip only the trailing bibliography |
| Medium | `core/download.py` (`_is_html_login_redirect`) | A generated site containing "Sign in to Google" in its first chunk is rejected as a login page (fails closed) | Rely on the final host or login-page structure |

## Open from earlier reviews
The 2 items from the [2026-12-09 report](security-scan-report-2026-12-09.md) are still present (1 Medium `download_comic`, 1 Low smoke script `--profile`). The older 1 High, 13 Medium, 4 Low from the [2026-12-01 report](security-scan-report-2026-12-01.md) were **not re-checked**. Open in total: 1 High, 18 Medium, 5 Low.
