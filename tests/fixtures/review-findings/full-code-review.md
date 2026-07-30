# Code Review — Full Audit fixture

## Findings (sorted by severity)

| # | Type | Area | Severity | Location | Problem | Recommendation | Match |
|---|------|------|----------|----------|---------|----------------|-------|
| 1 | defect | 21. Output Parsing & Validation | medium | `lineage/ingress.py:ingest_review` | Review ingress must derive its fingerprint from the finalized findings row. | Parse the final table before creating the ingress request. | |
