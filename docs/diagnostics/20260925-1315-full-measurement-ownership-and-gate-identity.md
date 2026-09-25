# Toolkit repair: one owner per full measurement, and a recorded full-gate identity

2026-09-25. Toolkit baseline `e1e829abacd8edc664112a42900e2ec584a5ee1c` (15.2.0) on
`codex/round12-toolkit-repairs`; repaired on branch `fix/sweep-ownership-gate-reuse-evidence` in the
isolated worktree `claude-skills-worktrees/sweep-ownership-gate-reuse`. The active checkout and the
installed skills used by the running Asystent and DIX sessions were not touched. This is an ordinary
repair record, not a lifecycle closure. No version bump, tag, push or deploy: those remain operator
acts.

Evidence was read only. Asystent at `bc4171c` and DIX at `2034b20`, together with their native
session logs, were read and never edited or run. No Asystent or DIX test, probe or model ran.

## What was still open at `e1e829a`

| Finding | Reading at `e1e829a` |
|---|---|
| Duplicated acceptance sweep | No text named an owner for a target's whole-set acceptance sweep. Asystent round 18 ran its 78 probes at implementation (2,032 s) and again in the verifier (2,014 s); `3301bea..3bb228a` changed only the report. Every card's DoD said `python3 acceptance/run.py --strict` "stays 78 of 78". |
| Gate reuse had a consumer and no producer | `impl-verify` asked for the command, runtime, tool versions and environment of the reused run. The implementation report recorded only `Final tests: {count}, measured at {commit}`, so a verifier always reran the gate (`docs/diagnostics/20260925-0122-…` Limits). |
| Round bound wording | `review-cycle` still said the bound is "immutable for that run" and "frozen in the plan", although `e1e829a` admits an operator budget amendment. |
| Launch selectors | DIX launched its verifier as Workflow `agent(prompt, { label: 'verify:v6-2330', phase: 'Verify2330' })`, with no model or effort, although the API accepts both. Admission refused `accepted_model`, correctly. No orchestrator-facing text said a protected launch must pass both, and the preflight's CLI and inventory were undocumented. |

## What changed

**A — one owner per expensive measurement.** `references/full-measurements.md` (new, on demand, off
every mandatory path) owns the rule. By default the verifier runs the whole-set sweep once per round,
at the verified commit. The implementer runs targeted reproductions, the tests its change reaches, and
the `Final tests:` run and quality gates once at final integration. A DoD bullet naming the whole
sweep is recorded as verifier-owned: `DoD k/M`, plus the existing `no probe owed` line when the bullet
names a probe. A project requirement moves the sweep, but only when it is the guide's row, the target's
own gate, or a DoD bullet that explicitly requires the run before the report; a "stays N of N" total
does not count. It moves to the orchestrator's single run at the result commit and never adds a run by
itself: the verifier reuses that record only when `gate-reuse` admits it and no probe is live, time-
or load-sensitive, and otherwise its own run is the measurement. The verifier's readings, negative
controls, falsifiability samples, audit and verdicts never move.
- New guides record `**Acceptance sweep:**` (impl-guide Step 6, carried on re-plans), and a card DoD
  may not pin the sweep's total.
- Existing guides are never edited: the implementation report states the resolution once in
  `## Full-gate runs`.
- Pointers: `start-impl` Final check, worker protocol item 8, `impl-verify` 2b and 3b,
  `review-cycle` gate reuse, and `protected-delivery-evidence` `## Full-gate evidence`.

**B — producer to consumer.**
- `tools/round_evidence.py gate-run` runs a whole-tree gate on a clean checkout and prints one
  `full-gate-run-v1` record. The record holds the argv, the measured commit, the exit status and a log
  digest. It also holds the resolved executables (repository-relative inside the repository) and the
  declared or argv[0] Python interpreters with a digest of their installed distributions. Fifteen fixed
  environment selectors (`PATH` included) plus declared non-secret extras are stored as SHA-256 digests.
- The start-impl template gains `## Full-gate runs`.
- `gate-reuse --implementation-report --gate --command` (`full-gate-reuse-v3`) keeps the tree half
  byte-identical and adds four checks: exactly one exit-0 record at `<R>`, the same argv, a re-probe of
  the recorded identity, and no execution of a recorded argv. A recorded interpreter named like
  `python*` is started only with the toolkit's snippet, through its own path, from an empty directory.
