# Security Scan Report — 2026-12-12

**Target:** notebooklm-mcp-cli (post-merge origin/main, v0.19.2)  **Git HEAD at scan:** 87e7e1c (merge of origin/main 5585947)
**Standard:** OWASP APTS-aligned
**Scope:** repository working tree. Bandit on `src`; Semgrep on git-tracked files; global `~/.claude` rows from config-audit are out of scope.

## Result
No code, dependency or secret finding at Medium or above from the dependency, SAST and secret scanners. The Codex review of the merge found 5 Medium in upstream's new image-download code; all 5 are fixed below.

## Coverage
| Tool | Ran? | Version | Result / skip reason |
|---|---|---|---|
| Gitleaks | OK | 8.30.1 | 1021 commits, no leaks |
| Bandit | OK | 1.9.4 | `src`: 0 High, 0 Medium, 45 Low. Whole repo: 4 Medium, all B108 `/tmp` strings in `tests/test_mcp_downloads.py` mocks (false positive) |
| Semgrep | OK | 1.187.0 | owasp-top-ten, python, secrets: 0 |
| Trivy | OK | 0.76.2 | `uv.lock`: 0 |
| OSV-Scanner | OK | 2.7.1 | 98 packages, no issues |
| TruffleHog | OK | 3.100.1 | git history: 0 verified, 8 unverified (placeholder URI in older reports) |
| config-audit | OK | bundled | 26 Critical, 12 High, 75 Medium, 22 Low; from global `~/.claude` and documentation wording |
| mcp-exfil-scan | OK | bundled | 0/100, CLEAN |
| skill-audit | OK | bundled | `data/SKILL.md` 75/100 (same as last scan); `.skill` 0/100 |
| skillspector | OK | 2.13.7 `--no-llm` | `data/`: 23 issues before and after the merge, none new; inspection partial |
| mcps-audit | OK | 1.0.0 | `src`: 3 Critical, 107 High, 349 Medium, 2 Low. The tracked `mcps-audit-report.pdf` it overwrites was restored |
| CodeQL | N/A | - | no CodeQL workflow |
| mcp-scan, skillspector LLM mode, Jev triage of findings | SKIPPED | - | opt-in, no user to consent |

Bundled scanner scripts passed their SHA256 check. The first Semgrep run through the audit wrapper failed (`command not found`, shell quoting) and was rerun directly.

## Fixed (from the Codex review)
| Severity | Location | Issue | Fix |
|---|---|---|---|
| Medium | `services/downloads.py` `download_all` | A symlinked artifact folder could write outside the MCP download root | Pass `enforce_root` to each download |
| Medium | `core/download.py`, `services/downloads.py` | A path or title ending in `.png`/`.jpg` was treated as a file, writing pages beside it | An existing folder stays a folder; bulk folder names drop the dot |
| Medium | `core/download.py` `_download_visual_pages` | A failed page left sibling downloads running past cleanup | Cancel and await them first |
| Medium | `services/downloads.py` `download_all` | An empty leftover folder blocked publication and reported "already downloaded" | Remove it before publishing |
| Medium | `services/downloads.py` `parse_page_selection` | `1-1000000000` was expanded in memory | Reject ranges above 1000 |

## Open
- Low (new): with `skip_existing`, a folder holding only part of the pages (a run without it failed while renaming) is skipped as downloaded.
- mcps-audit, new against the pre-merge tree (460 to 461): 1 High AS-004, the magic-byte read of a downloaded image. False positive.
- Older heuristic hits: see the [2026-11-27 report](security-scan-report-2026-11-27.md), not re-reviewed.
- Earlier Codex findings (1 High, 18 Medium, 5 Low) were **not re-checked**; see the [2026-12-11 report](security-scan-report-2026-12-11.md).

## Merge
No conflicts. All 5 version files read 0.19.2.

## Verification
- `uv run pytest -q`: run after the fixes, all passed (40 skipped). `ruff check`: passed. `uv lock --locked`: passed.
- `wizard_e2e` not run: this merge does not touch setup or skill commands.
- URL guard, tested directly: `http://`, an off-host URL and a look-alike host are refused and leave no file.
- Jev: URL guard claim verified 0.68 (low confidence, confirmed by the direct test); fix claim verified 0.98.
- Codex read-only recheck: all 5 fixed, no new defect.
