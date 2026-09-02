*plumbrule v12.0.1*

# Operator findings — a multi-round plan is never checked against the machine that executes it

**Generated:** 2026-09-02 08:30:14 CEST
**Toolkit version:** 12.0.1
**Source:** operator question after a six-command delivery plan was refused at its first step; every defect this session produced was found only after an artifact became immutable or a round was spent, and the operator asked whether the planned work prevents that class from recurring
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader was authored from the contract text that mandates the existing preflight, run at
`46df1e9`, and proved to discriminate. It is pipe-free by construction.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | critical | `review-cycle/SKILL.md` and `start-impl/SKILL.md` preflight steps, `references/prototype-delivery-phase-machine.md`, against `references/review-cycle-phase-contract.py`'s replayability | **The phase machine admits one attempt at a time and is mandated as a per-attempt preflight, so a plan spanning several rounds is only ever tested one round in, after its earlier artifacts are committed and immutable.** Measured: **14** sites across `references/*.md`, `*/SKILL.md` and `CLAUDE.md` mandate `begin_implementation_attempt` before agents run, and **0** sites check a proposed multi-round sequence before its artifacts exist. The capability is already there and is free: `references/review-cycle-phase-contract.py` performs **0** I/O operations — no `open(`, no `os.`, no `subprocess`, no `glob` — and accepts facts rather than reading them, so a proposed sequence can be replayed in memory against it at planning time with no side effects. Nothing does. The cost was paid in full this session and is the reason this finding exists: a six-command delivery plan was authored and three guides were written and committed under it before its first command was refused with `implementation attempt belongs to another guide`. An in-memory replay afterwards reproduced that exact refusal in one script, and the same replay independently surfaced a second defect in the same plan — a card listed for repair that a verification had already marked `verified`, which `select_repair_cards` refuses. Both were knowable before a single artifact was written. This is the class above the individual defects already planned: `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md#OP-05` binds a Definition of Done to a recorded reading, `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md#OP-01` stops a card reddening the reader that would let its repair land, and `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01` stops a replan abandoning dirty cards — each removes one way for a plan to be wrong, and none of them tells an author whether **this** plan is executable before it is committed. Outcome: a plan that spans more than one admission states its intended sequence, that sequence is replayed against the phase machine before the first artifact is written, and a sequence the machine would refuse is reported as a plan defect rather than discovered a round later. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260902-0830-plan-dry-run.md#OP-01` | sites mandating the per-attempt preflight, against sites that replay a proposed multi-round sequence before its artifacts exist | `python3 -c "import glob,re;P=chr(124);d=sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md')+['CLAUDE.md']);m=re.compile(r'begin_implementation_attempt');y=re.compile(P.join([r'dry[- ]run the (?:plan'+P+r'sequence)',r'replay the (?:planned'+P+r'proposed)',r'simulate the (?:plan'+P+r'phase machine)',r'before (?:writing'+P+r'authoring) the guide[^.\n]{0,60}machine']),re.I);t=[open(f,encoding='utf-8').read() for f in d];print({'sites_mandating_the_per_attempt_preflight':sum(len(m.findall(x)) for x in t),'sites_checking_a_proposed_sequence_before_artifacts_exist':sum(len(y.findall(x)) for x in t)})"` | `{'sites_mandating_the_per_attempt_preflight': 14, 'sites_checking_a_proposed_sequence_before_artifacts_exist': 0}` |

## Handoff
- Source: `operator request` — establish whether the planned work prevents the recurring class, after every defect this session was found post-immutability
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `46df1e9` — reader run at that commit, exit `0`; discrimination proved by counting the same pattern against one added sentence, moving `0` to `1`. The module's I/O-freedom was measured directly (`0` matches for `open(`, `os.`, `subprocess`, `glob(`), which is what makes the replay cheap; the refusal that motivated this finding was reproduced in memory by an independent read and is recorded in `docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01`
- Next: `/impl-guide docs/audits/operator-findings-20260902-0830-plan-dry-run.md low`
