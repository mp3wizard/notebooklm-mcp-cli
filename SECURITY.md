# Security Policy

## Reporting a vulnerability

Please report security issues privately through GitHub's advisory form:

**https://github.com/jacob-bd/gemini-notebook-mcp-cli/security/advisories/new**

Please do not open a public issue for anything that looks exploitable. If you
are not sure whether something qualifies, report it privately and we will sort
it out together.

Helpful things to include, though none of them are required:

1. The version or commit you reviewed
2. The affected file and line
3. What an attacker gains, stated as narrowly as you can
4. A proof of concept, if you have one
5. A suggested fix, if you have one

## What to expect

| Stage | Target |
|---|---|
| First response | 3 business days |
| Triage and severity decision | 7 business days |
| Fix released for High or Critical | 14 days from triage |
| Fix released for Low or Medium | Next scheduled release |

This is a personal open source project, not a funded product, so these are
targets rather than guarantees. If a report goes quiet, please ping the
advisory thread.

## Supported versions

Only the latest released version gets security fixes. Please upgrade before
reporting an issue against an older release.

| Version | Supported |
|---|---|
| 0.21.x | Yes |
| < 0.21 | No |

## Scope

In scope:

- The `notebooklm-mcp` MCP server and its tools
- The `nlm` CLI
- Credential handling, file reads/writes, path confinement, and the authentication flows
- Setup instructions in `docs/` that create a security boundary

Note on MCP `confirm=True` gates:

- Confirmation parameters (`confirm=True`) on destructive, sharing, Studio generation, and local file-upload MCP tools are human-in-the-loop safeguards designed to prevent accidental or prompt-injected tool calls. They are not a cryptographic authentication boundary against a compromised MCP client that already controls the tool parameters.
- For stricter filesystem isolation in automated or HTTP/SSE deployments, set `NOTEBOOKLM_ALLOWED_FILE_DIRS` (for uploads) and `NOTEBOOKLM_DOWNLOAD_DIR` (for downloads).

Out of scope:

- Vulnerabilities in Google's services. Please report those to Google.
- Chrome DevTools Protocol having no authentication. That is Chrome's design.
- Anything that requires an attacker to already have your Google session
  cookies.

## Credit

Reporters get credited in `CHANGELOG.md` and in the published advisory unless
they ask not to be. Please say so in the report if you would rather stay
anonymous.

## No bounty

There is no bug bounty program and no payment. Reports are welcome anyway, and
they get taken seriously.

## Fork scan log (mp3wizard fork)

| Date | Version | Tools | Fixes | Report |
|---|---|---|---|---|
| 2026-12-31 | 0.21.5 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit, Codex review | Scanners: no code, dependency or secret finding to fix in the repository. Fixed 1 High from Codex review (a title equal to a notebook ID could redirect batch commands). Open: 1 Medium (`approved_ids` optional in MCP) | [report](docs/security-scan-report-2026-12-31.md) |
| 2026-12-30 | 0.21.5 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit, Codex review | Scanners: no code, dependency or secret finding at Medium or above to fix. Fixed 1 High and 2 Medium from Codex review (alias could redirect an ID, ID matching a title, orphaned alias tags) | [report](docs/security-scan-report-2026-12-30.md) |
| 2026-12-28 | 0.21.4 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit, Codex review | 2 Medium from Codex review fixed (batch delete preview: control characters, stale tag titles). No scanner finding needed a code change. Open from this review: 1 Medium (`approved_ids` optional in MCP), 2 Low | [report](docs/security-scan-report-2026-12-28.md) |
| 2026-12-15 | 0.19.5 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | None needed from the scanners. Codex review of the merge: chat recovery now rejects answers citing unrequested sources (Codex High, rated Medium here; a Low rest case stays). Open: per-read timeout (Codex Medium, rated Low). Earlier open: 1 High, 18 Medium, 6 Low (not re-checked) | [report](docs/security-scan-report-2026-12-15.md) |
| 2026-12-14 | 0.19.4 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector | None needed: no code, dependency or secret finding at Medium or above; AI-skill scanner hits on documentation judged false positive. No Codex review this run. Open from earlier reviews: 1 High, 18 Medium, 6 Low (not re-checked) | [report](docs/security-scan-report-2026-12-14.md) |
| 2026-12-12 | 0.19.2 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | No scanner finding to fix. Codex review of the merge: 5 Medium, all fixed (1 partly: a half-written image folder is still skipped, Low). Open from earlier reviews: 1 High, 18 Medium, 5 Low (not re-checked), plus this Low | [report](docs/security-scan-report-2026-12-12.md) |
| 2026-12-11 | 0.18.2 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | None needed: no code, dependency or secret finding at Medium or above from the scanners. Codex review of the merge: 4 Medium. Open in total: 1 High, 18 Medium, 5 Low (older ones not re-checked) | [report](docs/security-scan-report-2026-12-11.md) |
| 2026-12-09 | 0.17.0 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | filelock 4.2.4 to 4.4.0, Dependabot cooldown, 10 false positives annotated. Codex review of the merge: 1 Medium, 1 Low. Open in total: 1 High, 14 Medium, 5 Low (older ones not re-checked) | [report](docs/security-scan-report-2026-12-09.md) |
| 2026-12-01 | 0.16.10 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | None applied: no code, dependency or secret finding at Medium or above from the scanners. Codex review of the merge: 4 Medium, 3 Low. Open in total: 1 High, 13 Medium, 4 Low | [report](docs/security-scan-report-2026-12-01.md) |
| 2026-11-29 | 0.16.11 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | None needed: no code, dependency or secret finding at Medium or above. Codex review of the merge: no new defect. Open from earlier reviews: 1 High, 9 Medium, 1 Low | [report](docs/security-scan-report-2026-11-29.md) |
| 2026-11-28 | 0.16.10 | Gitleaks, Bandit, Semgrep, Trivy, TruffleHog, OSV-Scanner, config-audit, mcp-exfil-scan, skill-audit, skillspector, mcps-audit | Scanners: no code, dependency or secret finding at Medium or above. Fixed 1 High from Codex review (unchecked download redirects, non-Secure cookies). Open: 5 Medium, plus 6 from 2026-11-27 | [report](docs/security-scan-report-2026-11-28.md) |

## Fork scan log (mp3wizard fork)

- **2026-12-16**, merge of upstream v0.20.1. Tools: gitleaks, bandit, osv-scanner, trivy, trufflehog (verified-only), semgrep (owasp-top-ten, python, secrets). Result: 0 secrets, 0 known-vulnerable dependencies, 0 Medium+ SAST findings. Bandit reports 45 Low items (subprocess usage, already `nosec`-annotated); left unfixed by design.
