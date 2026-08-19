# Operator findings — a card point that cannot produce a red test, and the three skills that never ask for one

**Generated:** 2026-08-19 20:09:00
**Source:** operator report of 2026-08-19, carrying a measurement from a second repository
(`discinventoryz`) where four consecutive verification rounds of one cycle found the same defect:
`Edge cases` and `Test scenarios` card points executed as commentary rather than contract, with the
implementation quoting the point and adding an assertion that could not fail. Re-measured here
against this repository's current tree before anything was carded.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Route:** `direct-change` (reference-free change to a standard delivery entry)

## How this was measured

The operator's report named line numbers from an older revision. This round rewrote all three
subject files, so every claim was re-derived against `0bcdcac` rather than trusted; each finding
below names the command that produced it and the literal value it returned. Nothing was executed
that mutates state.

The reported cause and the reported cure are both accepted as evidence from the other repository and
are labelled as such — this report re-measures only whether the *defect surface* still exists here.
It does, in all four places, and one of them is measurably worse than reported.

## Research evidence

| Evidence ID | Kind | Exact source | Reading | Status | Supports |
|---|---|---|---|---|---|
| E-01 | local | `impl-guide/SKILL.md` card template, `#### Edge cases` / `#### Test scenarios` | the two placeholders read `- [What happens when...]` and `- **Unit:** [inputs, expected outputs]`; a scan of every bullet in that region for a falsifiability word returns `[]` | observed | `OP-01` |
| E-02 | local | `start-impl/SKILL.md`, `## HOW TO IMPLEMENT A CARD` through `## PROGRESS TRACKING` | `redden` occurs **1** time in the whole mandatory card procedure, inside step 9's revert-probe paragraph, which applies only "where a DoD names a revert probe" | observed | `OP-02` |
| E-03 | local | `grep -c '#### Revert probe'` over the three live guides | `0`, `0`, `0` against 24, 29 and 19 cards | observed | `OP-02` |
| E-04 | local | `grep -oi 'revert probe'` over the same three guides | **10** in `delivery-chain-live-…-1109.md` (24 cards), **1** in `…-1526.md` (29 cards, and that one is prose about the concept), **0** in `session-learnings-…-1620.md` (19 cards) | observed | `OP-02` |
| E-05 | local | the two rounds' implementation reports | the round whose planner wrote probes by hand produced **28** measured probes; the round whose planner did not produced **0** | observed | `OP-02` |
| E-06 | local | `impl-verify/SKILL.md`, `#### 2c. Tests` | all four bullets are existence or pass checks: "Do the tests … exist", "Do they cover unit / integration / e2e as specified", "Do the tests PASS", "Are the edge cases … covered by tests" | observed | `OP-03` |
| E-07 | local | `CLAUDE.md` `## Quality gates`, the four `coverage report --include=` lines | every floor is scoped to a source path (`references/finding_guard.py`, `tools/*`, `references/scratch_workspace.py`, `references/review-cycle-phase-contract.py`); **0** include a test path | observed | `OP-04` |
| E-08 | local | `grep -rlE 'run if possible\|`npm test`\|`pytest`' */SKILL.md` | `impl-verify/SKILL.md`, `learn-project/SKILL.md` suggest a bare test command | observed | `OP-05` |
| E-09 | local | sweep of `*/SKILL.md` and `references/*.md` for a rule about reading test output from a file rather than a live pipe | `0` (one apparent hit is `brain-memory`'s vault person-profile redirects, an unrelated sense of the word) | observed | `OP-05` |
| E-10 | local | sweep of `*/SKILL.md`, `references/*.md` and `tools/probe_runner.py` for a warning that batched mutations can mask one another | `0` | observed | `OP-06` |
| E-11 | remote | operator report, `discinventoryz`, last cycle of 57 measured mutations | one assertion passed under the mutation it exists to catch in a full parallel run and failed when run alone (a 100 ms sleep race); one proved unfalsifiable by any single change (two independent mechanisms held it); one guard was dead code reachable by no input. None was found by review; all three were found by measurement | reported | `OP-02`, `OP-03` |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-02 | ❌ crit. | start-impl — the mandatory card procedure | **Falsifiability is opt-in per card, and the measurement shows it is simply not taken.** `redden` occurs once in the entire mandatory card procedure (`E-02`), inside a step that fires only "where a DoD names a revert probe". Whether it fires is therefore a property of the planner, not of the procedure — and the three live guides settle what that means in practice: the round-6 planner wrote the words into ten card bodies by hand and that round produced **28 measured probes**; the very next guide, 29 cards from the same toolkit in the same week, carries **one prose mention and zero specified probes**, and produced none (`E-03`, `E-04`, `E-05`). The rule the other repository measured as the thing that broke a four-round streak survives here only as long as each planner happens to retype it. The implementation is left free to satisfy a card point with an assertion nothing can redden, and nothing in the procedure asks it to prove otherwise. | Make the card walk mandatory and make it a measurement, not a prediction. For every bullet of both card lists, the implementation states the test name, the exact product change that reddens it, **and the result of actually applying that change** — the third element is what separates this from a checklist. A bullet whose falsifying change cannot be named goes to `## Deviations from plan`, never into a coverage claim. The requirement must fail visibly: a missing row, an unexecuted measurement, or a bullet with no named mutation must each be readable from the report by a third party, or this rule reproduces one level up the defect it exists to end. |
| OP-01 | ❌ crit. | impl-guide — the card template | **The template asks for a circumstance and gets one; a circumstance cannot fail.** `#### Edge cases` prompts `- [What happens when...]` and `#### Test scenarios` prompts `- **Unit:** [inputs, expected outputs]`; no bullet in that region names a claim, an expected outcome or anything that could be contradicted (`E-01`). "What happens when the list is empty" is a circumstance. "An empty list renders a sentence instead of blank space" is a claim, and a test can die on it. This is where the defect is minted: every downstream skill inherits a point that was never required to be falsifiable, and both the implementation and the verification are then asked to be more rigorous than the artifact they are given. | Require each bullet of both lists to state an observable claim rather than a situation. The planner does not yet know the code and therefore cannot name the falsifying change — but the planner can, and must, write the point so that someone later can. A point from which no red test can be constructed is a defect of the plan, not of the implementation, and should be named as such in the same breath, so the obligation has an owner. |
| OP-03 | ❌ crit. | impl-verify — section 2c | **Verification asks whether a test exists, which is the control that already failed four times.** All four bullets of `#### 2c. Tests` check presence or a passing run (`E-06`). A test that exists, passes, and cannot fail satisfies every one of them — which is precisely the shape the other repository watched flow past four consecutive verification rounds (`E-11`). Existence checked one round later is still existence checked. | 2c stops asking whether a test exists and starts asking whether it can fail: the verification samples assertions itself, applies a mutation, checks that the sampled tests redden, and restores the tree. The sampling, the mutation and the restoration all have to be recorded, because an unrecorded sample is indistinguishable from a skipped one. The mechanism already exists in this toolkit as the managed revert probe; what is missing is that verification is never required to run one. |
| OP-04 | ⚠️ med. | quality gates — what a green ratchet does not prove | **A coverage floor scoped to source directories cannot see a dead assertion in a test body, so a green gate is not evidence that a test checks anything.** All four floors are `--include=` on a source path and none includes a test path (`E-07`). The other repository reports this as the reason the defect flowed four rounds beside a ratchet reading 100% (`E-11`). The same blind spot is live here by construction — it is not a misconfiguration to repair, it is a property of what coverage measures, and the harm comes from reading the green as a stronger claim than it makes. | Record it where the claim is made rather than changing the floors: coverage answers "was this line executed", never "would anything notice if it stopped working". State it beside the gate block so a reader stops treating a green ratchet as evidence of a live assertion, and let the card-walk and the verification sample carry the evidence the ratchet cannot. |
| OP-05 | ⚠️ med. | test-command guidance — reading results from a live pipe | **Two skills suggest a bare test command and none says how to read its output safely.** `impl-verify` and `learn-project` suggest running the suite (`E-08`), and no skill or reference states the rule (`E-09`). Reading a build's results from a live pipe interleaves stdout and splits result lines mid-token, so a `grep` for a failure marker reports a clean run that in fact failed — the operator's report records exactly this producing a false negative **on a falsifiability probe**, which is the worst possible place for it: it makes a dead assertion look alive. | Wherever a skill suggests a test command, say to redirect output to a file and then read the exit code and the failure block from that file, never to grep a live pipe. Small, and it belongs next to the suggestion rather than in a general note, because the failure only happens to someone following the suggestion. |
| OP-06 | 💡 low | revert probes — mutations that mask one another | **Nothing warns that two mutations in one batch can hit the same test.** The sweep returns `0` (`E-10`), while `tools/probe_runner.py` runs specs in batches by design. The operator's report records a cycle where two mutations in one batch reddened the same test and only an isolated run settled which of them was doing the work — so a batch can report a confident verdict about the wrong mutation. | State the selection rule where probes are specified: mutations batched together must target disjoint assertions, and an ambiguous attribution is resolved by re-running the mutation alone, not by reasoning about which one "must" have caused it. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-02` | occurrences of a falsifiability obligation inside `start-impl`'s mandatory card procedure | `python3 -c "import re,pathlib; t=pathlib.Path('start-impl/SKILL.md').read_text(); s=t.split('## HOW TO IMPLEMENT A CARD')[1].split('## PROGRESS TRACKING')[0]; print(len(re.findall(r'redden', s, re.I)))"` | `1` |
| `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-01` | bullets in the card template's two list regions that name a falsifiable claim rather than a situation | `python3 -c "import re,pathlib; t=pathlib.Path('impl-guide/SKILL.md').read_text(); s=t.split('#### Edge cases')[1].split('#### Dependencies')[0]; print([b for b in s.splitlines() if b.startswith('- ') and re.search(r'falsif&#124;redden&#124;fail&#124;claim', b, re.I)])"` | `[]` |
| `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-03` | the bullets `impl-verify`'s section 2c actually asks | `python3 -c "import pathlib; t=pathlib.Path('impl-verify/SKILL.md').read_text(); s=t.split('#### 2c. Tests')[1].split('#### 2d.')[0]; print([b for b in s.splitlines() if b.startswith('- ')])"` | four bullets, every one an existence or pass check, none asking whether a test can fail |
| `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-04` | whether the documented gate block states what a source-scoped coverage floor cannot see | `python3 -c "import re,pathlib; t=pathlib.Path('CLAUDE.md').read_text(); s=t.split('## Quality gates')[1].split('## Gotchas')[0]; print(bool(re.search(r'dead assertion&#124;test bod&#124;does not (see&#124;prove)', s, re.I)))"` | `False` |
| `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-05` | skills that suggest a test command and also state how to read its output safely | `python3 -c "import pathlib,glob,re; sug=[f for f in glob.glob('*/SKILL.md') if re.search(r'run if possible&#124;\`npm test\`&#124;\`pytest\`', pathlib.Path(f).read_text())]; print([f for f in sug if re.search(r'live pipe&#124;redirect .{0,30}file', pathlib.Path(f).read_text(), re.I)])"` | `[]` against two suggesting skills |
| `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-06` | files stating that batched mutations must target disjoint assertions | `grep -rliE 'disjoint assertion&#124;mask (each other&#124;one another)' */SKILL.md references/*.md tools/probe_runner.py &#124; wc -l` | `0` |

## Boundary

This report re-measures a defect surface; it does not re-measure the other repository's cycle, whose
three named cases (`E-11`) are carried as reported evidence and labelled `remote`. Nothing here is
implemented.

`OP-01`, `OP-02` and `OP-03` land in `impl-guide/SKILL.md`, `start-impl/SKILL.md` and
`impl-verify/SKILL.md` — the three files a delivery in flight has just rewritten, and three of the
four closest to the per-file payload target. The operator's own constraint applies to the repair and
is recorded here so a planner cannot lose it: **the rule against assertions that cannot fail must
not itself be a rule that cannot fail.** A checklist item to tick reproduces the defect one level
up. Every obligation these three findings add owes a visible failure mode — a missing row, an
unexecuted measurement, a bullet with no named mutation — that a third party can see was skipped.

## Handoff
- Source: `operator report of 2026-08-19 carrying a measurement from the discinventoryz repository`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`, `OP-06`
- State: `reviewed`
- Evidence: `0bcdcac`; every claim re-derived against the current tree after this round rewrote all three subject files, because the report's own line numbers were stale; `grep -oi 'revert probe'` over the three live guides → `10` / `1` / `0` against `24` / `29` / `19` cards, and `0` specified probes in all three; `redden` inside `start-impl`'s mandatory card procedure → `1`; the four `2c` bullets read back verbatim; `0` coverage floors include a test path
- Next: `/impl-guide docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md medium`
