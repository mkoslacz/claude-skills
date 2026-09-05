# R10-worker-protocol — IMPL-74, IMPL-75

**Base:** `ce703557f6d142b9678315ae1e88bb32d864f2f1` (clean, fast-forwarded from `ad535d7`).
**Protocol digest verified:** `6fd63521267bdbe200cae6a17a6f247cfd70d93ce79d5376533c9d20dd89b05b`.
**Result: no source change, no commit.** Both cards' only unmet bullet is a frozen control literal
that **no implementation of the card can meet**, because a *sibling card of the same guide* moved
the counted number before either card ran — and in both cases the counted item is a false positive
of the reader's own proxy, not a real breach of what the bullet guards.

---

## 1. Both readers reproduce their emission values exactly at the emission commit

Re-run verbatim against `86969a2` (the guide's own "additional guide-time reading" commit), reading
the same `references/*.md` + `*/SKILL.md` file set from Git blobs rather than the worktree:

| Reader | at `86969a2` | at my base `ce70355` |
|---|---|---|
| IMPL-74 | `{'standalone_gate_rules': 0, 'documented_mandated_gate_invocations': 12}` | `{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': 13}` |
| IMPL-75 | `{'durable_read_only_agent_rules': 0, 'files_instructing_an_agent_launch': 10}` | `{'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11}` |

The emission row matches the guide's recorded cell byte for byte, so the readers are being run
correctly and the delta is real. The verification measured 13 and 11 at `16aa807`; I measure the
same two numbers at `ce70355`. (`standalone_gate_rules` rose 3 → 4 and
`durable_read_only_agent_rules` stayed 4 between those two commits; both are load-bearing halves and
both remain met.)

## 2. Per-file attribution: neither card's own scope files contribute the extra

Neither card's declared scope files (`references/worker-execution-protocol.md`,
`start-impl/SKILL.md`) contribute a single counted item to either control half at either commit.

**IMPL-74** — `documented_mandated_gate_invocations` per file, `86969a2` → `ce70355`:

```
impl-verify/SKILL.md                          1 → 1
ingest-learnings/SKILL.md                     2 → 2
operator-brief/SKILL.md                       1 → 1
progress-status/SKILL.md                      1 → 1
references/optimization-shadow-contract.md    2 → 2
references/review-lifecycle.md                4 → 5   <-- the whole delta
start-impl/SKILL.md                           1 → 1
references/worker-execution-protocol.md       0 → 0
```

**IMPL-75** — the launcher file set is identical at both commits except for one addition:
`session-learnings/SKILL.md`. `references/worker-execution-protocol.md` is a launcher at neither.

## 3. Provenance: both extras were landed by sibling cards of this same guide

Bracket measurement across each introducing commit (`<sha>^` vs `<sha>`), same reader:

| | introducing commit | before → after | card's delivery commit | ancestor? |
|---|---|---|---|---|
| IMPL-74's 13th | `cc38e980aa17cc9906f9140f98e8dd93171cde28` `feat: gate-reader coupling [IMPL-85]`, 2026-09-02 22:55:39 +0200 | `documented_mandated_gate_invocations` **12 → 13** | `02bf446d9892dcc2182bbb972e1d3df17c8b1228` (2026-09-03 09:58:30) | `git merge-base --is-ancestor cc38e98 02bf446` → **0** |
| IMPL-75's 11th | `7647e8b2917ba2dfd375c517ffdfe1bfb86fc76d` `feat: launch-rung retrospection lens [IMPL-12]`, 2026-09-02 22:14:00 +0200 | `files_instructing_an_agent_launch` **10 → 11** | `423bde55cf11a16d82e1d004fe9fd0cd1304db18` (2026-09-03 08:02:28) | `git merge-base --is-ancestor 7647e8b 423bde5` → **0** |

Every SHA above proven with `git cat-file -e`. Both `IMPL-85` and `IMPL-12` are cards of the *same*
guide `merged-review-v5-impl-guide-20260901-1818.md`; `IMPL-85`'s verification outcome is
`verified` (severity **critical**).

The two extras are not incidental text — each is **mandated verbatim by its sibling card's
`#### What to do`**:

- `IMPL-85` item 1, bullet 1: "a gate reader is also an ordinary editable test module — the
  `markdown-*` IDs in `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` resolve to seven tracked
  modules under `tests/`". Delivered at `references/review-lifecycle.md:450-452`.
- `IMPL-12` item 1: a seventh/eighth numbered lens that "reads the model and effort actually
  recorded per launched agent". Delivered at `session-learnings/SKILL.md:90`.

