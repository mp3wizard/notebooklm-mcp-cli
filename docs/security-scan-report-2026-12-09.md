# Security Scan Report — 2026-12-09

**Target:** notebooklm-mcp-cli (post-merge origin/main, v0.17.0)  **Git HEAD at scan:** 1abb925 (merge of origin/main c1b5834)
**Standard:** OWASP APTS-aligned
**Scope:** repository working tree. Bandit on `src`, `scripts`, `tests`, `desktop-extension`; Semgrep on git-tracked files not excluded by `.semgrepignore`; global `~/.claude` rows from config-audit are out of scope.

## Result
Scanners found one vulnerable dependency (`filelock`) and a few code and configuration findings. Every Medium finding from the dependency and SAST tools is fixed. The heuristic skill and MCP scanners still report their matches; the ones added by this merge were judged false positive or by design. The Codex review found 1 Medium and 1 Low in upstream code, left open.

## Coverage
| Tool | Ran? | Version | Result / skip reason |
|---|---|---|---|
| Gitleaks | OK | 8.30.1 | 1011 commits, no leaks |
| Bandit | OK | 1.9.4 | 0 High, 9 Medium (fixed), 5145 Low |
| Semgrep | OK | 1.187.0 (pipx) | owasp-top-ten: 3; python: 1 (same logger line); secrets: 0 |
| Trivy | OK | 0.76.2 | `uv.lock`: `filelock` 4.2.4 vulnerable; 0 after upgrade |
| OSV-Scanner | OK | 2.7.1 | 98 packages; `filelock` 4.2.4: 5 Medium, 25 Low; 0 after upgrade |
| TruffleHog | OK | 3.100.1 | git history: 0 verified, 8 unverified |
| config-audit | OK | bundled | 21 Critical, 12 High, 69 Medium, 20 Low; repo rows are documentation wording |
| mcp-exfil-scan | OK | bundled | 0/100, CLEAN |
| skill-audit | OK | bundled | `.skill` 0/100; `data/SKILL.md` 75/100 (unchanged by the merge) |
| skillspector | OK | 2.13.7 `--no-llm` | `data/`: 20 issues, score 100/100; inspection partial |
| mcps-audit | OK | npx cache (`--offline`) | `src`: 3 Critical, 104 High, 349 Medium, 2 Low. The tracked `mcps-audit-report.pdf` it overwrites was restored |
| CodeQL | N/A | - | no CodeQL workflow |
| mcp-scan, skillspector LLM mode, Jev triage of findings | SKIPPED | - | opt-in, no user to consent |

Bundled scanner scripts passed their SHA256 check. Audit log: `/tmp/css-scan-20261209T024307Z.jsonl`, 14 tool runs.

## Fixed
| Severity | Finding | Fix |
|---|---|---|
| Medium (5), Low (25) | `filelock` 4.2.4 advisories | `uv lock --upgrade-package filelock` (4.4.0), `uv sync` |
| Medium | Semgrep: Dependabot has no cooldown (`.github/dependabot.yml`, both ecosystems) | `cooldown: default-days: 7` |
| Medium (9) | Bandit B108 in the new comic tests (`tests/services/test_downloads.py`) | False positive (path given to a mock): `# nosec B108` with reason |
| Semgrep blocking | Logger "credential disclosure" (`core/conversation.py`) | False positive (logs the conversation UUID, not the pagination cursor): `# nosemgrep` with reason |

The `filelock>=3.13.0` floor in `pyproject.toml` is unchanged, so the upgrade applies to the lockfile; a `uv tool install` resolves its own version.

## Left by design
- Bandit Low: `src` total 45, unchanged (B101 3, B105 2, B106 1, B110 16, B112 1, B404 4, B603 14, B607 4).
- TruffleHog: 8 URI-detector hits in older `docs/security-scan-report-*.md` files (placeholder URL).
- mcps-audit, compared with the pre-merge tree (446 to 458 hits): new High are 3 `--confirm` options (AS-008, the commands prompt or pass the flag on) and 1 `open()` of the staged comic file (AS-004, name derived from the chosen output path). New Medium are words such as "delete" in comic help text (AS-003) and package `__init__.py` files (AS-010).
- skillspector: one more EA2 Medium in `references/studio-prompting-guide.md` (19 to 20), on guidance that keeps the confirmation gate.
- Older heuristic hits were triaged in the [2026-11-27 report](security-scan-report-2026-11-27.md) and not re-reviewed one by one.

## Merge
One conflict, in `tests/core/test_download.py`: both sides added tests, both kept. All 5 version files read 0.17.0. One new upstream test failed because the fork locks click 8.5.0, which words the error differently; the assertion now accepts both.

## Verification
- `uv run pytest -q`: 2954 passed, 0 failed, 40 skipped, run after all fixes.
- `ruff check`: passed. `ruff format --check`: `mcp/tools/auth.py` already differed before this merge and was left as is.
- `uv lock --check`: passed.
- Jev: the fix diff changes no runtime behaviour (verified, 0.91); pagination always terminates (verified, 0.98); page tokens are not logged (verified, 0.96); the comic PDF download refuses untrusted hops (verified, 0.66, below the 0.8 threshold; confirmed by reading the code and by the redirect tests).
- Codex read-only review (`codex exec -s read-only`, gpt-6.1-sol) of `git diff 3d305dc 1abb925`: no lost fork hardening; comic PDF cookies do not reach untrusted hosts.

## Open from this review (not fixed)
| Severity | Location | Issue | Suggested fix |
|---|---|---|---|
| Medium | `core/download.py` (`download_comic`) | Without `artifact_id`, an old failed comic is reported as a terminal failure while a newer one is still generating. Confirmed by reading the code | Check for a pending comic first and raise `ArtifactNotReadyError` |
| Low | `scripts/smoke_conversation_turns.py:137` | `--profile` is not passed to the CLI export calls | Pass it to both `run_cli()` calls |

Upstream notes that the pagination token slot (#434) still needs a live capture to confirm.

## Open from earlier reviews
Carried over from the [2026-12-01 report](security-scan-report-2026-12-01.md): 1 High, 13 Medium, 4 Low. They were **not re-checked** against 0.17.0.