- Draft preflight applies the same comparison to every Global checks `reused from` claim through the
  Verification moment's `Implementation report`.
- Committed history is unchanged: resume passes no root. Reports without the section stay valid, and
  missing data only blocks reuse.
- The committed boundary contract is unchanged. It is never a blanket `docs/` exemption, and this
  toolkit commits none.

**C — instructions.**
- `review-cycle`, `goal-loop` and `package-intake` state the bound's amendment route:
  - only the operator's explicit amendment of the Goal's and parent plan's `**Round bound:**` changes
    it;
  - the package identity, spent rounds and decisions are kept;
  - nothing raises it automatically.
- The phase contract's BOUND `next_action` names that route.
- `review-cycle`, `goal-loop` and `runtime-execution` say that a protected launch passes explicit
  model and effort even where the call makes them optional. The Workflow `agent()` inherits the session
  otherwise.
- The launch runs after `protected_runtime_record.py --preflight` reads `ready`. The inventory example
  is documented, and a test proves it is `ready`, and `blocked` on `accepted_model` without its
  parameters.
- A protected verdict owner inherits neither coordinate. Admission is unchanged.

## Independent review

Four read-only lenses (code safety, contract consistency, test adequacy, operator walkthrough)
reported 37 findings: 6 major, 25 minor, 6 nits. Thirty-five were fixed or resolved in the text,
among them:
- the identity probe imported repository modules from its cwd (a planted `json.py` ran);
- a venv interpreter as argv[0] was covered only by its base binary's hash;
- a recorded name could start any program, a relative PATH entry was resolved against the wrong cwd,
  and the parser read fences a CommonMark reader does not see;
- a truncated last line failed the producer's own validator;
- the preflight inventory was undocumented;
- the "never duplicates" and sweep-reuse wording contradicted the owner contract;
- the property-(4) detector depended on one sentence's wording.

Each code fix has a regression test, and five fix-reverting mutations each turned one red; the three
mutations the review used to show the property-(4) detector vacuous now turn it red. Two resolutions
keep fail-closed behaviour and now state and test it: `PATH` stays a strict selector, so a verifier
with another `PATH` reruns, and an interpreter is probed in the caller's environment even when the
gate unsets `PYTHONPATH`.

Two were left, by decision:
- the record's authenticity: the consumer re-checks tree and identity, not the log. This is stated as
  a limit.
- the dropped "obtain a positive bound before authoring": `review-cycle` has 14 B of payload room, and
  `package-intake` states it.

## Budget

On the operator's consent in this session ("W razie czego zgoda na podniesienie budżetów"), the
delivery ceiling was re-floored by `headroom_rule` derivation (a), 255,000 → 257,000 B:
- start-impl's mandatory path grows 231,765 → 233,193 B;
- 233,193 × 1.10 = 256,512.3 B, rounded up;
- components: `start-impl/SKILL.md` +402 B, `references/runtime-execution.md` +901 B,
  `references/worker-execution-protocol.md` +125 B.

`impl-verify` stays 31 B under `start-impl`. `review` grows 189,029 → 189,930 B under its unchanged
214,000 B ceiling. Every `SKILL.md` stays under the 48,000 B target; `review-cycle` is at 47,986 B and
`impl-guide` at 47,984 B.

## Gates

Focused runs before integration, all green:
- `tests.test_round_evidence` 133 tests, `tests.test_verification_checks` 28, `tests.test_full_measurements_contract` 15;
- the pinned-prose modules `test_goal_loop_contract`, `test_runtime_execution_contract`, `test_lightweight_contract`, `test_falsifiable_card_contract`, `test_continuous_mode_contract`, `test_round_close`, `test_review_cycle_phase_contract`, `test_report_content_contract`, `test_report_preflight`, `test_protected_runtime_record`, `test_skill_payload_budget` and `test_version_consistency`;
- `test_skill_behaviour` apart from the nine `ContextCostTests` the re-record resolves.

The branch's last commit is made by `tools/lifecycle_gate_dispatch.py --execute --then-commit`, which
commits only after the whole published block passes on the final tree.

## Follow-up: a block that runs the sweep

