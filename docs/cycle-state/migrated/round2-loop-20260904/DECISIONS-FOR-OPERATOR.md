# Decisions waiting for the operator — merged-review-v6 round, night of 2026-09-03/04

Nothing here was decided by the agent. Each item names what is true, what the options cost, and what
is blocked until it is answered. Measured, not narrated.

---

## D1 — Two red modules, one class: an immutable artifact violates a rule enforced later

The published release gate is red at HEAD for exactly two reasons, and neither is a code defect.

### D1a — `tests.test_report_content_contract`: 12 corpus failures against this round's own reports

Measured at HEAD: whole-tree scope 258 tests, **12 failures**; staged-artifact scope 192 tests,
**exit 0**. Every failure is a corpus sweep. The subjects are the two reports this round committed —
the implementation report contributed 8, the verification report added 4.

**Why they escaped.** `IMPL-15` (Card A) split the report reader: 192 per-artifact tests on the
staged-role gate, 66 corpus and control tests on the whole-tree gate. Both reports passed their
staged-role gate — which now runs only the per-artifact class — and the whole-tree gate that would
have caught them runs BEFORE the report exists. Before Card A the staged gate ran the whole module,
so a staged report WAS checked corpus-wide. Card A bought 261 s -> 123 s of staged-gate time by
removing exactly that check, and nobody named the trade: not the finding, not the spec, not the card,
not the orchestrator's launch brief.

**Options.**
1. *Move the boundary* — record these two reports in a pre-rule baseline, as the repository already
   does for guides in `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`. Cheap,
   sanctioned, and it keeps new violations failing. It also permanently accepts 12 defects.
2. *Supersede the reports* — write replacements that comply. The originals stay tracked and still
   sweep, so this does not by itself clear the red.
3. *Fix the split properly* — the staged-role gate runs the per-artifact class PLUS the corpus
   sweeps restricted to the staged artifact. Keeps Card A's prize (cost proportional to the artifact,
   not to the 229-report corpus) and restores what it removed. This is the only option that stops the
   next report shipping the same way, and it needs a card.

Recommended: 3, with 1 as the interim so the gate can go green while 3 is planned.

### D1b — `tests.test_gate_reader_scope_contract`: 15 defects in the v6 guide

The guide ships 15 cards whose `#### Scope` names a gate-reader test module without a
`**Gate reader:**` field. Provenance re-derived: the module was added at `cc38e98`, the guide
committed at `5782123`, so it went red at the guide commit — before wave 1. No wave caused it.

It escaped because the `guide-goal-plan` role's gate set does not include that module. **The gate
could not see a defect in the artifact it certifies** — which is Card A's own subject, hit by the
round that fixes it.

The guide is immutable and the module has no baseline mechanism (`assertEqual(defects, [])`, strict
zero). Same three options as D1a. An agent had the baseline to hand in wave 4 and did not use it,
deliberately.

---

## D2 — Seven `-1818` cards carry DoD bullets no implementation can meet

Not seven failures. One finding about the guide, measured seven times by independent agents that
each verified the diagnosis rather than repeating the verification's story.

| Card | Why unmeetable |
|---|---|
| `IMPL-9` | the ref that must stay open was closed `verified` by another guide's `IMPL-1` **the day before this guide's base** |
| `IMPL-12` | `lenses == 7` is stale; a later delivered card added an eighth. Meeting it means deleting delivered work |
| `IMPL-19` | needs the operator's own decision answer, which no agent can supply |
| `IMPL-23` | proven, not observed once: no change inside the declared file set reddens it on this host |
| `IMPL-45` | its `33,000 B` literal was superseded by your own `landed` decision raising the target to 37,000 |
| `IMPL-61` | residue 0 is unreachable — 3 of 9 frozen rows must never be prefixed; prefixing them is a regression |
| `IMPL-81` | needs a sentence in an implementation report that is now immutable |

`IMPL-41` is sharper still: its DoD requires a retention boundary that merged-review-v6's `IMPL-8`
**deleted**, on a card sourced from `IV-18` of this very verification and itself closed `verified`.
Re-adding it would revert a verified card and redden the test that pins the removal.

