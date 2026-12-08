# Security Risk-Based Blocking Policy

## Objective
Apply risk-based decisions in the Integrated DevSecOps CI/CD pipeline.

## Decision rules

| Tool | Finding | Decision |
|---|---|---|
| Semgrep | Detected finding | Block pipeline |
| Gitleaks | Detected secret | Block pipeline |
| Trivy | HIGH or CRITICAL | Block pipeline |
| Trivy | MEDIUM or LOW | Not included in current blocking threshold |
| OWASP ZAP | FAIL | Block pipeline |
| OWASP ZAP | WARN | Continue pipeline and review report |

## Pipeline behavior

- Critical and high-risk findings must prevent the pipeline from succeeding.
- ZAP warnings are retained for review without automatically blocking the build.
- Security reports must be reviewed and corrective actions documented.
- The policy applies to the authorized Webmail test environment.

## Current limitations

- Trivy currently scans the filesystem, not the built Docker image.
- ZAP baseline scanning does not yet cover authenticated application pages.
- Medium and low Trivy findings are not currently included in the scan output threshold.
