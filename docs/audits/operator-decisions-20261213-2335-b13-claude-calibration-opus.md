# Operator decisions — Package B-13: Opus 5.5 replaces Fable 5.2 in the Claude advisory calibration

**Generated:** 2026-12-13 23:35:00 CET
**Toolkit version:** 16.12.88
**Source:** Operator message of 2026-12-13, typed in the coordinating Review Cycle session after wave 1 of delivery round 1 stopped on the 5-hour usage limit. Quoted verbatim (Polish): "Zanim ruszy Fala 2 (karta OP-06), zapisz drugą wiążącą decyzję operatora ORCH-02 w docs/audits/operator-decisions-*.md tej rundy i dopisz ją do DoD karty OP-06: w tabeli kalibracji Claude (references/runtime-execution.md, Advisory calibration) przywróć Opus 5.5 zamiast Fable 5.2, bo Fable 5.2 ma 2.5x wyższą stawkę za token i w 200-krokowych pętlach cache_read wyczerpuje limit 5h: high = Opus 5.5 high (claude-opus-5-5, default) -> Opus 5.5 xhigh (promoted i planowanie); standard = Sonnet 5.5 high (claude-sonnet-5-5, default) -> Opus 5.5 high (promoted); economy bez zmian (Haiku 5.5 medium / Sonnet 5.5 low, report drafter medium); domyślny orkiestrator Claude bez zmian = Opus 5.5 high (ORCH-01); Fable 5.2 usunięte z domyślnego i promoted auto-routingu (tylko ewentualny ręczny override operatora). Zaktualizuj odpowiednie testy kontraktowe (np. launch_preconditions/terminal_owner/runtime-execution) i w samej rundzie B-13 od Fali 2 włącznie deleguj już według tej nowej tabeli (Opus 5.5 zamiast Fable 5.2). Kontynuuj autonomicznie."
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-b13`, branch `claude/b13-simplification-unblockers-slots-and-cost-20261213`, head `88e048785d58bdb0a50a332794ec9bd4675c11eb`

## Context

Package B-13 (`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md`, OP-01..OP-07) is planned by `docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`, whose `IMPL-6` plans `OP-06`. The committed guide and the earlier register `docs/audits/operator-decisions-20261213-2226-b13-claude-orchestrator-default.md` stay unchanged. This register adds no finding and decides none. ORCH-02 binds `IMPL-6` and reaches its writer through `wave_driver.py prepare --decisions`. It supersedes only ORCH-01's clause that Fable 5.2 stays the model of `high` and judgment subagents; ORCH-01's Claude orchestrator default (Opus 5.5 at `high`) stands.

## Decision

| Decision | Applies to | Requirement | Operator | Status |
|---|---|---|---|---|
| ORCH-02 | `IMPL-6` of the guide named above, and every Claude delegation of this cycle launched after this register | In `references/runtime-execution.md` `## Advisory calibration`, the Claude column reads: `high` = Opus 5.5 at `high` (`claude-opus-5-5`; `default`) → Opus 5.5 at `xhigh` (`promoted` and planning); `standard` = Sonnet 5.5 at `high` (`claude-sonnet-5-5`; `default`) → Opus 5.5 at `high` (`promoted`); `economy` unchanged (Haiku 5.5 `medium` or Sonnet 5.5 `low`, report drafter `medium`). The Claude default orchestrator stays Opus 5.5 at `high` (ORCH-01). Fable 5.2 leaves default and promoted automatic routing and remains reachable only by an explicit operator override. The ordered retry prose under that table, the resolvers and floors that read it (`tools/launch_preconditions.py`, `tools/terminal_owner.py` and their peers) and the contract tests that pin it (`tests/test_launch_preconditions.py`, `tests/test_terminal_owner.py`, `tests/test_runtime_execution_contract.py` and the fixtures they read) move together, so the toolkit launches the new pairs. Reason: Fable 5.2 costs 2.5x more per token, and in 200-step loops its cache reads exhaust the 5-hour usage limit. From this register on, this cycle delegates Claude work by the new table (Opus 5.5 in place of Fable 5.2) | Mateusz, typed in the coordinating session | approved |

## Handoff
- Source: `operator request` — the 2026-12-13 message quoted above
- Scope: none — this register decides no finding; ORCH-02 binds the one card of the B-13 guide that plans the cost-default finding
- State: `reviewed`
- Evidence: `88e048785d58bdb0a50a332794ec9bd4675c11eb`
- Next: `/start-impl docs/impl-guides/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost-impl-guide-20261213-2230.md`
