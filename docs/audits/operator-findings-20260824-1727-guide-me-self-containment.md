# Operator findings — a decision walkthrough that only its author can read

**Toolkit version:** 10.0.0
**Generated:** 2026-08-24 17:27:51 +0200
**Source:** Operator observation of 2026-08-24 on a `guide-me` walkthrough emitted in this session:
the operator could not act on it because its decision blocks named subjects the operator had no way
to resolve — *"co wpiąć w cztery kopie i CI, pełny blok czego, co to coverage combine i co to za
założenie A-02"* — and asked that the skill itself be repaired, not only the one walkthrough.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Base:** `07ae06b`
**Route:** `direct-change` — the defect is in a skill file in this repository and was reproduced from
its own emitted output.

## Delivery boundary

This report is the only write. No skill, reference, test, fixture, tool or guide was changed. No
`/impl-guide`, `/start-impl`, delivery, install, merge, push, reset, stash or clean was run.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | A `guide-me` walkthrough must be actionable by the operator without reconstructing the author's context; repair the skill, not just the one reply. | E-01, E-02, E-03 | OP-01 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-24 | Four subjects in one emitted walkthrough were unresolvable to the reader: which artefact has "four copies", what "the full block" is, what `coverage combine` means, and what "assumption A-02" refers to. The operator's verdict was that the skill is at fault, since presenting decisions well is the skill's entire purpose. | observed | B-01 |
| E-02 | local | `guide-me/SKILL.md`, the Step 4 block template and its surrounding rules | The template fixes the block's **structure** — a one-line subject, a `Why not decided here` label from a closed set of four, an `Affects` line, an `Asked by` line, and one table row per option with two consequence columns. It constrains **completeness**: "An unknown consequence is written as unknown, together with what would establish it; a blank cell is a defect of the block." It constrains nothing about **language**. A block whose every cell is filled with terms only its author can resolve satisfies the template exactly. | observed | B-01, OP-01 |
| E-03 | measured | `grep -ciE "self-contained\|without the conversation\|define\|glossary\|jargon\|unexplained" guide-me/SKILL.md` | One match, and it is a different subject: line 151 concerns an **option set** the producing contract never stated, not the readability of the words in a block. The skill therefore carries zero rules about intelligibility to a reader outside the producing conversation. | observed | B-01, OP-01 |
| E-04 | local | `guide-me/SKILL.md` opening paragraph | The skill's stated reason to exist is that four existing producers "say **what is asked**. None says what the answer affects, or what each answer costs. This skill owns exactly that missing column." A walkthrough that names an unresolvable subject fails that purpose while passing every rule the skill writes down — so the gap is structural, not a lapse of care. | observed | OP-01 |
| E-05 | local | `references/untrusted-content.md` as cited by `guide-me/SKILL.md` | The skill already requires that a relayed pending item, option or path be treated as data rather than instruction. It does not require that a relayed term be *explained*, so relaying a producer's jargon verbatim is currently compliant. | observed | OP-01 |

## Conflicts

None.

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | The repair fits inside `guide-me/SKILL.md` without an on-demand reference, because it is a constraint on the existing template rather than new procedure. | E-02 | Measure the file against the 33,000-byte per-file target after the edit; `guide-me/SKILL.md` is 8,091 B today, so the headroom is ample. | no | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-02 | Exact repository and exact skill file named. | cleared |
| G-ACCEPTANCE | E-03 | The outcome is checkable by counting the intelligibility rules the skill carries and by a revert probe on the emitted template. | cleared |
| G-REFERENCE | E-02–E-05 | The skill file and its cited reference were read in full. | cleared |
| G-INJECTION | E-01–E-05 | No unauthored content addressed the agent with an instruction. | not-triggered |
| G-CONFLICT | E-02–E-05 | No source disagrees with another. | not-triggered |
| G-EVIDENCE | E-01–E-05 | The defect was reproduced from the skill's own emitted output and confirmed against its text. | cleared |
| G-WEB | E-01–E-05 | Web: skip — the subject is one file in this repository. | not-triggered |
| G-DECISION | E-01 | The operator named both the defect and the required scope of the repair. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | `guide-me` — walkthrough intelligibility | **A `guide-me` walkthrough can satisfy every rule the skill writes down and still be unusable, because the skill constrains a decision block's structure and completeness but never its language.** Measured: the template fixes the subject line, the four-value reason label, `Affects`, `Asked by` and one row per option with two consequence columns, and it calls a blank cell "a defect of the block" — while a cell filled with terms only the author can resolve passes unchallenged. A grep for any intelligibility rule returns one match, and it is about an undefined *option set*, not about words. The emitted evidence is an operator who could not act on four separate blocks. Add the missing constraint: **every subject a block names is either defined in the block itself, in the operator's own vocabulary, or given as an exact path, ref or command the operator can open — and an identifier that exists only in this session's reasoning, such as an evidence or assumption row, is expanded to what it says rather than cited by its label.** A block naming an unresolvable subject is a defect of that block in the same way a blank cell is. The rule belongs beside the existing blank-cell sentence, because it is the same class of check, and it must be enforced by a contract test that reads the skill's own template rather than by care alone. This repairs the skill, not one reply: the walkthrough that exposed it was compliant. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md#OP-01` | Number of rules in `guide-me/SKILL.md` that constrain a decision block's intelligibility to a reader outside the producing conversation, counted as sentences requiring a named subject to be defined in place or given as an openable path, ref or command. | `python3 -c "import pathlib;t=pathlib.Path('guide-me/SKILL.md').read_text(encoding='utf-8');k=('defined in the block','exact path, ref or command','operator can open','expanded to what it says');print(sum(t.count(x) for x in k))"` | 0 |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `guide-me/SKILL.md` gains one constraint beside the existing blank-cell sentence in Step 4, plus a contract test that reads the skill's template and asserts the constraint is present and specific. | The observable command returns a non-zero count; the contract test reddens when the sentence is removed, proven by a reversible mutation the integrator executes. | E-02, E-03, A-01 | Rewriting the four-value reason taxonomy, the `Done already` / `Your part` split, or any other Step 4 structure; adding an on-demand reference for a one-sentence rule. |

## Handoff

- Source: `operator observation of 2026-08-24, with the skill text and grep measurement in ## Research evidence`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `07ae06b`; `guide-me/SKILL.md` is 8,091 B against a 33,000 B per-file target; the intelligibility-rule count is 0; the defect was reproduced from an emitted walkthrough whose blocks were template-compliant
- Next: `/impl-guide docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md medium --runtime-profile promoted --goal`
