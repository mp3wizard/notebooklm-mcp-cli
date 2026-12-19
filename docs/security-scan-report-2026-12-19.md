# Security Scan Report — 2026-12-19 (v0.20.3 merge)

Target: repository root. Merge of origin/main (v0.20.2 + v0.20.3 + test format fix), clean, no conflicts.
Scheduled run (notebooklm-origin-check); reduced tool set.

## Tools

| Tool | Result |
|---|---|
| Gitleaks | No leaks (1049 commits) |
| Bandit (src) | 0 High, 0 Medium, 45 Low |
| Semgrep (python, secrets) | 0 findings |
| Trivy | 0 vulnerabilities (uv.lock) |
| OSV-Scanner | 0 issues, 99 packages |

Not run this time: TruffleHog, mcps-audit, config-audit, skill-audit, mcp-exfil-scan, skillspector, CodeQL, mcp-scan, Jev.

## Triage

No finding at Medium or above; nothing fixed. Bandit Low (unchanged from 2026-12-15): left by design.
The merge touches setup wizard, skill zip packaging and SKILL.md text only.