**The toolkit's own words fit exactly:** "an inadmissible expected effect is a defect of the finding,
not the implementation". These cards look like permanent `partial`s and are better closed as
`landed` or `discharged` decisions with their measurement, rather than re-attempted every round.

---

## D3 — Declared disjointness is not actual disjointness

Two repair agents (`IMPL-45`, `IMPL-61`) both wrote `tests/fixtures/skill-behaviour/context-budget.json`,
which **neither declared in its `- Files:`**. They collided on cherry-pick with two different
recordings of the same measurement (607910/303436 against 608266/303792), and the true value at the
integrated tree was a third (608002/303528). Repaired by the integrator at `ce70355`, the same way
merged-review-v5 repaired it at `bd6263d`.

This is the limit of Card C's rule as written: it says derive the relation from what a card
declares — and a card can declare incompletely. Worth a follow-up card: derive the relation from the
files a card's own tests and DoD actually touch, not only from its `- Files:` line.

---

## D4 — Smaller, already recorded, no action needed tonight
- `IV-23`'s recorded `Read how` passes for the wrong reason: it mutates the first `proceed` at
  line 461 (Step 2), not the recovery block at 604. Its recorded `Value at emission: 0` does not hold.
- `tools/concurrent_test_run.py:125-128` inherits `os.environ` and never strips
  `LIFECYCLE_GATE_SCOPE`, so a globally exported value would silently narrow the whole-tree gate.
  Latent; nothing exports it today.
- No canonical `worker-terminal-receipt-v1` exists for any worker of this round, though `IMPL-6` of
  this same guide is the card that gave that obligation a reader.
- The mandatory post-wave `CLAUDE.md` architecture update was not performed; carried as `IV-09`.

---

## D5 — CLAUDE.md names a SKILL.md target the tool does not enforce (defect, not a decision)

Recorded 2026-09-04 14:37. **No operator decision is needed; this is a note so the fix lands with
the right card rather than from my hands.**

`CLAUDE.md` states: *"`SKILL.md` target: 33,000 bytes, raised from 30,000 by `IMPL-28`"*.
`tools/skill_payload_budget.py` line 75 reads `TARGET_BYTES = 37_000`, and the tool prints
`target: 37000 B`. The published document names a budget 4,000 B tighter than the one actually
enforced.

Consequence is small but real and in the wrong direction: a reader planning a skill edit against
CLAUDE.md believes it has less headroom than it has, and — worse for this repository's habits — a
reader who checks the *document* instead of running the *tool* is doing exactly what
`docs/audits/…-0559-guards-that-look-alive.md` is about.

**Why I did not fix it:** `CLAUDE.md` is in the declared file set of
`merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` (wave 4). Editing it now would collide with
that card. The wave-4 launch prompt carries this note so the agent can correct the line while it is
already in the file, and report it as a deviation.

### D5 is WITHDRAWN — it was wrong, and the way it was wrong is the point

Corrected 2026-09-04 15:10 by reading the actual line instead of the one I remembered.

`CLAUDE.md:390` reads **"`SKILL.md` target: 37,000 bytes, raised from 33,000 at commit `18ede85`"**.
`tools/skill_payload_budget.py:75` reads `TARGET_BYTES = 37_000`. **They agree. There is no drift.**

What I actually read was `tools/skill_payload_budget.py:18`, a comment narrating the *history* of a
past raise — *"# 30,000 B target -- start-impl 29,972, impl-verify 29,970…"* — and took a historical
narrative for a current statement. Nothing in this repository was wrong; my reading was.

This is instance **fourteen**, same class as instance thirteen an hour earlier: a reading that is not
invariant under the property it names. Both were produced while *diagnosing*, not while building,
and both were stated to the operator before being checked. `tests.test_version_consistency` already
compares that figure against `TARGET_BYTES` and fails when they disagree — so a guard for this
existed, and consulting it would have taken one command.

---

## D6 — CLAUDE.md's two recorded context maxima are stale after wave 2 (wave 4's work, not a decision)

Measured 2026-09-04 15:10 at `94310f2`. **No operator decision is needed.**

