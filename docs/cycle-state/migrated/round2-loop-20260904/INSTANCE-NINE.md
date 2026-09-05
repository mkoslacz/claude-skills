# Instance nine — the class-closure check has the blind spot of the class it closes

Measured 2026-09-04 at `77f634f`, immediately after wave 2 of the gate-reader class fix.

## What wave 2 achieved, measured
`unscoped_gate_readers` **6 → 0**, `tests_they_run_whole` **745 → 0**. Six readers, six agents, six
disjoint files, six clean cherry-picks. The class is closed on the axis it was opened on.

## The ninth instance, found inside the fix

`IMPL-2`'s agent ran mutation **M2**: it moved its module's only per-report defect check from
`corpus-sweep` to `whole-tree`. Result, measured rather than predicted:

> the census and BOTH selection assertions stayed **GREEN**, while the check was silently deleted
> from the staged gate.

So the mechanism `IMPL-1` built verifies **that** every test declares a class. It does not verify
**that the declaration is true**. A per-artifact check mis-declared `whole-tree` leaves the staged
gate with nothing going red — which is the exact failure mode this whole guide exists to end,
reproduced one level up.

That agent closed it **for its own module**, deriving from the module's own AST every test that calls
a live-state helper and refusing any of them declared `whole-tree`, with a non-vacuity floor of 6 so
the derivation cannot silently match nothing.

## Why this is not already handled by IMPL-8

`IMPL-8` is the card that closes the class. Its Definition of Done has **seven** bullets and not one
of them concerns declaration soundness: they check that the derivation names no module, that a
fabricated eighth `markdown-*` gate reddens it, that removing the mechanism from a real reader
reddens it and names that module, that the seventh reader passes unmodified as a negative control,
and that no baseline is widened. Every one is about the **presence** of the mechanism.

Measured: `grep -iE "declar.*correct|mis-declar|wrongly declared|soundness"` over `IMPL-8`'s DoD
returns nothing.

So after `IMPL-8` lands, the state is: seven readers carry the mechanism, one of them
(`tests/test_finding_guard.py`) also carries a soundness check derived from its own AST, and six do
not. **One fixed, six left** — the same shape as the finding that started this, at the next level.

## Why this matters for the systemic question

This is the strongest available evidence for the guards-on-guards analysis: it shows the class does
not terminate by being fixed once. Fixing the instances produced a fix whose own blind spot is a new
instance, and it was caught only because one agent chose a mutation nobody asked it for.

It also shows what a real fix looks like, because one already exists: a check derived from what the
subject **actually does** (the AST of the test, the helpers it calls) rather than from what it
**declares**. Presence-of-declaration is checkable cheaply and is worth little; agreement between
declaration and behaviour is what has teeth.

---

# Instance eleven — the wave relation that was built to catch this has its own scope gap

Measured 2026-09-04 by the IMPL-5 agent of the merged-review-v6 IV guide.

Relation 4 of `impl-guide/SKILL.md` Step 4 — landed yesterday — says a card whose edit moves a value
recorded elsewhere owns that record too, and that the binding is derived by **running the reader that
writes the value**. The v6-IV guide applied it correctly: it ran `invocation_files`, found the two
mandatory-path skill files the card grows, and put `context-budget.json` and `CLAUDE.md` in the
card's declared scope.

It still missed one. `families.delivery.measured_max_bytes` in that fixture is pinned byte-exact to
`FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY["delivery"]["current_measured_max_bytes"]`, a constant
living in `tests/test_skill_behaviour.py` and asserted by
`test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family`. That is a **constant-to-fixture
pin**, not an invocation-path relation, so `invocation_files` cannot see it.

Measured, not predicted: moving only the three figures the card names leaves
`tests.test_skill_behaviour` at `FAILED (failures=7)`, all seven reducing to one root — the live
receipt must equal the live maximum. So the card's own DoD bullet, "`tests.test_skill_behaviour`
exits 0 with `skipped=0`", was **unreachable inside its declared scope**.

The agent widened by exactly one file, followed the repository's own measured precedent (`94442c6`
and `c366717` both carried the live receipt forward in the same commit as the content change),
touched no other family, minted no successor chain, and reported it as a deviation.

## Why this belongs beside instance nine

Instance nine: a class-closure check verifies a declaration is *present*, not that it is *true*.
Instance eleven: a relation derived from one reader (`invocation_files`) is *correct* and *incomplete*
— it reaches invocation-path bindings and not constant-to-fixture pins.

