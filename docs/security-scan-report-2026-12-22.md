# Security Scan Report — 2026-12-22 (v0.21.2 merge)

Target: repository root. Merge of origin/main (5 commits, v0.21.1 + v0.21.2), one conflict resolved.
Scheduled run (notebooklm-origin-check). Tests after merge and fix: 3274 passed, 40 skipped.

## Merge

- Conflict in `services/sharing.py` (`invite_collaborator`): upstream added `validate_invite_params` + `confirm=True` gate; the fork had the SEC-008 email regex check. Both kept: validate, then regex, then confirm gate.
- Upstream security fixes merged: GHSA-q56g-hvqw-f948 (credential helper isolation, High), GHSA-ffp8-f3rp-pf5j (pipeline delete bypass, Medium), GHSA-8g5h-fm8g-w8jj (share confirm gates, Medium), GHSA-q745-47p7-xv6p (file upload confirm + path denylist, Medium).

## Tools

| Tool | Result |
|---|---|
| Gitleaks | No leaks (1058 commits) |
| Bandit (src) | 0 High, 0 Medium, 45 Low |
| Semgrep (owasp-top-ten, python, secrets; src) | 0 findings |
| Trivy | 0 vulnerabilities (uv.lock) |
| OSV-Scanner | before fix: docutils 0.22.4, GHSA-c3cf-rq9c-2hg9 (CVSS 8.2, High) and GHSA-v94f-35v7-v735 (CVSS 6.1, Medium). After fix: 0 issues, 99 packages |
| TruffleHog (git) | 0 verified, 8 unverified (see triage) |
| mcp-exfil-scan (src) | 0/100, clean |
| skill-audit (data/SKILL.md) | keyword heuristics only (network URLs, file operations, credential-access docs); no change |

Not run: mcps-audit, CodeQL, mcp-scan (opt-in), skillspector, config-audit (machine-wide config outside this repository), Jev triage (opt-in).

## Fixed

- docutils 0.22.4 -> 0.23.2 via `uv lock --upgrade-package docutils` + `uv sync` (clears both OSV findings). Tests pass.

## Triage / left by design

- TruffleHog: all 8 unverified URI hits are the documentation example URL quoted in older scan reports under `docs/`. Not a secret.
- Bandit Low (45): left by design.