## 4. The only mutation that restores each literal deletes that delivered sibling work — measured

Both mutations applied, measured, and restored byte-identically (SHA-256 of each file identical
before and after; `git status --porcelain` empty at both restores).

| Probe | Mutation | Reader result | Restore |
|---|---|---|---|
| M1 | `references/review-lifecycle.md`: delete the 3-line sentence `IMPL-85` item 1 mandates ("The `markdown-*` IDs in … `GATE_COMMANDS` resolve to seven / tracked modules under `tests/`, so a gate reader is also an ordinary editable test module that a / card may change.") → `""` | `{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': **12**}` — the bullet's literal | verified byte-identical (`d87765f9a212bb7b521aff920abe5196ff5f9e75918a62ebbd69cb8b00bda3b5`) |
| M2 | `session-learnings/SKILL.md:90`: `…recorded for each launched agent,` → `…recorded per fan-out member,` (a reword, not even a deletion) | `{'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': **10**}` — the bullet's literal | verified byte-identical (`89f9e373156546a9344707c014179403a6fed976f7857cdbef1a0739b6ec1e5f`) |

So each literal **is** reachable — and the only route to it is deleting or degrading text a sibling
card was verified for delivering. That is the forbidden repair, so neither bullet is reachable by
any admissible change. Both were reverted; nothing was left in the tree.

## 5. The rise is a proxy artefact, not a breach of what the bullet guards

Each bullet states its own intent:

- IMPL-74: "this card adds a rule, not another documented invocation; **a rise means new
  gate-command text was introduced**."
- IMPL-75: "this card adds no new launcher; **a rise means launch-instruction text was introduced
  somewhere it should not be**."

Neither happened.

- The 13th `documented_mandated_gate_invocations` is a **possessive mention of the tool's internal
  constant** (`tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS`), not a documented invocation of
  it. The reader counts the bare substring `lifecycle_gate_dispatch.py`, so any mention of the file
  counts as an invocation.
- The 11th `files_instructing_an_agent_launch` is `session-learnings/SKILL.md`, a **retrospection**
  skill that instructs no launch at all. Every one of its `launch` occurrences (lines 76, 87, 90,
  94, 96-97, 102, 115, 251) reads launch evidence produced elsewhere; the regex has no
  instruction-mood requirement and fires on the phrase "each launched agent" inside a lens
  *description*.

So both control halves are mention-counters standing in for "did this card introduce a new X", and
both were tripped by a sibling's prose about the thing rather than a new instance of the thing.

## 6. Every other DoD bullet of both cards still holds at `ce70355`

- IMPL-74 b1: `standalone_gate_rules` = **4** (>= 1). Carriers at
  `references/worker-execution-protocol.md:221` and `:304`, `start-impl/SKILL.md:242` and `:529`.
- IMPL-75 b1: `durable_read_only_agent_rules` = **4** (>= 1), one of which is the card's own rule at
  `references/worker-execution-protocol.md:99` (`## Read-only agent class`); the other three are
  IMPL-12's lens text at `session-learnings/SKILL.md:91, 107, 251`.
- Both cards' named test classes, run once, scoped to my role:

```
python3 -m unittest tests.test_skill_behaviour.StandaloneMandatedGateRuleTests \
                    tests.test_skill_behaviour.ReadOnlyAgentClassTests
Ran 8 tests in 0.244s
OK
EXIT=0
```

## 7. What an operator can do with this

Neither bullet can be closed by implementation. The two admissible dispositions are an operator
decision on the guide's own frozen control cells, or an `IV-nn` row recording that a control half of
a card's DoD was invalidated by a sibling card of its own package — the pattern CLAUDE.md already
names ("An expected-effect observable can be invalidated by a *sibling card in its own package*").
The distinguishing evidence here, beyond staleness, is §5: the rise is a **false positive of the
control reader's substring proxy**, so no regression of the guarded property occurred and no
follow-up work is owed on the property itself.

## Deviations from plan

1. No file in the repository was changed and nothing was committed, because every change that would
   close either bullet is one the round's own rules forbid (deleting or degrading verified sibling
   work). `git status --porcelain` is empty at `ce703557f6d142b9678315ae1e88bb32d864f2f1`.
2. The `## Card walk` mutation discipline was applied to the *falsification* of the bullets rather
   than to closing them: both mutations in §4 were applied, measured, and restored byte-identically,
   with the restored digests recorded rather than predicted.