Found after `3474581`. `references/full-measurements.md` let a sweep contained in a larger block be
recorded under the block's gate names only, then asked the verifier for
`gate-reuse --gate "acceptance sweep"`. The consumer looks the label up in the record's `gates`, so a
correct run was reused for the gates and refused for the sweep, and the verifier reran the sweep.
Reproduced with a real `gate-run` of a small block on a scratch repository with a committed boundary:
`full regression` true, `quality gates` true, `acceptance sweep` false (the report "records no
acceptance sweep run"), and the block ran once.

The record format already carries the case, because `gates` is a list and `gate-run` takes a repeated
`--gate`, so only the instruction and the tests change. The block's one record names
`--gate "acceptance sweep"` beside its own gate names. Every reuse of any of them passes the block's
own command as `--command`, compared byte for byte with the recorded argv. The verifier takes that
command from the guide or the target's gate as documented, never from the record and never from the
guide's `**Acceptance sweep:**` row, which runs the sweep alone. A sweep-only command is
refused for every label. A record without the sweep label is still refused for the sweep: the label is
never inferred. The reference now shows one matching `gate-run` and `gate-reuse` pair.
`FullGateBlockSweepTests` runs the block in one process and commits its report. It proves that all
three labels reuse through the function and the public CLI, that draft preflight admits both Global
checks rows, and that the block counter stays at 1. It also proves the missing-label and sweep-only
refusals, with the sweep-only script never run.
`test_a_block_that_runs_the_sweep_is_recorded_and_reused_as_one_command` binds the reference's
example to `FULL_GATE_NAMES` and to its own argv. Code, record schema, independent verification rules
and the live, time- and load-sensitive limits are unchanged. This commit, too, is made by
`lifecycle_gate_dispatch.py --execute --then-commit`.

## Asystent handover

- **Phase ownership.** From the first round started after this fix is integrated, `acceptance/run.py
  --strict` is verifier-owned. The implementer runs the attempted cards' `--op` probes and
  `env -u PYTHONPATH ./check.sh` once, through `gate-run --python .venv/bin/python`. It records the
  existing guide's sweep bullets as verifier-owned, with no guide edit. New guides write
  `**Acceptance sweep:** env -u PYTHONPATH python3 acceptance/run.py --strict — owner verifier`, and
  cards stop repeating "78 of 78".
- **Boundary.** Reuse of the ten-minute `check.sh` needs a committed
  `.plumbrule/full-gate-boundary.json`, because every report commit is otherwise a changed gate input.
  Declare `unread` only after checking what `check.sh` and its tests actually read. At `bc4171c`,
  `tools/check.py` reads `docs/release/dependencies.md` and `docs/reference/…`, so `docs/` as a whole is
  never exempt.
- **OP-01/OP-02 overlap.** One sweep runs `check.sh` four times: OP-01 clean, control and seeded
  (`op_01_quality_command.py` about lines 179, 214 and 218) plus OP-02's coverage run. Review that
  separately. OP-02 could read the clean run OP-01 already made at the same tree, while the unseeded
  control and the seeded negative keep their own runs in the copy, because they are what shows the
  gate catches a defect. The `acceptance/run.py:79` comment says OP-01 runs the command twice; it runs
  three times.
- **A block that runs the sweep.** At `bc4171c`, `check.sh` does not run `acceptance/run.py`, so this
  does not apply today. If a gate block ever runs the sweep, record its one run with
  `--gate "full regression" --gate "quality gates" --gate "acceptance sweep"` and reuse each label
  with that block's own `--command`, never a command that runs the sweep alone.
- **Not a fix by itself.** `--reuse` alone does not remove the cost: `--no-cache` writes no cache, and
  `--reuse --sample 6` over 78 cached readings always re-measures OP-01 (sorted index 0) with its three
  `check.sh` runs. That is the runner's own cache policy, separate from toolkit gate reuse.

## Integration

After the running Asystent verification and the DIX review finish, in the main checkout with a
clean tree: `git merge --ff-only fix/sweep-ownership-gate-reuse-evidence`. The installed skills are
symlinks to that checkout, so new sessions pick the fix up. The skill set is unchanged, so
`./install.sh` is not needed. A session already running keeps the text it loaded but would call the
new tools mid-round, which is why integration waits for the round boundary. Then remove the worktree
with `git worktree remove`.

## Limits

- Reuse of an implementer-owned sweep is recorded under `### Regressions`, where draft preflight does
  not check it; that claim is the verifier's attested reading.
- Reuse needs the verifier on a checkout of the same commit with the producer's exported selectors.
  A runtime that prepends its own `PATH` entry, such as a Codex process, reruns.
- The secret-name guard is a denylist; only non-secret selectors belong in `--env`.
- Toolkit verification is not product readiness for Asystent or DIX.
