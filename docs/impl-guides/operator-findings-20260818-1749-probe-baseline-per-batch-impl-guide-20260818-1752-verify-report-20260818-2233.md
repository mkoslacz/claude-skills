# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 22:33:03
- **Branch:** main
- **Commit:** `3cdd818ab72c57f3daac2abe4778a6c3ab14a990` — docs: record the round-2 repairs of both partial cards
- **Impl guide:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2204.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- **Source reports:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** verifier ran at tier `standard` → model **Opus 5** (exact model id
  `claude-opus-5`, read from this session's own runtime statement rather than from a launch
  parameter). The effort half could not be resolved from inside this session — this verifier was
  launched by an orchestration script and no live enumeration was reachable here — so it is recorded
  as **unresolved, not assumed**, and is never folded into the model half to make the row look
  complete (`references/runtime-execution.md`, off-scale/unresolvable branch). The card's final
  implementing rung was tier `standard` → model **Sonnet 5** at effort `xhigh`; on this repository's
  Claude ladder (`CLAUDE.md`, `references/runtime-execution.md`) **Opus 5** is the rung above
  **Sonnet 5** `xhigh`, so the verifier's model half is at least as strong as the implementing rung
  and is never `economy`.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes
  1500000000`, `--min-free-bytes 3000000000`; conservative estimate `allocated_bytes 17424384` /
  `logical_bytes 15162097` by method `git ls-tree blob sizes rounded to filesystem allocation unit
  4096, plus directory/.git overhead; repository line-ending config expands=False; … sparse checkout
  enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes,
  symlink targets, and parent directories rounded to filesystem allocation unit 4096`;
  `neutralized_filters: []`. Observed managed bytes before/after `0` → `17031168` allocated
  (`0` → `15197241` logical); free bytes before/after `14083932160` → `14066728960`. Live owners
  before `[]`, after `["verifier:impl-verify-probe-baseline-r2-20260818-2222"]` (concurrency 1).
  `admitted:true`, `allocation_created:true`, `refusal_reason:null`, `success:true`, `error:null`;
  no refusal was returned on this batch.
- **Managed-probe owner closeout:** owner `verifier:impl-verify-probe-baseline-r2-20260818-2222`;
  `{"clean":true,"lease_absent":true,"path_absent":true,"proof_error":null,"registration_absent":true,
  "path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-a6a7a583f9ec72eb7529010670f611b5"}`.
- **Source-integrity evidence:** measured immediately before and immediately after the probe batch,
  and byte-identical across it — `git show-ref | shasum` `c1d2f80de836f6fb7da98c843ff2e445a2dd0e41`
  → `c1d2f80de836f6fb7da98c843ff2e445a2dd0e41`; `git ls-files -s | shasum`
  `57a917a2e614fe96b37ae611b5c9566379fdb839` → `57a917a2e614fe96b37ae611b5c9566379fdb839`;
  `git config --local --list | shasum` `5e3c09aad0ccb0b678b69e6b36c920100a272f71` → unchanged;
  `git config --global --list | shasum` `d513b63bc509375ccffc2e89b8ea74d2b9ccc526` → unchanged;
  tracked bytes `15158066` → `15158066`; `git worktree list | tail -n +2 | wc -l` `0` → `0`;
  `git tag -l 'impl-save/*' | wc -l` `0` → `0`; `git branch --list 'worktree-wf_*' | wc -l`
  `0` → `0`; non-sample hooks `0` → `0`; `HEAD` `3cdd818…` → `3cdd818…`. The only working-tree
  difference either side of the batch was this verifier's own untracked spec `iv2-probe-spec.json`,
  moved out of the repository once the batch closed. **Concurrency, recorded rather than glossed:**
  a *sibling* session verifying a different guide is live in this same checkout and staged its own
  artifact into the shared index during this verification —
  `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md`,
  status `A `. **It is not this verifier's and was left exactly as found**: not unstaged, not
  modified, not committed. It is clean under both probe-table predicates (`missing_columns: []`,
  `rows_recording_a_count: []`), so it did not redden this round's gate block.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo
  /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` →
  `{"managed_path_count":0,"managed_registered_count":0,"allocated_bytes":0,"logical_bytes":0,
  "rows":[],"violations":[],"private_object_stores":[],"duplicate_owners":[],
  "registry_path_divergence":[]}`, exit `0`, taken after this verifier's owner closed out.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 0 (0%) |
