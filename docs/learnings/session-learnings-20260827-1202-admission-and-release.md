# Session learnings — admission launch precondition and the 12.0.0 release

**Generated:** 2026-08-27 12:02:40 CEST
**Toolkit version:** 12.0.0
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** argument (`--skills-root /Users/botmateusz/workspaces/claude/claude-skills`)

Target and toolkit coincide on this invocation. The root was still resolved from the supplied
argument and validated against `version.txt`, `references/finding_guard.py` and `docs/learnings/`;
it was not inferred from the target checkout.

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| target repository | `/Users/botmateusz/workspaces/claude/claude-skills` | n/a | bounded `git log`, `git ls-files`, `git diff --name-only`, `git rev-list --count`, `git grep -l` | readable, bounded commands only |
| transcript | not supplied | 0 | no `--transcript` argument on this invocation | absent |
| workflow journal | not supplied | 0 | no `--workflow-journal` argument on this invocation | absent |
| gate log | not supplied | 0 | no `--gate-log` argument on this invocation | absent |
| live environment | process environment of this invocation | n/a | `python3 -c "import os;p=os.environ.get('PYTHONPATH','');print(len([x for x in p.split(':') if x]))"` | readable; environment, not repository |

Three evidence classes were not supplied. Every claim below is therefore bounded to committed
repository state plus one labelled environment reading. No claim is made about turn counts, token
cost, wall clock, retries, or anything else that only a transcript or journal could establish.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `git ls-files 'docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-*' &#124; wc -l` and the same for `-verify-report-*` | impl-reports 3, verify-reports 3 | One four-card guide carried three implementation reports and three verification reports. Each verification re-runs the whole documented gate block; the `…-1231` report alone records 11 asserted gate readings (`grep -c 'exit 0\&#124;→ \*\*0\*\*\&#124;Ran 1730\&#124;Ran 1736'` = 11). |
| stale dispatch base | observed | `git rev-list --count 9e690fb..fa06a1f` then `git diff --name-only fa06a1f f6b8329 -- ':!docs/' &#124; wc -l` | 1 intervening commit; 0 non-doc files changed by the round it forced | The blocked verification's own commit `fa06a1f` landed after writer head `9e690fb`, so the next admission could not satisfy `final_head == admitted HEAD`. The repair round `f6b8329` that restored it changed **0** non-doc files and **1** file total — its own implementation report. |
| repeated research | observed | `git grep -l -F 'Luna at its strongest accepted effort' -- 'docs/**' references/ &#124; wc -l` and `git grep -l -F '01a03abd' -- 'docs/**' &#124; wc -l` | 6 artifacts; 3 artifacts | The Codex standard-tier effort resolution was re-derived across 6 committed artifacts and the writer-session identity across 3, by different actors at different checkpoints. |
| serialization | observed | `git ls-files 'docs/audits/outcome-review-code-review-report-v15-2026082*'` with `git log --format=%h --diff-filter=A` per file | 2 reports, 2 distinct commits (`e8f4d2b`, `cf7f036`), each reconciling the same 10-row source finding list | The two v15 outcome reviews ran one after the other rather than in parallel. |
| knowledge in prompts instead of skills | observed | `git log --reverse -S'Launch the fresh verifier' -- references/runtime-execution.md` and `git log --reverse -S'freshly launched sub-agent' -- impl-verify/SKILL.md`, then `git rev-list --count 22d41f0..55204f9` | rule present from `22d41f0` (2026-08-23); reached the skill at `55204f9` (2026-08-26); **67** commits apart | For 67 commits a load-bearing admission requirement lived only in the reference file. In that window exactly **1** blocked verification report was emitted (`git ls-files 'docs/impl-guides/*verify-report-*' &#124; xargs grep -l 'pre-admission-blocked-v1' &#124; wc -l` = 1). |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Three verification rounds over one four-card guide | verification | `git log --format='%h %ad %s' --reverse --diff-filter=A -- 'docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-*report-*'` | 6 | Each ran after the result commit changed, by a different actor, and each could falsify its predecessor. One did: `IMPL-3` moved `partial` → `verified` between the `…-1231` and `…-1905` reports. Repeating a gate that exposes a changed outcome is not waste. |
| The Codex standard-tier effort restated across artifacts | verification | `git grep -l -F 'Luna at its strongest accepted effort' -- 'docs/**' references/ &#124; wc -l` | 6 | Independent evidence paths and independent consumers: the calibration cell, an operator finding, a guide card, two implementation reports and a verification. Two of the re-derivations corrected a wrong value rather than restating a right one. |
| The writer-session identity re-derived per admission | verification | `git grep -l -F '01a03abd' -- 'docs/**' &#124; wc -l` | 3 | Role separation requires each protected verifier to establish the writer set from its own harness records. Recorded evidence shows a supplied hint being rejected on measurement, which is the falsification case the rule exists for. |
| The two v15 outcome reviews serialized rather than parallelized | verification | `git ls-files 'docs/audits/outcome-review-code-review-report-v15-2026082*'` + per-file `git log --diff-filter=A` | 2 reports / 2 commits | Each commit moves HEAD, and admission requires every writer row's `final_head` to equal the admitted HEAD. Parallel runs could not both satisfy it. Serialization was required by the contract, not idle waiting. |
| A delivery round whose only product was its own report | duplication | `git diff --name-only fa06a1f f6b8329 -- ':!docs/' &#124; wc -l` then `git diff --name-only fa06a1f f6b8329 &#124; wc -l` | 0 and 1 | Same question, same code, same consumer. The round existed only because a verification artifact's commit had taken the head position an implementation writer needed. Nothing was challenged and no new decision was gated. |
| An admission requirement stated only where the reader does not look | duplication | `git rev-list --count 22d41f0..55204f9` | 67 | The rule was unchanged across those commits, its consumer unchanged, and the reader's evidence path — `impl-verify/SKILL.md` — never carried it. Restating it by hand in a dispatch supplied nothing the contract had not already fixed. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | admission requirement absent from a skill that mandates admission | `outcome-review/SKILL.md` | `for f in */SKILL.md; do grep -q 'Protected independent admission' "$f" && echo "$f $(grep -ci launch "$f")"; done` | `impl-verify` 4, `redo-code-review` 4, `outcome-review` **0** | duplication | State the launched-sub-agent requirement in `outcome-review/SKILL.md`'s admission paragraph, as `impl-verify` now does. The defect `OP-01` repaired is still present in one sibling skill. | launch-requiring wording in the admission paragraph of every skill that mandates admission | `for f in */SKILL.md; do grep -q 'Protected independent admission' "$f" && echo "$f $(grep -ci launch "$f")"; done` | `outcome-review/SKILL.md` reads 0 |
| Entry 2 | the harness `PYTHONPATH` shadows a project venv | `CLAUDE.md`, `AGENTS.md`, `README.md`, `references/` | `git grep -l 'skills-runtime' -- . &#124; wc -l` and `python3 -c "import os;print(len([x for x in os.environ.get('PYTHONPATH','').split(':') if x]))"` | 2 files, both immutable lifecycle reports; 1 PYTHONPATH entry live | duplication | Record in a durable instruction that `PYTHONPATH` may precede a project venv on `sys.path`, so `python3 -m ruff`/`-m coverage` can run a different toolchain than the one installed, and that a pinned-toolchain gate run needs `unset PYTHONPATH`. | a durable instruction file naming the shadowing | `git grep -l 'skills-runtime' -- CLAUDE.md AGENTS.md README.md references/ &#124; wc -l` | 0 |
| Entry 3 | emitted expected-effect rows that cannot discriminate | `docs/audits/code-review-report-v15.md`, `docs/audits/operator-findings-20260826-1305-admission-and-effort.md` | `sed -n '/^## Expected effects/,/^## /p' <report> &#124; grep -c '^&#124; \`docs/'` per report, then `git grep -h '^&#124; \`docs/audits/.*\` &#124; C &#124;' -- 'docs/audits/outcome-review-*2026082[67]*' &#124; wc -l` | 15 rows emitted; **2** classified class C (`#CR-05`, `#OP-05`) | duplication | Require an author-side discrimination control before an expected-effect row is committed: run the `Read how` cell and prove it can return a value other than the recorded one. Both class-C rows were authored in one session and caught only at outcome review, one round later. | class C verdicts against expected-effect rows of this corpus | `git grep -h '^&#124; \`docs/audits/.*\` &#124; C &#124;' -- 'docs/audits/outcome-review-*' &#124; wc -l` | 2 |

## Empty lenses

- None. All five lenses produced an observed result against the supplied evidence.
