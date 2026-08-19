# Implementation Guide — one name, one product-review class, one source for the group labels

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-findings-20260819-2233-naming-adoption.md`
**Generated:** 2026-08-19 22:35:00
**Severity filter:** low
**Start profile:** default

## Triage notes

Three findings, three cards, none rejected and none `landed` — nothing in this repository has done
any of this work.

**Step 1.7 cycle count: zero for all three subjects.** Naming has been *discussed* — `IMPL-10` of
the operator-experience round produced the proposal these findings adopt — but a proposal that
renames nothing consumed no delivery cycle for these subjects, and no earlier finding names the
package identity, the `PR-nn` collision or the group-label divergence. The gate does not fire.

**This is the first guide written under the falsifiable card contract**, which landed in
`c88a555..9612b70` hours ago. Every `#### Edge cases` and `#### Test scenarios` bullet below states a
claim that can be contradicted, or the declared second shape `"not testable, and why"`. If any bullet
here is in neither shape, that is a defect of this plan and `start-impl` will report it against this
guide in `## Deviations from plan` — which is the seam that gives the rule teeth, and it points at
me.

**Two figures the proposal carries are stale and are not reused.** It was written mid-round against
21 installed skills where there are now 27, and it says five skills print the package name in their
version display. Measured at `9db541b`: **six** — `brain-memory`, `kickstart`, `learn-project`,
`latest-changes-review`, `memory-curate`, `session-wrap-up`. Derive the set; do not copy either
number.

## Card index

| Card | Source | Workstream | Wave | Tier |
|---|---|---|---|---|
| IMPL-01 | `#OP-01` | A — the documents | 1 | standard |
| IMPL-03 | `#OP-03` | A — the documents | 1 | standard |
| IMPL-02 | `#OP-02` | B — the vocabulary | 1 | high |

---

### IMPL-01: One package name

**Source:** `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — the documents
**Wave:** 1
**Reasoning tier:** standard

#### Context
Four self-names, three of them naming a vendor for a toolkit that also runs under Codex, and the
fourth a directory name doing duty as an identity. There is no string a person or a document can use
to refer to the thing.

#### What to do
1. Set the H1 of `README.md`, `AGENTS.md` and `CLAUDE.md` to the one name, `plumbrule`. Keep each
   document's own subtitle or first paragraph — this replaces the identity, not the description.
2. Set `[project] name` in `pyproject.toml` to `plumbrule`.
3. Replace `claude-skills` in the version-display target of every skill that prints one. **Derive
   that set** with `grep -rl 'claude-skills v{version}' */SKILL.md`; it is six today and the count
   is not to be hardcoded anywhere.
4. Rename no skill, no directory and no finding class. Do not touch `version.txt` — the version
   number is a separate operator decision already taken and is not this card's.

#### Scope
- Files: `README.md`, `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`, and the `SKILL.md` of every skill whose version-display target names the package

#### Definition of Done
- [ ] The four self-names collapse to one: the observable in `#OP-01`'s row returns a single-element list
- [ ] No skill directory, skill name or finding class changed — `git diff --name-status` shows no rename
- [ ] `python3 tools/skill_payload_budget.py` exits 0; the net byte delta per skill is recorded
- [ ] Existing tests pass, including `tests/test_version_consistency.py`

#### Edge cases
- The version-display set is derived at implementation time, so a seventh skill added between planning and execution is caught rather than missed; a hardcoded six would leave it naming the old package.
- `pyproject.toml`'s `[project] name` is the only Python package identity in the repository, so changing it renames no import: the only package is `tools`, and nothing imports by distribution name.
- Not testable, and why: whether `plumbrule` reads well to a newcomer. No assertion can settle it and none is written.

#### Test scenarios
- **Unit:** the four self-name sources return one distinct string where they return four today, and a test asserting the H1 of all three documents fails if any one is left behind.
- **Integration:** `tests/test_version_consistency.py` stays green — the version's three synchronized homes are unaffected by a name change, and a run that reddens it means the edit reached the version rather than the identity.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-02: `PROD-nn` beside `PR-nn`, and `PR-nn` forever

**Source:** `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — the vocabulary
**Wave:** 1
**Reasoning tier:** high

#### Context
`PR-nn` means product review and reads as pull request. The alternation at
`references/finding_guard.py:78` is the one machine source of the vocabulary; two documents
enumerate it for a reader and `tests/test_skill_behaviour.py` asserts both enumerations equal the
derived set, so the copies are already guarded — which is what makes this a small change rather
than a sweep.

#### What to do
1. Add `PROD` to `FINDING_TOKEN`. **Keep `PR`**, and write the reason where the alternation is:
   `product-review` runs against target repositories that may hold real `PR-nn` rows this repository
   has never seen, and this alternation is the vocabulary those repositories are parsed with, so it
   must stay a superset of every class ever emitted rather than of every class visible here.
2. Add the `PROD-nn` row to the glossary in `references/review-lifecycle.md` and extend the
   `stable ID:` sentence, which a test requires to equal the derived set.
3. Extend the tracked-vocabulary list in `references/conversion-review-modes.md`, under the same
   requirement.
4. Have `product-review/SKILL.md` emit `PROD-nn` in new reports. Migrate no committed report —
   every one of them is immutable, and `PR` staying in the alternation is what keeps them readable.

#### Scope
- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `references/conversion-review-modes.md`, `product-review/SKILL.md`

#### Definition of Done
- [ ] `PROD` and `PR` are both in the derived prefix set; `#OP-02`'s observable returns `True, True`
- [ ] The reason `PR` is retained is written beside the alternation, not only in this card
- [ ] Both reader-facing enumerations equal the derived set — `FindingVocabularyTests` green
- [ ] `product-review/SKILL.md` emits `PROD-nn`; no committed report is edited
- [ ] The net byte delta on `references/review-lifecycle.md` is recorded and every family that reads it is re-measured live; it is on four families' mandatory paths and has moved a ceiling twice this week
- [ ] Existing tests pass