`tests.test_version_consistency` has **2 real failures**:

```
CLAUDE.md: `delivery` maximum 171,581 B, fixture 172,876 B
CLAUDE.md: `review`   maximum 145,643 B, fixture 146,602 B
```

`IMPL-2` re-recorded `tests/fixtures/skill-behaviour/context-budget.json` from a live re-derivation
after growing two mandatory-path files. It correctly stayed inside its declared file set, and
`CLAUDE.md` is not in it — `IMPL-4`'s (wave 4). So the fixture moved and the document that mirrors
it did not.

**Two things confirmed, so this is not mistaken for something worse.** The **ceilings were not
raised**: the fixture still carries `review` 214,000 and `delivery` 255,000, unchanged. A third
defect line in the mutation control (`review ceiling 214,000 vs fixture 215,000`) is that test's own
injected mutation, not a real edit — `test_a_moved_fixture_ceiling_reddens_the_context_ledger`
expects exactly 1 defect and sees 3 only because the two genuine ones are already present.

**The plan anticipated this exactly.** The v7 execution plan's wave-4 row states: *"Relation forced
by: a card's edit moves a value recorded elsewhere"*. This is that relation firing as designed, and
`IMPL-4` closes it. The wave-4 launch prompt carries the two exact figures, because the card text
says *provenance* while what is actually stale is two **values**.

---

## D7 — the Node audit gate is red on an advisory this round did not cause

Measured 2026-09-04 17:12 at `804ad0c`, on the full published Node block, Node v22.22.3.

**Every other Node gate is green:** `npm ci`, `npm run test`, `npm run test:coverage`,
`npm run format:check`, `npm run lint` — all exit 0. The single failure is the audit policy:

```
UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs
(severity: moderate, range: >=6.14.2 <=6.15.3)
```

`npm audit` itself exits 1 with **6 vulnerabilities — 5 moderate, 1 high**:

| package | severity | via | fix |
|---|---|---|---|
| `qs` | moderate | `qs` | available, semver-compatible |
| `body-parser` | moderate | `qs` | available, semver-compatible |
| `express` | moderate | `body-parser`, `qs` | available, semver-compatible |
| `fast-uri` | **high** | `fast-uri` | available, semver-compatible |
| `stream-json` | moderate | `stream-json` | only by **downgrading** `firebase-tools` to 10.1.1, a major change |
| `firebase-tools` | moderate | `stream-json` | same downgrade |

**This round did not cause it.** `git diff --name-only 707cd52~1..HEAD -- 'design-prototype/**'`
returns **empty** — nine cards, and not one byte under `design-prototype`.

**Why I did not fix it.** Three separate reasons, each sufficient on its own:

1. `npm audit fix` rewrites `package-lock.json`. That is a dependency change, outside every card in
   this round, and this repository pins a deliberate `uuid ^11.1.1` override whose interaction with
   a lockfile rewrite nobody has measured.
2. The `firebase-tools` half cannot be fixed forward at all — npm's own remedy is a **major
   downgrade** to 10.1.1. That is a product decision, not a maintenance one.
3. `CLAUDE.md` records that audit-policy exceptions "remain reviewed and empty by default", so
   approving advisory 1158506 is by construction an operator act.

**The three options, with what each costs:**

- **`npm audit fix`** (no `--force`): closes `qs`, `body-parser`, `express` and the one **high**
  (`fast-uri`) with semver-compatible bumps. Leaves the two `firebase-tools`/`stream-json` moderates,
  so the gate stays red unless they are also approved. Cheapest real improvement, and it removes the
  only high-severity finding.
- **Approve advisory 1158506 in the audit policy**: turns the gate green today, changes no code, and
  leaves the vulnerability present. Reversible, and honest only if the exposure is genuinely
  irrelevant to a build-time prototype toolchain.
- **Both**: fix what fixes forward, approve only what cannot.

**Recommendation, for when you want it:** `npm audit fix` first — it is the only option that removes
the high-severity `fast-uri` finding — then decide separately about the two that require the
`firebase-tools` downgrade. I have applied none of them.
