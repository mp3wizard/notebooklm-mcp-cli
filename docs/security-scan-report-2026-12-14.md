# Security Scan Report — 2026-12-14 (v0.19.4 merge)

Target: repository root. Base: db0d608 plus the merge of origin/main (v0.19.3 and v0.19.4).

## Tools

| Tool | Version | Result |
|---|---|---|
| Gitleaks | 8.30.1 | No leaks (1031 commits) |
| Bandit | 1.9.4 | 0 High, 0 Medium, 45 Low |
| Semgrep (owasp-top-ten, python, secrets) | 1.187.0 | 0 findings |
| Trivy | 0.76.2 | 0 vulnerabilities in uv.lock |
| OSV-Scanner | 2.7.1 | 0 issues, 99 packages |
| TruffleHog | 3.100.1 | 0 verified, 8 unverified |
| config-audit | bundled | 7 Low (hook configs in installed plugins, outside this repo) |
| mcp-exfil-scan | bundled | 0/100, clean |
| skill-audit | bundled | Only src/notebooklm_tools/data/SKILL.md scored above low: 75/100 |
| skillspector (--no-llm) | 2.13.7 | 100/100: 13 High, 10 Medium, 1 Low; 13 analyzers degraded |

Not run: CodeQL (runs on GitHub), mcps-audit, mcp-scan and Jev triage (network opt-in).

## Triage

No finding needed a code or dependency fix.

- TruffleHog: all 8 are one dummy URL from a test, quoted by earlier scan reports under docs/.
- skill-audit and skillspector: every flagged line was read. All are ordinary documentation of the bundled skill
  (the `update skill` command, the `/clear` chat command, keychain troubleshooting, links to reference files,
  the fast-track "without asking" wording that keeps the confirm gate). None was added by this merge.
  The scanners keep their scores; these are judged false positives, not suppressed.

## Merge notes

- core/download.py: took upstream's version (sibling cancellation, backup and rollback, symlink rejection,
  best-effort cleanup). It covers the fork's earlier cancel fix.
- services/downloads.py: took upstream's limit of 1,000 selected pages and removed the fork's separate
  page-number cap. A huge range is still rejected before expansion.
- uv.lock: kept the fork's newer pins. fastmcp stays on 3.x and mcp on 1.x (pyproject pins fastmcp below 4.0);
  OSV-Scanner and Trivy report nothing for them.

## Not done

No Codex or Jev review of the merge (this scheduled run does not spawn subagents). Open findings from earlier
Codex reviews (1 High, 18 Medium, 5 Low, plus 1 Low on 2026-12-12) were not re-checked.

## Tests on the merged tree

- pytest: 3086 passed, 40 skipped. ruff check and format: clean.
- wizard_e2e: 41 passed on a copy in a path without spaces. In this checkout 20 fail, because the test driver
  writes `#!<python path>` into its fake tool binaries and the path contains spaces (test-only, not from this merge).