Both are the same shape one level up from the class they belong to: **the mechanism built to catch a
scope failure has a scope of its own, and nothing measures it.** That is the first of the three
classes (`uncovered subject`) applied to the fixes rather than to the code, and it is now measured
twice in one day.

---

## Instance thirteen — 2026-09-04 14:20, a proxy false positive in my own diagnosis

**Class:** a reading invariant under the property it names.

The operator asked why wave-1 agent A ground for 18 minutes and why it had a retry. I grepped its
transcript for API-error markers and reported six occurrences of `529`.

**All six were substrings of UUIDs** — e.g. `2f7072fe-9cc8-4920-8ca9-99e2689529f2`. There was no
HTTP 529, no rate limit, and no API retry. A bare substring search for a three-digit status code
over a file dense with hex identifiers returns hits at a rate that has nothing to do with the
property being asked about.

**What the real cause was**, found by timestamp analysis rather than grep: `[Request interrupted by
user]` at exactly 14:19:31 — the second the operator's mid-turn message arrived. The harness then
respawned the worker twice into the same worktree. The replacement agent independently reported the
same thing in its own deviations: *"THE BASE WORKTREE WAS NOT EMPTY … evidently an interrupted
earlier run of this same worker."*

**Why it matters beyond the slip.** This is the thirteenth instance today and the first one I
produced while *investigating* rather than while building. The negative-control rule exists for
emitted findings; I applied no control to a diagnostic reading, and it was wrong within one minute
of being stated. A diagnosis is read by the operator as a measurement.

**Cost measured, not projected.** Had this reading gone unchecked it would have sent the next round
looking for API instability that does not exist, and the real cause — that a mid-turn message
interrupts a running workflow subagent — would have stayed unknown.

## Where W1A's 18 minutes actually went

| Measure | Value |
|---|---|
| Wall clock, transcript span | 17 min 51 s |
| Bash calls | 68 |
| … of which test runs | **5** |
| … of which reads/searches | 34 |
| Sum of gaps > 30 s | 643 s of 1071 s measured |
| Two largest non-interrupt gaps | 127.5 s and 115.1 s, both `TEXT → Write` |
| Lines produced | **2,152** (996-line tool + 1,051-line test module) |

The cost is **output generation at `xhigh`**, not gate repetition. This is the opposite diagnosis to
`…-1444#OP-01`, where an agent ran the slowest module 24 times to confirm an unchanged verdict —
and it is why a timing register that records only durations, with no indication of what the command
was doing, would have been read wrong here too.

---

## Instance sixteen — 2026-09-04, the orchestrator's own tooling killed the work it was orchestrating

**Class:** not a guard failure — a coordination failure, recorded here because it cost more than any
guard failure this session and because the diagnosis was wrong twice before it was right.

**Signature.** Three implementation agents ended with the literal marker `[Request interrupted by
user]`. Two of them ended in the **same second** (15:53:27), which is what rules out a per-agent
stall and proves an external event.

| death | what arrived in the orchestrator's turn |
|---|---|
| 14:19:31 | the operator's own mid-turn message |
| 15:53:27 (two at once) | the completion notification of a 29-agent analysis workflow the orchestrator had launched |
| 16:08:13 | the operator's answer to an `AskUserQuestion` the orchestrator had asked |

**One mechanism:** any message reaching the orchestrator's turn interrupts its running subagents —
the operator's, another workflow's completion notification, and the answer to the orchestrator's own
question alike. Two of the three were self-inflicted.

**The expensive mistake, named plainly.** A 29-agent analysis (3.66 M subagent tokens, then 2.96 M
more on resume) was launched to decide the value of one integer constant, *while an implementation
wave was running*. Its completion killed the wave. Then asking the operator to choose the constant
killed the wave again.

**What survives a retry and what does not.** Files survive: the worktree persists across attempts,
and after two kills the wave-4 worktree still held all nine of its changed files. Reasoning does
not: the replacement gets a fresh context and the same prompt, so it re-reads the guide, the
repository and its own inherited diff from zero. That is where roughly 600 k tokens per attempt go —
**not repeated work, repeated reading.**

**The one good thing it bought.** Because the dirty-worktree rule makes a replacement *verify*
inherited work rather than trust it, the wave-3 replacement found two real defects in what its
predecessor had left — an unguarded DoD bullet whose mutation reddened nothing, and a mutation test
with no no-op guard. The recovery path is not worthless; it is just priced in full context.

