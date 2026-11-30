# Operator decisions — G-408 item 1 source defaults (lifecycle path types)

**Generated:** 2026-11-30 23:43:40
**Source:** Mateusz's "D1-B" (G-408) queued this cycle; he is asleep in continuous mode ("pracuj w trybie ciaglym bo ide spac", 2026-11-30). The source author's open questions take its recommended defaults, recorded here for his review.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `46da210586995140f992cc9809eed6054d47f7a9`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-418-Q1 | Which module owns the two types? | a new leaf `tools/lifecycle_paths.py` holding the `finding_guard` loader, because `finding_guard` is loaded as `ModuleType` and its types never reach `tools/` | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q2 | Which conversions exist? | `canonical_ref -> LifecycleRef`, `physical_path -> PhysicalPath`, `committed_physical_path -> PhysicalPath`; `artifact_file`, `_blob_at` and `committed_artifact_path` become thin callers with unchanged signatures | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q3 | Is there an escape hatch? | no: only the owner constructs either type, and Git-printed names pass through the resolver | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q4 | Which sinks, and where is the boundary? | `blob_at`, `history` and `read_artifact` over `tools/*.py`; `references/` and `tests/` stay outside | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q5 | What about a bare `str` compared with a `LifecycleRef`? | a named residual: mypy cannot refuse it because `str` overlaps its subtype; a third type (spec proposal P1) is not promoted | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q6 | How wide is the census? | direct `root / x` reads keyed by `path:function`; an indirect `p = root / x` read is a named residual | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q7 | Where do the tests live? | `tests/test_lifecycle_paths.py` with the mypy misuse test, and `tests/test_lifecycle_path_census.py` | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q8 | Does `CLAUDE.md` change? | yes: its sentence "Alias folding belongs …" is amended in place to name the owner and the census | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q9 | Severity and floor? | all three OPs medium, floor medium | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q10 | Retire the two existing censuses (spec proposal P2)? | no, they stay; P2 is not promoted | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q11 | Fold G-408 item 2 (the layout-differential run) into this cycle? | no; it is its own later cycle | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |
| G-418-Q12 | Round bound for this cycle? | 20, matching the D8-A cycle's operator-amended bound (G-404) and the queued continuous-mode intent to lift round limits (G-405) | the source report `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md` and its cycle | coordinator under continuous mode (Mateusz asleep, "pracuj w trybie ciaglym bo ide spac", 2026-11-30), for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md`
- Scope: none
- State: `reviewed`
- Evidence: `46da210586995140f992cc9809eed6054d47f7a9`
- Next: `none`