| ⚠️ Partial | 1 (100%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 8 |
| DoD points met | 7 (88%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 1024 Python (`OK`) + 306 of 310 Node (4 skipped, 0 fail) — run by the orchestrator after the verifying agent died mid-gate |
| Branch coverage (changed files) | `tools/*` 87% against a floor of 83% |
| Mutation score (changed files) | N/A — revert probes used instead (`## Probe results`) |
| New findings (holistic audit) | 1 |

## Completion score: 50%

Calculate: (0 * 1.0 + 1 * 0.5) / (1 - 0) * 100 = 50%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | partial | `3a5a9e5`; two of the previous head's three gaps are **closed and independently re-measured outside the tool** — both silent refusals now print baseline provenance, and the missing `baseline-uncollected:` batch test exists and is non-inert (`IV2-PROBE-04`). `restore_verified` stays `False` on both repaired paths and the report's stated reason for that holds, proven by run counts a counter file recorded rather than by the tool's own report. The third gap sits in a committed immutable report and was handled correctly. One DoD criterion still fails, newly measured: this round's own `PROBE-R2a` row is **not executable as written** — its `payload_old` occurs twice in `tools/probe_runner.py` (lines 1135 and 1152) at both `3a5a9e5` and `HEAD`, so the runner refuses it `payload-ambiguous`; and its `Reddened (set difference)` cell names no test where the measurement gives two |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2204.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
- New head: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`
- Attempted set: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- Re-measured set: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` (the guide's only card, and the attempted set)
- Cumulative verified set: `none` — folding this report over the chain head leaves the union empty; `IMPL-01` was `partial` at `…-2028` and is `partial` here, so nothing has ever closed on this guide

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IV2-PROBE-01` | `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | `tools/probe_runner.py` | `                # Same reasoning as \`payload-inert:\` above: the baseline was\n                # already reached, but the write into the target failed\n                # before this probe's own restore could be independently\n                # confirmed, so \`restore_verified\` stays \`False\` and nothing\n                # carries forward.\n                baseline_source=baseline_source,\n                restore_verified=False,\n` → `` (the whole provenance block deleted from the `mutation-failed:` return) | `python3 -m unittest tests.test_probe_runner` | match | `test_a_mutation_failed_refusal_still_shows_which_baseline_it_used`, `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal` |
| `IV2-PROBE-02` | `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | `tools/probe_runner.py` | `                # The baseline above was already reached — measured or\n                # inherited — so it is visible here too, per the invariant on\n                # the field itself: a refusal after the baseline is in hand\n                # still says where the number came from. \`restore_verified\`\n                # stays \`False\` regardless: no mutation was ever attempted, so\n                # there is nothing for an independent read-back to confirm,\n                # and \`_carry_forward\` must not let a successor inherit a\n                # restore this probe never checked.\n                baseline_source=baseline_source,\n                restore_verified=False,\n` → `` (the whole provenance block deleted from the `payload-inert:` return) | `python3 -m unittest tests.test_probe_runner` | match | `test_a_payload_inert_in_the_bytes_on_disk_is_refused_at_measurement` |
| `IV2-PROBE-03` | `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | `tools/probe_runner.py` | the same `mutation-failed:` block as `IV2-PROBE-01`, with its last line `                restore_verified=False,\n` → `                restore_verified=True,\n` (the field flipped to look complete) | `python3 -m unittest tests.test_probe_runner` | match | `test_a_mutation_failed_refusal_still_shows_which_baseline_it_used`, `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal` |
| `IV2-PROBE-04` | `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | `tools/probe_runner.py` | `                        f"baseline-uncollected: {uncollected}, so this command cannot "\n                        "ground a set difference; "\n                        f"{probe.target_path} carries no probe mutation",\n                    ),\n                )\n` → the same block with `                    baseline_source="measured",\n` inserted before its closing `                )` (a provenance value invented on a path that never reached a baseline) | `python3 -m unittest tests.test_probe_runner` | match | `test_both_uncollected_refusals_fire_under_a_carried_baseline` |

One managed batch produced all four rows:

```text
python3 references/scratch_workspace.py run-probes \
  --repo /Users/botmateusz/workspaces/claude/claude-skills \
  --ref 3cdd818ab72c57f3daac2abe4778a6c3ab14a990 \
  --owner verifier:impl-verify-probe-baseline-r2-20260818-2222 \
  --spec iv2-probe-spec.json \
  --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --json
```

Its four child rows, verbatim:

```text
| `IV2-PROBE-01` | match | test_a_mutation_failed_refusal_still_shows_which_baseline_it_used, test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal | ran=83/83; baseline measured |
| `IV2-PROBE-02` | match | test_a_payload_inert_in_the_bytes_on_disk_is_refused_at_measurement | ran=83/83; baseline inherited |
| `IV2-PROBE-03` | match | test_a_mutation_failed_refusal_still_shows_which_baseline_it_used, test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal | ran=83/83; baseline inherited |
| `IV2-PROBE-04` | match | test_both_uncollected_refusals_fire_under_a_carried_baseline | ran=83/83; baseline inherited |
```

The spec was generated rather than typed, so each `payload_old` is byte-exact by construction and
its uniqueness in the target was asserted before the batch ran; the generator preflighted through
`python3 tools/probe_runner.py --spec iv2-probe-spec.json --root . --validate-only`, which returned
`valid` on all four. The spec lived at the repository root for the batch and was moved out
afterwards; `git status --porcelain` carried no trace of it either side.

**What these four prove and what they cannot.** They are the tool measuring itself — the mutation is
applied by `tools/probe_runner.py` to `tools/probe_runner.py`, and the verdict is computed by the
same module — so they prove the six named tests are non-inert and no more. Every behavioural claim
in `## Per-card verification` below is instead driven end-to-end on **disposable roots outside this
repository**, where the number of real command invocations is counted by the probe *command itself*
appending to a file the runner never opens. Those counts hold whether or not the runner reports
truthfully about itself, which is the standard this card demands: the card changes the tool that
measures, so evidence produced by that tool is the weaker kind.

Worth recording as a by-product: this batch of **4** probes sharing one command and one target cost
**5** command runs, not 8 — the card's headline economics, confirmed on the real repository at
`ran=83/83` per run, three rows reading `baseline inherited`.

---

## Per-card verification

### IMPL-01 — Reuse a batch baseline only when it is provably identical, and say when it was ⚠️

**Status:** Both repairable gaps from the previous head are genuinely closed and hold under
independent measurement; the round's own probe row reintroduces the criterion that was already
failing, so the card stays `partial` on one DoD line.

#### The three gaps the previous head recorded

**Gap 1 — no provenance on the `payload-inert:` and `mutation-failed:` returns — CLOSED.**

Driven on two disposable roots outside this repository. The discriminator was designed so the answer
does not depend on the tool describing itself: a third probe sharing the refusing probe's command and
target either re-measures its own baseline or inherits one, and the *command's own counter file*
records which happened.

*`mutation-failed:` (drive A).* P1 measures and verifies its restore; its mutated run puts the
original bytes back itself and then locks the target's directory `0555`, so P1's own restore is a
verified no-op and the next write the runner attempts fails for real. P2 shares P1's command and
target, so it inherits; its `_atomic_write` then fails. P3 shares them too.

```text
| `P1` | match   | test_guard_present | ran=2/2; baseline measured  |
| `P2` | refused | —                  | mutation-failed: src/target.txt could not be rewritten ([Errno 13] Permission denied: …); baseline inherited |
| `P3` | refused | —                  | mutation-failed: src/target.txt could not be rewritten ([Errno 13] Permission denied: …); baseline measured |
real command invocations = 3
```

P2's row now says `baseline inherited` where the previous head measured **no provenance at all**.
P3's says `baseline measured`, so the fix covers the path with a fresh baseline as well as an
inherited one.

*`payload-inert:` (drive B).* A CRLF target reaches `measure()`'s byte-level inert refusal — the
payload matches in the universally decoded text `validate()` reads and matches nothing in the bytes
on disk.

```text
| `P1` | match   | test_guard_present | ran=2/2; baseline measured |
| `P2` | refused | —                  | payload-inert: … byte-identical on disk …; baseline inherited |
| `P3` | match   | test_guard_present | ran=2/2; baseline measured |
real command invocations = 4
```

**`restore_verified` stays `False` on both paths, and the report's stated reason for it holds.**
This was checked as the operator's specific concern — a value flipped to make a field look complete
would be a regression wearing the shape of a fix — and it was checked *from outside the tool*, since
`restore_verified` is not printed. It is observable exactly once, in what the **next** probe has to
do:

| path | successor's obligation if `restore_verified` is `False` | if it had been flipped `True` | measured |
|---|---|---|---|
| `mutation-failed:` (drive A) | P3 re-measures → **3** runs | P3 inherits → 2 runs | **3** |
| `payload-inert:` (drive B) | P3 re-measures → **4** runs | P3 inherits → 3 runs | **4** |

Both landed on the re-measuring number. Reading the code confirms the reason the report gives is the
real one rather than a rationalisation: both returns sit *inside* the `_MutationWindow` and above the
`restored = target.read_bytes()` read-back, so neither path ever independently confirms the restored
bytes, and `_carry_forward` is gated on `restore_verified` alone. Nothing was flipped.

The discrimination is precise rather than blanket, which is what makes it a fix rather than a
blunt `False` everywhere. Drive D drove the contrast: `probed-uncollected:` lands *after* a verified
restore, so it legitimately keeps `restore_verified=True` and does hand its baseline on —

```text
| `P1` | match   | test_guard_present | ran=2/2; baseline measured  |
| `P2` | refused | —                  | probed-uncollected: …; src/target.txt was restored byte-for-byte; baseline inherited |
| `P3` | match   | test_guard_present | ran=2/2; baseline inherited |
real command invocations = 4
```

— P3 inherits from a probe that was itself refused, exactly as `_carry_forward`'s docstring
documents. The two repaired paths and this one differ in the right direction.

**Gap 2 — no `baseline-uncollected` test under a carried baseline — CLOSED.**
`BaselineReuseTests.test_both_uncollected_refusals_fire_under_a_carried_baseline`
(`tests/test_probe_runner.py:1059`) exists, drives `execute()` through a real subprocess, and counts
real `_run` invocations through a wrapped spy. Its behaviour reproduces independently (drive C):

```text
C1 — shared command that never collects
| `P1` | refused | — | baseline-uncollected: the command selected no tests at all … |
| `P2` | refused | — | baseline-uncollected: the command selected no tests at all … |
real command invocations = 2

C2 — a real carried baseline, then an uncollectable different command
| `P1` | match   | test_guard_present | ran=2/2; baseline measured |
| `P2` | refused | —                  | baseline-uncollected: … |
| `P3` | match   | test_guard_present | ran=2/2; baseline measured |
real command invocations = 5   (3 would have meant P3 inherited from a non-measurement)
```

C1 costs exactly 2 runs, never 4 and never a false `probed-uncollected:`; neither row claims an
inherited baseline, because nothing ever verified a restore to inherit. C2 shows the refusal handing
nothing forward even when the batch really does hold a carried baseline. A carried baseline did not
let a non-measurement pass as a measurement in either.

The test is non-inert, and it guards the specific regression this repair was at risk of:
`IV2-PROBE-04` invents `baseline_source="measured"` on the `baseline-uncollected:` return — the
"make the field look complete" move — and reddens exactly that test and nothing else.

**Gap 3 — `PROBE-H1`'s unreproducible reddened set — CORRECTLY HANDLED, not repaired.**
Judged rather than re-measured, as it sits in a committed immutable report. The round's handling is
right on all three counts the toolkit asks for: it did not touch
`…-impl-report-20260818-2001.md` (`git log --oneline 307ac0d..HEAD` shows no commit rewriting it);
it says so explicitly ("That report is committed and immutable, and this repair does not touch it");
and it did not manufacture a `discharged` decision row for a card that can still converge. It states
the earlier row stands as the record of what was claimed and the verification as the record of what
was measured, which is the correct division. No `## Finding decisions` row exists anywhere in this
chain, which is what the immutability boundary requires.

#### DoD checklist

- [x] **A two-probe spec sharing one command and one target performs 3 command runs, not 4, and each
      result records whether its baseline was measured or inherited** — drive E1, disposable root:
      `| P1 | match | … | ran=3/3; baseline measured |`, `| P2 | match | … | ran=3/3; baseline
      inherited |`, counter file **3** lines. Confirmed again at repository scale by this round's own
      4-probe batch costing 5 runs.
- [x] **A two-probe spec with different commands still performs 4 runs, and neither result claims an
      inherited baseline** — drive E2, same root shape with only the command string differing: both
      rows printed `baseline measured` and the counter held **4** lines.
- [x] **A batch whose first probe ends `restore-failed` abandons the remainder as today, and no
      carried baseline survives that path** — drive E3, with a *real* restore failure rather than a
      patched one: the command chmods the target `0444` and its directory `0555` inside the mutation
      window, so both `_atomic_write` and its non-atomic fallback fail. `P1 restore-failed`,
      `P2 abandoned`, `P3 abandoned`; counter **2** lines; no abandoned row carries provenance. In
      `execute()` the `restore-failed` branch `break`s before `_carry_forward` is reached, so the
      carry cannot survive by construction.
- [x] **The `uncollected` refusals still fire on both halves under a carried baseline** — both halves
      driven; see Gap 2 above (C1, C2) and drive D for the probed half.
- [x] **The set-difference semantics are unchanged: reddened tests are still reported against a
      baseline of the same command** — drive E4, against an **already red** baseline. A fixture
      failing `test_known_red` in every run including the baseline: both probes reported exactly
      `test_guard_present` and neither reported `test_known_red`; the inherited baseline carried the
      same failing set and the same count (`ran=3/3` on both rows).
- [x] **`tools/*` coverage floor still passes at `--fail-under=83`** — measured in this round's
      single staged gate run: `python3 -m coverage report --include='tools/*' --fail-under=83` →
      **87%**, rc 0, transcribed below in `### Quality metrics`.
- [ ] **A revert probe is specified with its measured reddened set — and note the recursion
      honestly** — **PARTIALLY MET, and this is the criterion that keeps the card dirty.**
      The recursion half is met and met well: `## Warnings` states plainly that the tool measured
      itself, says what that does and does not prove, and correctly credits the independent
      end-to-end evidence to the verifier rather than claiming it. The *specification* half fails on
      two counts, both measured:
      1. **The probe is not executable as written.** `PROBE-R2a`'s `payload_old` is
         `                baseline_source=baseline_source,\n`. That string occurs **twice** in
         `tools/probe_runner.py` — at line 1135 (the `payload-inert:` return) and line 1152 (the
         `mutation-failed:` return) — at the result commit `3a5a9e5` and still at `HEAD`
         (`git show 3a5a9e5:tools/probe_runner.py | grep -c '^                baseline_source=baseline_source,$'`
         → `2`; the same grep on the working file → `2`). Fed to the runner verbatim it is refused,
         not measured: `payload-ambiguous: payload_old occurs 2 times in tools/probe_runner.py;
         extend it until it names one site`, exit `1`. The parenthetical "(the provenance argument
         removed from the `mutation-failed:` return)" is the disambiguation a third party would have
         to apply by hand — which is the definition of prose in a payload cell.
         `references/review-lifecycle.md:227` requires "a byte-exact payload", and the runner's own
         contract is that a payload naming more than one site is a defect of the spec.
      2. **The `Reddened (set difference)` cell names no test.** It reads "the provenance test for
         the `mutation-failed:` path" — singular, and no member of the set. Re-executed at `HEAD`
         through the managed route, the equivalent mutation (`IV2-PROBE-01`, and `IV2-PROBE-03` for
         the flipped-field variant) reddens **two** tests:
         `test_a_mutation_failed_refusal_still_shows_which_baseline_it_used` and
         `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal`.
         So the row both understates the set and names none of it, and its `match` verdict cannot be
         checked from the row.
      This is the same DoD line the previous head marked partial. The prose-payload half was
      addressed in form; the executability and set-naming halves were not.
- [x] **`python3 -m unittest tests.test_probe_runner` green, and the module's test count does not
      drop** — run at `HEAD`: `Ran 83 tests in 16.366s … OK`. The module loaded **80** cases at the
      previous verification (`307ac0d`) and **83** now, so the count rose by 3 and did not drop.

**Tests:**
- Unit: ✅ **5/5 of the card's named scenarios now have a test.** The four the previous head found
  (same-command 3 runs, different-command 4 runs, the `restore-failed` tail, the *probed* half of the
  `uncollected` pair) plus the half that was missing,
  `test_both_uncollected_refusals_fire_under_a_carried_baseline`. Two further tests pin the
  visibility repair directly:
  `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal` (the exact
  counter-example the previous head measured) and
  `test_a_mutation_failed_refusal_still_shows_which_baseline_it_used`, with the `payload-inert:`
  assertions folded into `test_a_payload_inert_in_the_bytes_on_disk_is_refused_at_measurement`. All
  six are non-inert by `IV2-PROBE-01`/`-02`/`-03`/`-04`.
- Integration: ✅ `python3 -m unittest tests.test_probe_runner` → `Ran 83 tests … OK`; the `tools/*`
  coverage floor is recorded above and in `## Holistic audit`.
- E2E: N/A (not required by the card).

**Edge cases:**
- ✅ **A command that writes to its own target** — still guarded: the window opens before the
  baseline, and drive A relies on precisely that (its command rewrites the target from inside the
  window, and the runner's read-back still verified the restore). Drive E3 drove the same class to
  its failing end and got `restore-failed` rather than a false measurement.
- ✅ **The tool is measured by its own mechanism** — stated by the implementation report, and
  restated here with the independent counter-file drives carrying every behavioural claim.
- ⚠️ **Off-target environment drift** — unchanged from the previous head, and unchanged by this
  repair: what is verified byte-for-byte is the target, not the environment. Recorded as an
  observation inside the source finding's own boundary, not as a finding.

**Architecture:** ✅ `git show --stat 3a5a9e5` lists exactly `tools/probe_runner.py` (+25/−2) and
`tests/test_probe_runner.py` (+135), the card's two declared files and nothing else. The production
change is two keyword arguments on two existing `Result` returns plus a corrected field comment — no
new refusal code, no change to the refusal vocabulary, no change to the restore path, no new
control flow.

**Notes:**
- The corrected `Result.baseline_source` comment is now accurate against the code. It previously
  claimed the field is empty on "a validation or containment refusal"; it now names the two
  post-baseline refusals that carry it and says the field is empty "only when this probe never
  reached a baseline at all". Both halves check out: drives A/B show the two refusals carrying it,
  drive C1 shows `baseline-uncollected:` carrying nothing.
- `restore_verified=False` is written explicitly on both repaired returns even though `False` is the
  dataclass default. That is redundant as code and correct as documentation — it is the field the
  operator's concern is about, and an explicit value with its reason beside it is what makes a later
  flip visible in review. `IV2-PROBE-03` proves the flip is caught by tests as well.

---

## Holistic audit

### Consistency across cards — ✅
One card in this guide. Its declared files were touched by exactly one commit since the previous
chain head (`git log --oneline 307ac0d..HEAD -- tools/probe_runner.py tests/test_probe_runner.py` →
`3a5a9e5` alone). The sibling guide's round-2 repair in the same window landed in
`tests/test_lightweight_contract.py` (`7adbfca`), which this card does not touch and which does not
touch `tools/probe_runner.py`. No overlap, no duplication, no conflicting edit.

### Regressions — ✅

The verifying agent died on an infrastructure error (`API Error: Server error mid-response`) after
writing every judgement above and before transcribing its gate run. **The orchestrator ran both
documented blocks whole** at `66365dc`, with this report `git add`-staged, Node 22 (`v22.22.3`) first
on `PATH`. This is a measurement, not a judgement, and it is recorded as the orchestrator's rather
than the verifier's:

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1024 tests in 712.989s`,
  `OK`. No failures, no errors. `tests.test_probe_runner`'s 83 tests are inside that total.
- `python3 references/finding_guard.py check --root . --base HEAD` → `ok (606 findings, 353 cards,
  171 open); compared 597 of 597 artifacts against the base`, rc 0.
- `python3 tools/skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy`, `shellcheck
  --severity=error` over every tracked `*.sh` → all rc 0.
- From `design-prototype/tools`: `npm ci` rc 0, `timeout 900 npm run test` → `# tests 310 / # pass 306
  / # fail 0 / # skipped 4`, rc 0; `npm run format:check` and `npm run lint` rc 0.

No test count dropped against the previous head's 1024 / 310, and nothing this card changed reddened
a suite outside its own language.

### Missed aspects — ✅
`OP-01` remains the guide's only source finding, and its four asks still map one-to-one onto the
card. Its `## Boundary` forbids weakening restore verification, reusing across different commands or
targets, changing set-difference semantics, or altering the abandonment path — each was re-driven
above (drives A–E) and none moved. This round's change is strictly additive to the reporting surface
and touches no decision the boundary protects; in particular the `restore_verified` gate that the
boundary is really about was *checked* rather than assumed, and holds.

### Implementation cleanliness — ✅
No debug or WIP residue in `3a5a9e5`, no commented-out code, no new `TODO`/`FIXME`/`XXX` in either
changed file. The two production hunks are comment-plus-argument additions with their rationale
stated in place. Documentation was updated where this repository keeps it — the `Result` field
comment, which was the thing that was factually wrong. No migrations are involved.

### Quality metrics — ✅

All four coverage floors pass on the same staged run, measured by the orchestrator for the reason
recorded above: `references/finding_guard.py` 93% (floor 91), `tools/*` 87% (floor 83),
`references/scratch_workspace.py` 84% (floor 83), `references/review-cycle-phase-contract.py` 85%
(floor 85). `tools/*` is the floor this card's file sits in and it holds with 4 points of margin.

### Security & performance of new code — ✅
No new input surface: the change adds two keyword arguments already computed in the same scope to
two existing returns. No new subprocess, file write, path resolution, loop, retry, or accumulation;
containment and the atomic-write path are untouched. The performance characteristic is unchanged
from the previous head and was re-measured: N same-command, same-target probes cost N+1 command runs
(3 for 2, 5 for 4), a mixed batch pays the old cost (4 for 2), and a batch that cannot collect costs
one run per probe and no more.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Guard gap | ⚠️ med. | holistic | `tests/test_runtime_execution_contract.py:889` | `rows_recording_a_count` accepts a `Reddened (set difference)` cell that names **no** member of the set, because `NAMED_MEMBER` is `` `[^`]+` `` — *any* backticked span. This round's own `PROBE-R2a` cell, "the provenance test for the `mutation-failed:` path", passes the predicate on a backticked **refusal code**, not a test name; the measured set is two tests and the cell names neither. The docstring says the failure mode it exists to catch is "a cell naming *none* of them", so the predicate is defeated by exactly the shape it was written for, as long as an unrelated backtick is present. Measured: `rows_recording_a_count` returns `[]` for that row, and `test_a_probe_table_written_since_head_carries_the_documented_columns` therefore passed the artifact through the round's staged gate run | Tighten the member test so a cell must name a plausible test identifier rather than any backticked span — e.g. require a backticked token matching the runner's own `method_name` shape (`test_[A-Za-z0-9_]+`, optionally dotted/parenthesised), reusing `tools/probe_runner.py` so the vocabulary cannot drift from what the runner reports. Keep the existing weaker direction for legitimately formatted rows: one named member is still enough. Add the measured cell above as a fixture in both directions, and keep the bare-count control (`14 reddened, 9 predicted` → still flagged) so the repair cannot narrow the rule it is widening |

Only `IV-01` is new lineage. The remaining `PROBE-R2a` defects are a Definition-of-Done gap on a
**live current-guide card**, which this skill's contract routes to selective repair on the same
guide rather than to new finding lineage — "an ordinary dirty card row does not justify an IV". A
repairing agent needs no research it does not already have: re-specify `PROBE-R2a` with a payload
that names one site (extend it with the comment line above it, as `IV2-PROBE-01` does, or with the
distinguishing `# carries forward.` line, which occurs once) and record the reddened set as the test
names the run actually produced.

`IV-01` is separate because it cannot be repaired by re-running `IMPL-01`: the card's declared scope
is `tools/probe_runner.py` and `tests/test_probe_runner.py`, and the defective predicate lives in
`tests/test_runtime_execution_contract.py`.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01` | `rows_recording_a_count`'s verdict on a reddened cell whose only backticked token is a refusal code rather than a test name | From the repository root, run this exact command and read the printed list — a non-empty list means the cell was flagged as naming no member of the set, `[]` means it passed: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import rows_recording_a_count as f;b=chr(96);print(f(['Probe','Reddened (set difference)'],[[b+'P1'+b,'the provenance test for the '+b+'mutation-failed:'+b+' path']]))"` Then run the two controls, which must print `[]` and a non-empty list respectively: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import rows_recording_a_count as f;b=chr(96);print(f(['Probe','Reddened (set difference)'],[[b+'P1'+b,b+'test_a_mutation_failed_refusal_still_shows_which_baseline_it_used'+b]]))"` and `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_runtime_execution_contract import rows_recording_a_count as f;b=chr(96);print(f(['Probe','Reddened (set difference)'],[[b+'P1'+b,'14 reddened, 9 predicted']]))"` (the commands build every backtick with `chr(96)`, so they are copy-pasteable as written) | `[]` — the cell naming no test passes. The two controls read `[]` and `[['P1-in-backticks', '14 reddened, 9 predicted']]` |

## Recommendation

⚠️ **Selective repair required, and new target IV planning required** — both routes are live and
they are disjoint:

1. Exact repair set `{IMPL-01}` remains on
   `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`.
   Run
   `/start-impl docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md IMPL-01 docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`.
2. This report emitted `IV-01`, which is outside that card's scope. In-package, preserving floor and
   profile, run
   `/impl-guide docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md medium --runtime-profile default`.

The card's repair is the shorter path and does not depend on `IV-01`; `IV-01` does not block it.

## Suggested CLAUDE.md Updates

### Known Issues Updates
None. No card closed a Known Issue, and no previously `verified` card was downgraded.

### Pattern Clarifications
- **Gotchas / probe evidence:** the existing gotcha says a probe's *command* must be executable as
  written. This round measured the neighbouring half twice over: the *payload* must be executable as
  written too, and "byte-exact" is not sufficient — a payload that is byte-exact but occurs more than
  once names no site, and the runner refuses it `payload-ambiguous` rather than measuring it. A
  parenthetical in the table saying which site was meant is the disambiguation a third party would
  have to apply by hand, which is prose. Generate a spec and preflight it with
  `--validate-only` before writing the row; that is a two-second check that would have caught this
  round's row and the previous round's alike.

### New Patterns to Document
- **A `Reddened (set difference)` cell names test identifiers, and the guard that reads it must
  require identifiers rather than backticks.** `IV-01` is the measured case: a cell can satisfy the
  contract test while naming a refusal code and no test at all. The general lesson matches the
  existing rule about deriving a guard's subject set — a predicate whose "named member" test is a
  formatting character rather than the vocabulary it means will pass the artifact it was written to
  catch.

## Suggested Memory Updates
None.

## Next step

Two routes, in this order: selective repair of `{IMPL-01}` on the same guide using the `/start-impl`
command under `## Recommendation`, then a fresh independent `/impl-verify` against that newer
implementation report with **this** report as its `Previous verification-chain head`. `IV-01` is
planned separately through `/impl-guide` and does not gate the card's repair.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2204.md`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`, IV-01
- State: `partial`
- Evidence: `3cdd818ab72c57f3daac2abe4778a6c3ab14a990`; `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 3cdd818ab72c57f3daac2abe4778a6c3ab14a990 --owner verifier:impl-verify-probe-baseline-r2-20260818-2222 --spec iv2-probe-spec.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --json` → `match` on all four probes; `python3 -m unittest tests.test_probe_runner` → `Ran 83 tests … OK`; four disposable-root drives outside the repository whose run counts came from the probe command's own counter file
- Next: `/start-impl docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md IMPL-01 docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`, and separately `/impl-guide docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md medium --runtime-profile default`
