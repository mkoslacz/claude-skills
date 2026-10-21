# Operator decisions — the self-closing cycle's target-IV replan criteria

**Generated:** 2026-10-21 16:00:00
**Source:** standing operator instruction in session, 2026-10-20 (Claude Code session `2a383cbd-3e54-4d39-a855-11768c63f1f9`) — Mateusz wrote "nie pytaj tylko działaj" for this cycle's decisions, and on 2026-10-21 "rob tak aby bylo czysto, szybko, oszczednie i jakosciowo"; the orchestrator takes the planning owner's recommendation and records it here
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f69caa74a927cd9c1b2a30aff406e8e5008c9131`

## Context

Cycle B (`docs/impl-guides/review-cycle-delivery-20261020-1437.md`) admitted the direct target-IV replan `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md` (attempt 3 of 5) for `IV-01` and `IV-02` of its 1454 verification and the carried `IV-03` of its 0254 verification. The planning owner left two points of `IMPL-1` to the operator: whether a committed recovery may stop refusing a changed host rollout, and whether the committed path keeps reading the pinned repair commit from the repair repository.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-28 | Does a committed not-read recovery still refuse when the host's retained rollout or catalogue changed or vanished? | no — a committed recovery validates from repository bytes only | `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md#IMPL-1`: a recovery active at HEAD and unchanged since its first write validates against the digests and captures its committed proof records; an absent or changed host file no longer refuses it. An unpublished draft keeps the live re-read and its refusals. This narrows IMPL-4's edge case "a changed host rollout refuses" to drafts; OP-23 and OP-24 are unchanged. | Mateusz (standing instruction) | approved |
| G-29 | Does the committed path keep reading the pinned repair commit's Git objects from the external repair repository? | yes, unchanged in this round | `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md#IMPL-1` keeps the repair-provenance read that `test_wrong_refs_stale_conformance_and_repair_provenance_refuse` requires; removing it is a separate subject outside this replan. | Mateusz (standing instruction) | approved |

## Handoff
- Source: `standing operator instruction in session, 2026-10-20 and 2026-10-21`
- Scope: none — this register decides no finding; it records two approved criteria of one card
- State: `reviewed`
- Evidence: `f69caa74a927cd9c1b2a30aff406e8e5008c9131`
- Next: `/start-impl docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535.md`
