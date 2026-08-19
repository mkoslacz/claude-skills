# Operator findings — the observable rules live in dispatch prompts, not in the toolkit

**Generated:** 2026-08-19 11:20:00
**Source:** operator question of 2026-08-19 — "czy przypadkiem to nie powinno być zawarte w skillu?"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## What was asked, and what measuring it found

The orchestrator had been typing four prohibitions into every dispatch prompt by hand — no absolute
line range, no pinning one spelling of a call, no whole-graph count as a value, no literal `|` in a
table cell — plus a warning that a triage verdict is a measurement rather than a fact. The operator
asked whether those belong in the toolkit instead.

They do, and the gap is wider than the question assumed. Measured at HEAD:

| Rule | Where it lives today |
|---|---|
| never pin an observable to an absolute line range | `CLAUDE.md` gotchas only — **no skill, no shared reference** |
| never pin one spelling of a call where the behaviour is the subject | **nowhere** |
| never use a whole-graph count as a `Value at emission` | **nowhere** — first measured 2026-08-19 |
| a literal `|` must be written `&#124;` | `start-impl` and `impl-verify` only, and only for `## Probe results` rows |

**Thirteen skills author a `## Expected effects` table. None of them states any of the four.** Every
one of these rules was paid for by a measured failure this repository already recorded — `EFF-02` of
the 2146 review for the line range, the same round's three companion shapes for the spelling and the
proxy, and this cycle's own `\|` mismatch — and each was then re-derived from scratch, in a prompt,
by whoever happened to be orchestrating.

`CLAUDE.md` is repository memory, not skill instruction: it reaches a session that reads it, not a
skill that is invoked. That is why a rule recorded there can still be absent from the thirteen skills
that need it at the moment they write a row.

## Where it belongs, measured rather than assumed

`references/review-lifecycle.md` already owns the expected-effect contract — "the observable, how to
read it, and its value at emission". **Fifteen skills read it on their mandatory path**, including
all thirteen that author the table. One addition there reaches every author.

The `review` family carries the tightest live headroom of the four families that file reaches:
**3,337 B** against the 70,000 B ceiling, held by `extended-code-review` at 66,663 B. A compact rule
block fits without a re-floor — but it must be measured with `invocation_bytes()` at the time of the
edit, not trusted from this paragraph, which is exactly the mistake `CLAUDE.md`'s own gotcha about
this file records.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ med. | Contract / knowledge placement | Four rules about what an observable may not be — absolute line range, one spelling of a call, a whole-graph count, a literal `\|` — are stated in `CLAUDE.md` gotchas or nowhere at all, while **thirteen skills author `## Expected effects` tables and none of them states any of the four**. Each rule exists because a measured failure produced it; each is currently re-derived per dispatch by whoever orchestrates, which is how three of the four were violated in this cycle's own artifacts before being caught downstream. `references/review-lifecycle.md` owns the expected-effect contract and is read on the mandatory path of fifteen skills, so one addition there reaches every author. |
| OP-02 | 💡 low | Contract / triage | Nothing in the toolkit states that a triage or verification verdict is a **measurement with a timestamp**, not a durable fact. This cycle measured 66% decay in one backlog over two weeks and 29% in another, and the round-6 dispatch had to say so by hand. `review-cycle` owns triage and says nothing about re-confirming a verdict before carding from it. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md#OP-01` | how many of the four observable rules the shared lifecycle contract states, against the number of skills that author the table | `python3 -c "$(printf '%s\n' 'import pathlib,sys;sys.path.insert(0,".")' 'from tests.test_skill_behaviour import skill_texts' 'a=sorted(s for s,x in skill_texts().items() if "## Expected effects" in x)' 'lc=pathlib.Path("references/review-lifecycle.md").read_text(encoding="utf-8")' 'print("authors:", len(a), "rules stated:", {k: (v in lc) for k,v in {"line range":"line range","spelling":"spelling","graph count":"open findings:","escaped pipe":"&#124;"}.items()})')"` | `authors: 13 rules stated: {'line range': False, 'spelling': False, 'graph count': False, 'escaped pipe': False}` |
| `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md#OP-02` | whether `review-cycle` tells a reader that a triage verdict expires | `python3 -c "import pathlib;t=pathlib.Path('review-cycle/SKILL.md').read_text(encoding='utf-8');print('says a verdict is a timestamped measurement:', any(p in t for p in ('verdict is a measurement','re-confirm','decays','a measurement, not a fact')))"` | `says a verdict is a timestamped measurement: False` |

## Handoff
- Source: `operator question of 2026-08-19`, measured against `references/review-lifecycle.md`, the thirteen skills that author `## Expected effects`, and this session's own dispatch prompts
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `62976cb`; 13 skills author the table and the shared contract states none of the four rules; 15 skills read `references/review-lifecycle.md` on their mandatory path; the `review` family holds 3,337 B of live headroom against its 70,000 B ceiling
- Next: `/impl-guide docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md medium`

## Boundary

The addition states **what an observable may not be** and why each prohibition exists, in one place.
It must not restate the whole expected-effect contract, which that file already owns, and it must not
grow into a checklist of accepted shapes — a stale list of accepted forms silently downgrades work,
which is the reason `references/runtime-execution.md` deliberately carries no list of effort values.

Size the addition against `review`'s **live** headroom with `invocation_bytes('extended-code-review')`
at the time of the edit. Do not trust the 3,337 B figure above; `CLAUDE.md`'s own gotcha about this
file exists because a recorded rationale was trusted once and was wrong about which family binds.
