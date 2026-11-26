# Operator decisions — v108: the host gate lock stays, the longest module goes first, flaky reds go to tests-review

**Generated:** 2026-11-26 20:47:50
**Source:** Mateusz's answers in this session's chat on 2026-11-26 to a /guide-me walkthrough of `docs/audits/pragmatic-review-report-v108.md`, quoted verbatim per row
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `27b2d3cffb1a857b7ebcf505d879ad52624ad05a`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-309 | Lift the one-full-gate-per-host lock? A pair of full gates saves 4.8–8.1% throughput and runs each 1.8–1.9x slower | "D1-A": keep one slot by default; `PLUMBRULE_HOST_GATE_LOCK` pointed at a private file is the override when a gate must not wait (as for the 16.12.28 release gate, "nie czekamy na lock gatu") | the lock's default; no code change | Mateusz | approved |
| G-310 | Submit the longest recorded module first (`docs/audits/pragmatic-review-report-v108.md#CR-01`), reversing IMPL-5 rule 5 of `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md` for submission order only? | "D2-A": yes, through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`) | the commit below and its `landed` row | Mateusz | approved |
| G-311 | Who owns the fixture-Git flake in `tests.test_round_close_2`, the nested-gate stall and the CPU-burn false red? | "D3-A": one scoped `/tests-review` now, its fixes into the next release | that review | Mateusz | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v108.md#CR-01` | landed | Mateusz (G-310, "D2-A") | landed (G-310): `run_gate` orders submission by the recorded duration, longest first, and keeps discovery order without a log | a full gate again waits on a long module submitted late | `27b2d3cffb1a857b7ebcf505d879ad52624ad05a` | From the repository root run `python3 -c "import sys,json,tempfile,pathlib,argparse;sys.path.insert(0,'.');import tools.concurrent_test_run as r;d=pathlib.Path(tempfile.mkdtemp());log=d/'t.jsonl';log.write_text(''.join(json.dumps(dict(module=m,seconds=s))+chr(10) for m,s in (('tests.a',1),('tests.b',9))));seen=[];r.run_modules=lambda root,mods,**k:seen.extend(mods) or [];r.write_timing_log=lambda *a,**k:None;r.repository_commit=lambda root:'x';r.missing_shards=lambda *a:[];r.run_coverage=lambda *a:0;r.clear_shards=lambda *a:None;r.report=lambda *a:None;r.run_gate(d,['tests.a','tests.b'],argparse.Namespace(timing_log=str(log),jobs=1,timeout=1.0,depth='full'));print(seen)"` — an exact structural reading of the submitted order | At `27b2d3cffb1a857b7ebcf505d879ad52624ad05a^`: `['tests.a', 'tests.b']`. At `27b2d3cffb1a857b7ebcf505d879ad52624ad05a`: `['tests.b', 'tests.a']` (the commit's targeted gate, `Ran 1304 tests in 182.4s across 24 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v108.md`
- Scope: `docs/audits/pragmatic-review-report-v108.md#CR-01`
- State: `reviewed`
- Evidence: `27b2d3cffb1a857b7ebcf505d879ad52624ad05a`
- Next: `none`