**Standing rule this produces.** While a guide execution wave is running: launch no second workflow,
and ask no question. Both land in the orchestrator's turn, and both kill the wave. Batch analysis
and operator questions into the gaps between waves.

---

## Instance seventeen — a card's own recorded mutation is inert, and reads as a missing guard

**Class:** a reading not invariant under the property it names — this time inside a *card*, and in
the direction that manufactures false work rather than false comfort.

`…-0305-impl-guide-20260904-1204.md#IMPL-3` records this reading, copied from `#IV-04`:

```
python3 -c "...t.replace(chr(39)+'unmeasurable - no per-wave agent card tags'+chr(39), chr(39)+'0 collisions'+chr(39))..."
```

The `chr(39)` wraps the needle in **apostrophes**. Measured in `outcome-review/SKILL.md`:

| pattern | occurrences |
|---|---|
| with the apostrophes the reader adds | **0** |
| the bare string | **2** |

So the replacement changes nothing, the module runs unmodified, and `mutated_exit` is `0` — which
the card's Definition of Done reads as *the guard is absent*. Run without the apostrophes, the same
mutation reddens **four tests by name** (`test_a_tagless_round_is_unmeasurable_and_names_the_absent_tags`,
`test_deleting_the_unmeasurable_branch_reddens_instead_of_reading_zero`,
`test_rewriting_the_shipped_print_to_zero_collisions_is_rejected`,
`test_the_shipped_tagless_branch_prints_the_exact_recorded_literal`) and exits 1. The guard is not
merely present, it is one of the strongest in the corpus.

**Why this one is worth its own entry.** Every prior instance made a *defect* look *fixed*. This one
makes a *fix* look *missing* — and it nearly cost a re-implementation of work that was already done
and well guarded. An orchestrator trusting the card's reader would have "repaired" a healthy guard.

**How it was caught, and the rule that follows.** Two sibling cards of the same guide read the same
way at first — `#IMPL-2`'s reader returns `survives_rename: True` after the fix, because that reader
demonstrates *the original defect* rather than the repaired state. In both cases the answer came
from reading the **Definition of Done and the module**, not the reader's number. **A card's recorded
reading is evidence about the finding, not a status field for the implementation.** Check the tests
before concluding a card is unimplemented.

**Disposition.** `#IMPL-3` is implemented. Its recorded reading is a defect of the card, for
`outcome-review` to record, and nothing in the implementation needs to change.

---

## Instance eighteen — a mutation probe killed by a timeout leaves the target mutated

**Class:** not a guard failure — an operational hazard of the falsifiability method itself, recorded
because it nearly put a mutated `CLAUDE.md` into a commit.

A probe over all 18 test modules that read `CLAUDE.md` exceeded a 10-minute command bound and was
killed **between the mutation and the restore**. The apply/run/restore shape assumes the process
survives to its third step; a wall-clock bound makes that assumption false, and nothing in the probe
itself notices.

**What caught it.** `tools/lifecycle_gate_dispatch.py`, on the very next gate run, refused before any
subprocess:

```
{"disposition": "refused", "gates": [], "paths": [],
 "reasons": ["unstaged path CLAUDE.md: worktree status 'M' would differ from the staged measurement"]}
```

That refusal is the whole defence. The residue was four substitutions in a file the round had
already edited legitimately, so `git status` alone would have looked ordinary to a hurried reader,
and a `git add -A` would have committed it.

**Two rules this produces.**

1. Size the bound to the probe, or scope the probe to the bound. The probe that died was measuring
   whether *any* module binds a set of prose names — a question answerable structurally by grep in
   under a second, which is how it was finally answered. Reaching for a behavioural sweep over 18
   modules, two of them the slowest in the repository, to settle a structural question was the
   error before the timeout was.
2. Never `git add -A` after a probe. Stage by exact path. The dispatcher refuses on unstaged and
   untracked paths precisely so a killed probe cannot ride along, and that refusal only works if
   the staging is explicit.

---

## Instance nineteen — the round shipped a narrowing gate and then launched seven agents that bypass it

**Class:** a mechanism delivered and not adopted by the very next thing that needed it.

This round's `gate-readers` guide split six gate readers so that certifying **one artifact** runs
211 tests in ~40 s instead of the module's 263 whole. Minutes later the orchestrator launched seven
verifiers whose prompt said only *"Do NOT run the whole tree unless your report needs it"* — and said
nothing about the narrowing path that had just been built.

