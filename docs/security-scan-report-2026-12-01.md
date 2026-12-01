# Security Scan Report — 2026-12-01

**Target:** notebooklm-mcp-cli (post-merge origin/main, v0.16.10 re-release)  **Git HEAD:** ea7e453 (merge of origin/main 8f33b8e)
**Standard:** OWASP APTS-aligned
**Scope:** repository working tree. Bandit on `src`, `scripts`, `tests`, `desktop-extension`; Semgrep on git-tracked files not excluded by `.semgrepignore`; global `~/.claude` rows from config-audit are listed but out of scope.

## Result
The code, dependency and secret scanners (Bandit, Semgrep, Trivy, OSV-Scanner, Gitleaks, TruffleHog) reported nothing at Medium or above. The heuristic skill and MCP scanners reported no new match on the merged code. The separate Codex review found 4 Medium and 3 Low correctness issues in the merged and adjacent upstream code. No code or dependency was changed; those findings and the ones from earlier reviews are open (see below).

## Coverage
| Tool | Ran? | Version | Result / skip reason |
|---|---|---|---|
| Gitleaks | OK | 8.30.1 | 1003 commits, no leaks |
| Bandit | OK | 1.9.4 | 0 High, 0 Medium, 4995 Low; 189 potential issues skipped by `# nosec` |
| Semgrep | OK | pipx | owasp-top-ten (141 files), python (141), secrets (266): 0 findings. One file over 300 KB and `.semgrepignore` entries skipped |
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
| Low / Info | Bandit 4995; TruffleHog 8 unverified | mcps-audit 2; skillspector 1 |

- **Bandit Low (left by design):** `src` total 45, unchanged (B101 3, B105 2, B106 1, B110 16, B112 1, B404 4, B603 14, B607 4). The +43 since 11-29 are 2 in the new `scripts/smoke_data_table.py` (B404, B603: it runs the local CLI with an argument list, no shell) and 41 in tests.
- **TruffleHog:** all 8 are URI-detector hits in older `docs/security-scan-report-*.md` files (a placeholder example URL). Not a credential.
- **Baseline comparison:** mcps-audit, skillspector and skill-audit were run on both `f332220` (before the merge) and `ea7e453`. mcps-audit matched lines are identical (only line numbers moved), skillspector results are identical, and the skill-audit output differs only in its report path. These were triaged as false positive or by design in the [2026-11-27 report](security-scan-report-2026-11-27.md); rows were not re-reviewed one by one.
- **config-audit:** 16 Critical, 10 High, 67 Medium, 18 Low. Of these, 10 Medium rows are repo documentation wording (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, none changed by this merge); the rest are user-global `~/.claude` and out of scope. The repo row count is unchanged since 11-29, so the increase in totals is in user-global rows.

## Merge
Clean, no conflicts. Upstream set the version back from 0.16.11 to 0.16.10 and folded the `[0.16.11]` changelog entry into `[0.16.10] - 2026-11-30`; tag `v0.16.10` now points at `8f33b8e`, which contains the `v0.16.11` commit. All 5 version files read 0.16.10. The fork's `# nosec` notes in `services/studio.py` are intact.

## Verification
- `uv run pytest -q`: 2823 passed, 0 failed, 40 skipped.
- `ruff check`: passed. `ruff format --check`: one file, `mcp/tools/auth.py`, already differed from upstream and was left as is.
- `uv lock --check`: passed.
- Jev: the chat fallback runs only on INVALID_ARGUMENT without a detail type (verified, 0.83); it returns only a `data_table_xlsx` artifact matching the generated filename (verified, 0.77, below the 0.8 threshold; confirmed by reading the code); scalar `children`/`nodes` notes are no longer treated as mind maps (verified, 1.0); the fork's `studio.py` differences are annotations only (verified, 0.96).
- Codex read-only review (`codex exec -s read-only`) of `git diff f332220 ea7e453`: no confirmed Critical or High; 4 Medium and 3 Low, listed below. It reproduced several with in-memory mocks and did not run the pytest suite.

## Codex review findings (not fixed)
These are in upstream code. Phase 3c of this run fixes scanner findings only, so all 7 stay open. #1 and #4 were also confirmed by reading the code in this run.

| # | Severity | Location | Issue | Suggested fix |
|---|---|---|---|---|
| 1 | Medium | `core/conversation.py:577-592`, reached from `services/studio.py:674` | Existing bug: `move_to_end` runs even when the key is absent. A new conversation whose response carries a different server conversation ID raises `KeyError` before polling, possibly after the workbook was created. Not introduced by this merge; the new chat fallback now reaches it | Check the key before `move_to_end`; add a regression test |
| 2 | Medium | `services/studio.py:670` | `studio_create` can run for the 300 s chat timeout plus polling with no operation handle; an MCP client with a shorter deadline gives up while the server keeps working | Start/status flow, or an overall deadline with an opt-in wait |
| 3 | Medium | `services/studio.py:679`, `:692` | A query timeout or one failed poll reports failure while the outcome is unknown; retrying makes a new filename and can create a duplicate workbook and chat turn | Retry transient polls within a budget; return the filename and an unknown-outcome state |
| 4 | Medium | `services/studio.py:696` | A matched artifact with status `failed` is returned with the "Data table created" message and reported as success | Raise `ServiceError` with the artifact ID on terminal failure |
| 5 | Low | `services/studio.py:677` | Chat quota and auth rejections (`QueryRejectedError`, codes 8 and 16) fall into the generic handler and show the wrong advice | Map by provider code as `services/chat.py` does |
| 6 | Low | `services/studio.py:718` to `cli/commands/studio.py:140` | The chat answer excerpt is printed as Rich markup; text such as `[/red]` raises `MarkupError` and hides the hint | Escape dynamic text at the CLI boundary |
| 7 | Low | `scripts/smoke_data_table.py:22` | The 150 s subprocess timeout is shorter than the 300 s service budget | Per-command timeout covering the creation budget |

Codex also checked the fork hardening (protected storage, redirect guards, Secure cookies, dependency pins) and found none lost.

## Open from earlier reviews (not fixed)
This merge does not change the affected files.
- 5 Medium from the [2026-11-28 report](security-scan-report-2026-11-28.md): viewer sign-in detection (2) and test coverage (1) in download code, unvalidated upload URL (`core/sources.py`), unchecked auth and RotateCookies redirects (`core/base.py`, `core/cookie_rotation.py`).
- 6 from the [2026-11-27 report](security-scan-report-2026-11-27.md) (1 High, 4 Medium, 1 Low) in `services/research.py`, `services/_research_import_guard.py` and `services/downloads.py`.

## Audit log
`/tmp/css-scan-20261201T034907Z.jsonl`, 19 tool runs recorded (includes 3 Semgrep attempts that failed with exit 127 from a shell quoting error and were re-run).
