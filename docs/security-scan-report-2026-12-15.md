# Security Scan Report — 2026-12-15 (v0.19.5 merge)

Target: repository root. HEAD 818ee08 (merge of origin/main v0.19.5). Clean merge, no conflicts.

## Tools

| Tool | Version | Result |
|---|---|---|
| Gitleaks | 8.30.1 | No leaks (1036 commits) |
| Bandit (src) | 1.9.4 | 0 High, 0 Medium, 45 Low |
| Semgrep (owasp-top-ten, python, secrets) | 1.187.0 | 0 findings (204 files skipped by .semgrepignore in the secrets run) |
| Trivy | 0.76.2 | 0 vulnerabilities (uv.lock, and the copy in .claude/worktrees/) |
| OSV-Scanner | 2.7.1 | 0 issues, 99 packages |
| TruffleHog | 3.100.1 | 0 verified, 8 unverified |
| mcps-audit | 1.0.0 | Whole tree: 15 Critical, 220 High, 643 Medium, 3 Low. Merged files: see triage |
| config-audit | bundled | 30 Critical, 12 High, 78 Medium, 23 Low; in this repo: 10 Medium, nothing higher |
| skill-audit | bundled | data/SKILL.md 75/100; notebooklm-cli.skill approve |
| mcp-exfil-scan | bundled | 0/100, clean |
| skillspector (--no-llm) | 2.13.7 | 100/100: 13 High, 10 Medium, 1 Low |

Not run: CodeQL (runs on GitHub), mcp-scan and Jev triage (network opt-in).

## Triage

No scanner finding needed a code or dependency fix. One fix came from the Codex review below.

- Bandit Low: B110 x16, B603 x14, B607 x4, B404 x4, B101 x3, B105 x2, B106 x1, B112 x1.
- TruffleHog: all 8 are a dummy URL quoted by earlier scan reports under docs/.
- mcps-audit: conversation.py and base.py before and after the merge give the same counts per rule
  (8 High, 9 Medium). The merge adds none. The whole-tree totals include .claude/worktrees/ and were not read one by one.
- config-audit, in repo: CLAUDE.md (listed twice as claude.md), AGENTS.md and GEMINI.md mention credentials and
  cookies because they document authentication; "DO NOT claim ... without verifying" is read as an instruction
  to skip verification. False positives.
- config-audit, outside the repo (~/.claude plugins and skills): out of scope for this repo. The Critical hits are in
  security tools' pattern files, installers and benchmarks; only titles and paths were read.
- skill-audit and skillspector: documentation of the bundled skill, judged false positive on 2026-12-14; the merge
  changes only the version line of those files.

## Codex review of the merge (read-only CLI) — 1 fixed, 1 open

| # | Codex | This run | Location | Finding |
|---|---|---|---|---|
| 1 | High | Medium | core/conversation.py, `_recover_interrupted_query` | Recovery cannot tie a history turn to the POST that failed. If POST A drops before it is saved and B asks the same question in the same conversation, A can receive B's answer and citations (possibly from other source_ids). |
| 2 | Medium | Low | same, history RPC timeout | The HTTPX timeout is per read, so a trickling response can run past the deadline. |

- 1: **fixed in the fork.** Recovery now declines an answer citing a source outside the requested source_ids, and the
  caller gets the original disconnect error (one test added). The request carries no client ID that history returns,
  so a rest case stays (Low): the same question in the same conversation, answered from the same or a narrower
  source set, or without citations. It needs the same account, the same conversation and identical text inside the recovery window; no other
  account's data is reachable (Jev check: verified, confidence 0.58, flagged for review).
- 2: late results are discarded, so the cost is a late error. Other RPC calls in the client use the same timeouts.

Open findings from earlier Codex reviews (1 High, 18 Medium, 6 Low) were not re-checked.

## Tests on the merged tree

pytest: 3103 passed, 40 skipped. ruff check and format: clean. wizard_e2e not run (setup code unchanged).