**Measured while they ran**, at 19:07 with all seven alive:

| process | command |
|---|---|
| 84176 | `python3 -m unittest tests.test_report_content_contract` |
| 80475 | `python3 -m unittest tests.test_report_content_contract` — a **second, concurrent** run |
| 83167 | `python3 -m unittest tests.test_finding_guard` |
| 88443 | `references/finding_guard.py check` |

Load average **167.35**. `test_report_content_contract` is the module independently measured at
292.3 / 158.8 / 101.5 / 111.5 s across four runs on this host — the variance is contention, and this
is what produces it.

**What was NOT happening, checked before reacting.** The fear was seven full suites. A verification
report does **not** carry a whole-tree reading: the existing v6 verification report contains zero
occurrences of `Final tests`, and the only mandated section for the `verification` role is
`## Falsifiability samples`. So no whole-suite runs were queued; the contention is per-card module
work, badly parallelised.

**Why they were not killed.** All seven were alive and progressing — 69 to 144 tool calls each,
every one having written within the previous 30 seconds, 23 minutes in. A kill costs the 23 minutes
seven times over **plus** a full context re-read per replacement, measured at roughly 600 kB of
tokens per agent earlier in this same session. Killing to save contention would have cost more than
the contention.

**The prospective fix, which is the whole point of recording this:**

1. A verifier checking an **artifact** must go through `tools/lifecycle_gate_dispatch.py`, which
   narrows the module to the staged subject. The prompt must say so by name; "don't run the whole
   tree" does not imply it.
2. Heavy source modules re-run for a card's mutation are legitimate, but must be **serialised**
   across agents, not fanned out seven ways. One wave of two or three verifiers costs less wall
   clock than seven contending, because this host's slowest module triples under load.
3. The general rule: **when a round ships a cost mechanism, the next launch prompt is where it has
   to be adopted.** Nothing else will notice that it was not.

### Instance nineteen — CORRECTED, and the correction is itself instance twenty

The entry above blamed contention on the wrong thing, and the diagnosis was wrong **twice in five
minutes, by the same mechanism this file exists to catalogue: a reading that matches a name instead
of a behaviour.**

**Wrong reading #1 — a snapshot.** `pgrep -fc concurrent_test_run` returned `0` and was reported as
"no verifier ran the full suite". A single point-in-time process count cannot see anything that ran
before or after that instant. It was not evidence of absence; it was one frame.

**Wrong reading #2 — a substring.** Re-measured from the transcripts by counting the string
`concurrent_test_run`, it returned **23** and was reported as 23 full-suite runs, one agent doing 13.
But most hits were `--help`, `grep -n 'def '` and `sed -n '259,315p'` — an agent **reading that
file**, because its card is *about* that file. Counting the filename counted inspection as execution.

**The correct reading.** Matching `python3 …tools/concurrent_test_run.py` while excluding `--help`
and inspection commands gives **5**, all by one agent, and every one carries
`--root <scratch fixture dir>` rather than the repository. That agent is verifying the card whose
subject *is* the runner's timing log, and it exercises it against a synthetic tree of a couple of
modules. **Zero agents ran the repository's 2,728-test suite. The pinned-reading handoff worked.**

**What actually loads the machine**, measured directly rather than inferred: two concurrent
`tests.test_report_content_contract` (the ~350 s module), one `tests.test_finding_guard`, one
`finding_guard.py check`. Per-card module work, run whole instead of narrowed.

**And a large share of it is the orchestrator's own instruction.** The v6-IV verifier's prompt says
*"widen finding 4's negative result beyond three modules if you can afford it"* — that is the
18-module sweep, which includes both of the slowest modules in the repository and which already
exceeded a ten-minute bound once today. The expensive thing was asked for.

**What is genuinely missing, and this part of the original entry stands:**
`references/worker-execution-protocol.md:219` writes *"never the whole suite — the integrator runs
that once"* for **implementation workers**. `impl-verify/SKILL.md` has no equivalent sentence for
verifiers, and nothing in either tells a worker to narrow an **artifact** check through
`tools/lifecycle_gate_dispatch.py`. The mechanism exists for one half of the lifecycle and was never
extended to the other.

**The rule for the reader of this file:** three times today a diagnosis was published before its
reading was checked against the property it claimed. A snapshot is not a census, a filename is not
an execution, and a proxy is not the thing. Check the reading before reporting the finding — this
file's whole subject applied to its own author.
