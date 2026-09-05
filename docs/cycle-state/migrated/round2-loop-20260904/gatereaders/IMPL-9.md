# IMPL-9 — `tests-review` gains a gate-scope subject whose reading is derived

Guide: `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820.md#IMPL-9`
Source: `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-02`
Base: `77f634fc0b8c363c26348d2d3241291a2b0caa04` (worktree fast-forwarded to it, verified by `git rev-parse HEAD`)

## What landed

- `references/tests-review-areas.md` — subject **6. Gate scope — can a gate that certifies one
  artifact narrow to it**, in the shape the other five use; title line changed `five` -> `six`.
- `tests-review/SKILL.md` — `the five subjects` -> `the six subjects`, and one `| 6 | Gate scope |`
  row in the `## Subject verdicts` template. Frontmatter `description:` untouched.
- `tests/test_tests_review_contract.py` — `gate_scope_lens_defects()` plus
  `TestsReviewGateScopeLensTests` (13 tests). Module goes 57 -> 70 tests.

## The ownership boundary this card is mostly about

The subject derives its gate set from the **target repository's own declaration** of what each gate
runs — dispatcher table, workflow steps, hook scripts, documented gate block — in that repository's
own names. It imports none of this toolkit's vocabulary: a scoped grep of the subject-6 section for
`GATE_COMMANDS`, `LIFECYCLE_GATE_`, `GATE_SCOPE`, `gate_scope`, `lifecycle_gate_dispatch`,
`tests.test_` and `tests/test_` returns `[]`, and `test_the_subject_imports_no_identifier_of_this_repository`
is the live assertion of that. (The whole-file grep hits one line — line 6, the pre-existing
"do not rename this file" note naming `tests/test_skill_behaviour.py` — which is outside the subject
and predates this card.)

The subject says, in the file, that **a hand-written list of module names is the answer it exists to
refuse**, and why: a list is correct only for the gates that existed when someone typed it, and one
gate repaired by hand then reads as the subject closing while its siblings still run whole.

No assertion here counts this repository's current unnarrowed gates. That number is exactly what the
other eight cards of this guide moved, so a test asserting it would be an `OP-01` duplicate and would
go vacuous as those cards land. What is asserted is that the subject **demands** a derived reading
and **refuses** a listed one.

## DoD

### 1. The source `Read how`, re-run verbatim

```
python3 -c "import re,pathlib;t=pathlib.Path('references/tests-review-areas.md').read_text();subj=len(re.findall(r'(?m)^### \d+\.',t));scope=len(re.findall(r'gate[- ]scope',t,re.I))+len(re.findall(r'narrow[^.]{0,40}staged',t,re.I));print({'subjects':subj,'gate_scope_subjects':scope,'control_admission_gate_not_counted':scope==0 and 'admission gate' in t.lower()})"
```

- At base: `{'subjects': 5, 'gate_scope_subjects': 0, 'control_admission_gate_not_counted': True}`
  (re-run at this base before any edit; matches the value at emission).
- Delivered: `{'subjects': 6, 'gate_scope_subjects': 2, 'control_admission_gate_not_counted': False}`

`control_admission_gate_not_counted` is `False` **by construction**: the control cell is written
`scope == 0 and 'admission gate' in t.lower()`, so it can only read `True` while the subject does not
exist. Once it exists the control is no longer meaningful, exactly as the card's "Reading at guide
time" section anticipated; the subject count and the new lens's own tests carry the evidence from
here on.

### 2. Required parts are load-bearing — mutations applied to the live file, measured, restored

Protocol per mutation: apply to `references/tests-review-areas.md` on disk, run
`python3 -m unittest tests.test_tests_review_contract -v`, record the reddened set by name, restore
from a byte snapshot, re-check sha256. Original sha256
`ecd983574fb25128665535f3b6985995b329949d5b675d349bbf281d3bde41c7`; every restore reported
`identical=True`. **Zero skips in every run** — no mutation was absorbed as a `SkipTest`.

| Mutation | Reddened set (measured) | Skips | Restored identical |
|---|---|---|---|
| derivation sentence -> `**Read the gates.**` | `test_removing_the_derivation_is_caught`, `test_the_gate_scope_subject_is_complete` | 0 | yes |
| `**unnarrowed set**: every` -> `**gate set**: every` | `test_removing_the_unnarrowed_set_output_is_caught`, `test_the_gate_scope_subject_is_complete` | 0 | yes |
| scope refusal -> `**a recommended narrowing mechanism**` | `test_removing_the_no_mechanism_refusal_is_caught`, `test_the_gate_scope_subject_is_complete` | 0 | yes |
| hand-written-list refusal -> `**Write the module each gate runs into a list here.**` | `test_a_hand_written_module_list_as_the_reading_is_caught`, `test_the_gate_scope_subject_is_complete` | 0 | yes |
| deletion-remedy refusal -> `**may propose deleting a test**` | `test_allowing_a_deletion_remedy_is_caught`, `test_the_gate_scope_subject_is_complete` | 0 | yes |