#### Edge cases
- A report already carrying `PR-nn` rows still parses and still resolves its refs, because `PR` stays in the alternation — removing it would orphan every committed product-review finding, and the test that sweeps tracked artifacts fails if any ref stops resolving.
- A target repository emitting `PR-nn` under an older copy of the toolkit is parsed unchanged, which is the reason the superset rule is written down rather than left as intent.
- `HAND-nn` stays outside `FINDING_TOKEN`, and a test asserts that; adding `PROD` beside it must not pull `HAND` in.

#### Test scenarios
- **Unit:** the derived prefix set contains both `PROD` and `PR`, and the two reader-facing enumerations equal it — dropping `PROD` from either document reddens the enumeration test by name.
- **Integration:** every ref in every tracked artifact still resolves after the alternation widens, so the guard's open count is unchanged by a vocabulary that only grew.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-03: One source for the group labels

**Source:** `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-03`
**Severity/Priority:** 💡 low
**Workstream:** A — the documents
**Wave:** 1
**Reasoning tier:** standard

#### Context
`README.md` groups the toolkit under 8 hand-written labels; `families.json` enforces 5; two
coincide. A newcomer learns a taxonomy no guard validates, while the taxonomy deciding context
budgets, routing families and evidence obligations appears nowhere they look.

#### What to do
1. Use the fixture's five family names, plus one label for `unassigned`, as the `Group` values in
   `README.md`'s `## Skills` table and in the corresponding regions of `AGENTS.md` and `CLAUDE.md`.
2. Change no fixture key and rename no skill. If a family label reads badly in prose, change it in
   the fixture so both move together — that is the point of having one source.
3. Add the guard that makes this stay true: the set of group labels a document shows is derived
   from `families.json` rather than compared against a list in the test.

#### Scope
- Files: `README.md`, `AGENTS.md`, `CLAUDE.md`

#### Definition of Done
- [ ] Every group label in all three documents is a family name from `families.json` or the single `unassigned` label
- [ ] `#OP-03`'s observable shows the shown-label set and the family set coinciding, where they share 2 of 8 today
- [ ] The mirrored quality-gate block stays byte-identical across the three documents and `.github/workflows/tests.yml`
- [ ] A guard derives the label set from the fixture rather than listing it
- [ ] Existing tests pass

#### Edge cases
- A skill in no family shows the `unassigned` label rather than being omitted from the table, so a reader can see it exists and that it is deliberately unfamilied — omitting it would hide `toolkit-help` entirely.
- A future sixth family appears in the documents without any edit here, because the label set is derived; a test asserting five labels would have to be edited instead, which is why the guard derives rather than counts.

#### Test scenarios
- **Unit:** the distinct group labels shown by each document are a subset of the fixture's families plus `unassigned` — renaming one family in the fixture without touching the documents reddens it by name.
- **Integration:** `test_every_documented_gate_block_copy_is_identical` stays green, proving the edit reached the skills table and not the gate block.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. Guide
execution waves are composed by tier and start profile, then split by file ownership. All waves
remain inside this guide's initial `/start-impl` attempt; no wave alone consumes or increments
`delivery_round`.

### Guide execution wave 1 — `standard` and `high` (parallel, file-disjoint)
- **Agent 1 — Workstream A: the documents** — IMPL-01, IMPL-03 — files: `README.md`, `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`, and the derived set of `SKILL.md` files whose version-display target names the package — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: the vocabulary** — IMPL-02 — files: `references/finding_guard.py`, `references/review-lifecycle.md`, `references/conversion-review-modes.md`, `product-review/SKILL.md` — complexity: M — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 2 | 3 | M | mixed — see below | default | none |

**This wave knowingly keeps two tiers rather than serialising them, and states the cost.** Splitting
them would buy one extra guide-execution-wave boundary — one more serialization point and one more
orchestrator gate pass — for two agents that share no file. The tiers are not mixed *within* an
agent: agent 1 is wholly `standard`, agent 2 wholly `high`, so no card pays an uplift and no agent
line carries a range.

**Ownership note.** `IMPL-01` and `IMPL-03` share workstream A because both edit the same three
documents; they cannot be split across agents. Agent 2 touches none of those three.

## Handoff
- Source: `docs/audits/operator-findings-20260819-2233-naming-adoption.md`
- Scope: `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-01`, `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-02`, `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-03`
- State: `planned`
- Evidence: `9db541b`; the Step 1.7 cycle count is zero for all three subjects; the version-display set re-measured as six skills rather than the proposal's five, and the installed corpus as 27 rather than its 21, so neither of the proposal's figures is reused
- Next: `/start-impl docs/impl-guides/operator-findings-20260819-2233-naming-adoption-impl-guide-20260819-2235.md`
