# Latest Changes Review — brain-memory contract regression

*claude-skills v5.1.0*

**Scope:** current `brain-memory` files after the lightweight reset at `48cca2d`, checked against
the configured local vault's authoritative `AI/Sessions/__manifest.md`.
**Areas reviewed:** 1 (Quality), 7 (Error Handling), 9 (Maintainability), 15 (Data Integrity), 17
(Quality Feedback Loop), 20 (Routing and Orchestration).

## Findings

| ID | Severity | File:Line | Problem | Fix |
|---|---|---|---|---|
| LCR-01 | ❌ | `brain-memory/SKILL.md:137-139`; `brain-memory/setup/doctor.sh:117-198` | The lightweight reset restored the repository's older `session_contract: 2` writer guidance and validator, while the configured vault's authoritative `AI/Sessions/__manifest.md` declares contract 3 with a 2026-07-24 cutover. A new session note written correctly to v3 is rejected by `doctor.sh --session-quality --since 2026-08-02-2228` with “expected session_contract: 2”. The active brain-memory skill and its own prescribed quality gate therefore disagree with the live data contract and cannot reliably validate current receipts. | Restore contract negotiation from the vault manifest: preserve legacy v2 notes append-only, validate new notes against the declared current contract and cutover, and support the v3 provenance fields plus required Routing table. Add a fixture with a v2 historical note, a v3 post-cutover note, and an invalid post-cutover note; run the doctor against all three. Keep this repair independent of the finding graph. |

## Evidence

- Vault manifest: `session_contract: 3`, cutover `2026-07-24-1720`.
- Repository validator: `is_v2_session`, `validate_v2_session`, and post-`--since` requirement for
  contract 2 only.
- Live command: `brain-memory/setup/doctor.sh --session-quality --since 2026-08-02-2228` rejects
  `AI/Sessions/2026-08-02-2228-codex-lightweight-graph-runtime-review.md` solely because it is v3.

## Summary

The graph reset is still architecturally correct, but the rollback boundary was too broad for
`brain-memory`: it removed the current session-contract support together with unrelated graph
machinery. Fix this before claiming that all installed skills work against their live stores.

❌ **Needs fixes** — one high data-contract regression.

## Handoff
- Source: `operator request`, `docs/audits/latest-changes-review-20260802-2226.md`
- Scope: `LCR-01`
- State: `reviewed`
- Evidence: `doctor --session-quality reproduction against vault contract 3 at 48cca2d`
- Next: `/impl-guide docs/audits/latest-changes-review-20260802-2229.md`