Each run: `Ran 70 tests`, `FAILED (failures=2)`, exit 1. The table was re-measured after the
`ruff format` pass, so it describes the delivered tree, not a pre-format one.

`tests-review/SKILL.md`, same protocol (original sha256
`8306431cd1949f5e1b783c45f128ec8ff160170fe1ddc69679361ea49fe7002f`, 13,237 B):

| Mutation | Reddened set | Skips | Restored identical |
|---|---|---|---|
| `the six subjects` -> `the five subjects` | `test_the_skill_counts_six_subjects_and_gives_the_new_one_a_verdict` | 0 | yes |
| `\| 6 \| Gate scope \|` -> `\| 6 \| Gate depth \|` | `test_the_skill_counts_six_subjects_and_gives_the_new_one_a_verdict` | 0 | yes |

Each run: `Ran 70 tests`, `FAILED (failures=1)`, exit 1.

### 3. No repository-specific identifier as a requirement

Scoped grep over the subject-6 section returns `[]` (see above). Asserted live by
`test_the_subject_imports_no_identifier_of_this_repository`.

### 4. Skill payload and frontmatter

- `python3 tools/skill_payload_budget.py` -> exit 0; `tests-review 13237 B ok` against the
  **37,000 B** target (`TARGET_BYTES` at this base; the guide's DoD names the same figure), no
  exemption. 13,124 B at base, so +113 B.
- `test_the_frontmatter_claims_no_area_count` and
  `test_the_skill_payload_is_under_target_with_no_exemption` both green in the module run.

### 5. Frontmatter `description:` byte-identical

`git diff -U0 tests-review/SKILL.md` shows exactly two changed lines, neither in the frontmatter:
the `six subjects` sentence and the added verdict row. `tests/fixtures/skill-behaviour/routing-briefs.json`
is therefore unchanged and needs no re-derivation.

### 6. `context-budget.json` unchanged, and why

Derived on the delivered tree, not asserted from the guide's prose:

```
invocation_bytes('tests-review')      = 72,216 B   (68,587 B at base, +3,629 B)
review family measured_max_bytes      = 145,643 B  (redo-code-review)
review family ceiling_bytes           = 214,000 B
```

`tests-review` is not the family maximum and cannot become it with this card's +3,629 B, so
`measured_max_bytes` does not move. `mandated_delivery_round`'s chain (`impl-guide`, `start-impl`,
`impl-verify`, `outcome-review`) reads neither file this card edits, so that figure does not move
either. `git diff --stat` lists exactly three files; no fixture is among them.
`tests.test_skill_behaviour` is green (`Ran 261 tests`, `OK`), which is the reader that would have
caught a stale fixture.

### 7. Gates

| Gate | Result |
|---|---|
| `python3 -m unittest tests.test_tests_review_contract` | `Ran 70 tests` `OK` (was 57) |
| `python3 -m unittest tests.test_skill_behaviour` | `Ran 261 tests` `OK` |
| `python3 -m unittest tests.test_foreign_repo_gate` | `Ran 39 tests` `OK` — run because it lifts the fenced report template out of `tests-review/SKILL.md` at read time, and this card edits that fenced block |
| `python3 tools/skill_payload_budget.py` | exit 0 |
| `python3 -m ruff format --check .` (scoped to the edited module, then reformatted) | clean after `ruff format` |
| `python3 -m ruff check tests/test_tests_review_contract.py` | `All checks passed!` |
| `python3 -m mypy` | `Success: no issues found in 17 source files` |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (973 findings, 933 cards, 155 open); 852 artifacts in scope, 852 Git-visible, 0 changed since the base` |

The whole suite and the four coverage floors were deliberately not run — wave 4 owns the integrated
verdict.

## Edge cases the card named

- **No declared gates** -> `N/A` with the command that found none, spelled the way the file's third
  refusal requires. Guarded by `test_dropping_the_no_declared_gates_branch_is_caught`.
- **Gates that run a whole suite by design** -> unnarrowed set empty plus a stated reason, a result
  and not a finding. Guarded by `test_dropping_the_whole_suite_by_design_branch_is_caught`.
- **Areas file keeps its unsuffixed name** — untouched; `test_the_areas_file_is_one_unsuffixed_file`
  green.
- **`tier` vocabulary** — the new subject says `lane`/`gate` only. `lane_vocabulary_defects()` over
  the delivered file returns `[]`, asserted by `test_the_new_subject_mints_no_third_meaning_for_tier`.

## Deviations

None. Scope stayed inside the card's three declared files.

## No timing claim

No wall-clock figure in this note is offered as evidence of anything. Module run times on this host
are contention, per the guide's own Handoff note.
