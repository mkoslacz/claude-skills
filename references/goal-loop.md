# Goal Loop — `/goal` handoff package

Single source of truth for **impl-guide goal mode** (`--goal`). When goal mode runs, impl-guide produces a package you hand to Claude Code's built-in `/goal` command so it drives the implement → verify → re-plan loop autonomously until a verifiable end state.

For a delivery package that carries selective repair, cumulative verification, multiple effect sources,
or an outcome queue, **MUST** read and dispatch to `references/prototype-delivery-phase-machine.md`.
This file keeps the goal-specific handoff shape while that reference owns transitions, the active
bootstrap invocation, the complete per-phase printout, and the immutable blocked ledger. Carry those
requirements into the Goal condition without summarizing fields away. A binary evaluator ending on
the blocked branch stops execution; it never changes the delivery state to success.

`/goal` IS the orchestrator. The toolkit only generates its input — there is no orchestrator skill.

## How `/goal` consumes the package (binding constraints)

These come from the `/goal` contract and they shape every template below:

- `/goal <condition>` takes a natural-language condition (**≤ 4000 chars**). The condition **is the directive** — setting it starts a turn immediately, no separate prompt.
- After each turn a small fast model (Haiku by default) checks the condition **from the transcript only** — it does **not** run commands or read files.
- A "no" verdict starts another turn, passing the reason as guidance. A "yes" clears the goal.
- The loop is bounded **inside the condition** (e.g. "or stop after N iterations").

Two consequences are baked into the templates:

1. **Every loop turn MUST surface the complete phase snapshot and BC table into the reply.** The
   evaluator is blind to anything not printed in the conversation.
2. **Guardrails are encoded as "condition met = success OR provably stuck"** — because `/goal` is binary (met / keep going). Without the stuck-branch the loop runs to the iteration cap on every plateau. The stop branch makes Claude print a `BLOCKED` summary and the evaluator returns "yes", ending the loop cleanly.

## The verifiable-condition requirement (MUST, do this first)

`/goal` lives or dies on a checkable end state. Before emitting anything, confirm the goal has one.

- **Good** (checkable from transcript): "the password-reset flow works end-to-end: a user requests reset, receives a link, sets a new password, and logs in — demonstrated by running the app", "every call site compiles and `npm test` exits 0".
- **Bad** (no checkable end): "improve the chat UX", "make the code cleaner", "polish the dashboard". When is that *done*?

If the goal is loose (work is fine to describe loosely — the **success criterion** is what must be concrete), **ask the user 1–2 questions to pin down acceptance criteria** before generating the condition. Do not invent a fake end state and do not emit a condition the evaluator can never confirm.

## Outputs (two files + one string)

1. **The first impl-guide** — normal impl-guide output. A dirty planned card stays on that guide;
   only a newly emitted target finding is re-planned from its exact report into a new guide.
2. **The stable goal-doc** — `docs/impl-guides/{report-or-goal-name}-goal.md`. Persists across all iterations; the condition points at it. Holds the acceptance criteria, playbook, and guardrails. Template below.
3. **The paste-ready condition string** — display in chat for the user to paste after `/goal`. Template below.

Goal mode runs **only on iteration 0** (when the user invokes `--goal`). Inside the loop, impl-guide runs in **normal mode** (no flag) on verify-reports — it must not re-extract criteria; they already live, immutable, in the goal-doc.

## Goal-doc template

```markdown
# Goal — {short goal name}

**Toolkit version:** {version from version.txt}
**Generated:** {YYYY-MM-DD HH:MM:SS}
**First guide:** {path to the iteration-0 impl-guide}

## Goal
{One sentence: the business outcome we are converging toward.}

## Business acceptance criteria
These are goal-level and immutable for the whole loop. They are NOT per-card DoD —
per-card DoD is verified by impl-verify; these verify the emergent outcome.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | {what a user/consumer can observably do} | {run the app and do X / run command Y / inspect Z} |
| BC-2 | ... | ... |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Outcome after clean, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and print its complete snapshot.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, using the bootstrap or gated invocation selected by the interface cards.
4. Dirty verification with no target IV repairs only its exact selection. An open target IV is first
   recorded in `O(n)` and replanned through its exact IV guide before another implementation attempt.
   Clean verification may enter outcome only with empty target OP/IV/EFF, complete global checks,
   and the supplied closing chain head.
5. Measure ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing.
6. Run **Business-verify** for every BC and print the pass/fail table before success.

## Surface every turn (so the evaluator can judge)
- The complete mandatory phase snapshot from `references/prototype-delivery-phase-machine.md`,
  including all pointers, pending implementation admission, queues, global sets, target subset, and
  entering-ref accounting.
- BC pass/fail table.
- Test count (must not drop vs previous iteration).

## Guardrails
- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The fifth may
  reach its cumulative-clean outcome; a sixth `begin_implementation_attempt` is `BLOCKED` before
  agents or an implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (printed each turn; immutable handover artifact on stop)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
```

## Condition-string template

Fill the placeholders, keep it under 4000 chars, display in a fenced block so the user can copy it
verbatim. The condition string is Polish operator-facing output under
`references/polish-output-profile.md`: idiomatic Polish prose around verbatim machine tokens
(commands, paths, IDs, field names, exact states).

```text
Prowadź dostawę z {GOAL-DOC PATH} wyłącznie według
references/prototype-delivery-phase-machine.md i wykonywalnego
references/review-cycle-phase-contract.py. W każdej turze wyznacz legalną fazę i
wypisz: entry_projection, root_sources, work_source, effect_source, outcome_pending, effect_queue,
current_effect_source, closure_guide, current_guide, pending_implementation_attempt, latest_impl_report,
verification_chain_head, repair_cards, invocation_interface_cards, target_open_refs,
globalne O(n), left(n), entered(n), target_subset, dla każdego entering ref jego
subject/cycle count/cost oraz delivery_round. Implement: przed każdym /start-impl wykonaj
begin_implementation_attempt dla exact guide/cards; tylko admitted pending attempt uruchamia agentów,
a impl-report jedynie ją akceptuje; pierwsza próba = /start-impl <guide>. Repair przed bramą najpierw otwiera i wypisuje „Verification feedback:
<exact-verify-report>”, potem używa /start-impl <guide> <repair-IDs>; po bramie używa
/start-impl <guide> <repair-IDs> <exact-verify-report>. Nie uruchamiaj verify bez
nowszego exact impl-reportu: przy bootstrap najpierw otwórz i wypisz „Implementation report under
test: <exact-path>”, potem /impl-verify <guide>; po otwarciu bramy użyj /impl-verify
<guide> <exact-impl-report>. Dirty naprawia tylko exact repair_cards, ale zawsze
uruchamia pełną regresję, quality gates i holistic audit. Otwarty target IV najpierw wpisz do O(n) i
przeplanuj przez jego exact IV guide — nie jest same-guide repair i blokuje kolejną próbę. Outcome wolno zacząć tylko
po clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates. Każdy
oryginalny root zmierz osobno w świeżej sesji przeciw temu samemu exact chain head,
potem opróżniaj effect_queue kolejno: EFF zastępuje tylko head własnej gałęzi,
achieved nic nie emituje. Sprawdź {BC-1..BC-n} i wypisz tabelę pass/fail; nie osłabiaj
testów. SUKCES wyłącznie gdy automat ma state=success: target_open_refs puste, roots
zmierzone, effect_queue pusta, latest outcome każdej gałęzi nie emituje EFF, global
gates i wszystkie BC zielone. delivery_round to wyłącznie jedna próba /start-impl→świeży niezależny
verify: pierwsza po guide, każda repair→fresh verify po dirty i pierwsza po IV/EFF guide. Outcome,
guide execution waves, workstreams, fazy ani O(n) nie zużywają rundy. Dopiero szósta preflight
begin_implementation_attempt po piątym verify, dwa kolejne globalnie puste left(n), recurrence,
scope/operator/material-decision gate, niezielony global gate albo zero
wdrożonych kart kończy state=BLOCKED z nowym immutable handoverem; BLOCKED nigdy nie
jest sukcesem, choć kończy binarną pętlę Goal.
```

The success branch and every stop branch are all "condition met" — that is what makes `/goal` terminate instead of looping forever on a plateau.

## Guardrail defaults — rationale (challenge these per project)

- **Max delivery rounds = 5:** each is one implementation → fresh-verification attempt; repair
  attempts count separately, while a clean outcome does not. Only a sixth `/start-impl` needs a new
  operator-bounded run.
- **Global-empty-left stall = 2 observations:** the executable phase contract measures identity
  movement, not a derived count.
- **Success is the phase machine's success state:** global legacy remains reported but does not block;
  any target OP/IV/EFF, pending root/effect outcome, or incomplete global gate does.
- **No test-count drop / no test weakening:** the loop's main failure mode is reward-hacking the verifier (deleting or softening tests to raise completion). Business-verify against real app behavior plus this integrity rule are the defenses.

## Business-verify (the BC step) — not a separate skill

It is an inline playbook step, not a new command:
- **Runnable app** → run it and exercise each BC end-to-end (this is the reward-hacking-resistant path; unit tests can't fake it).
- **Library / CLI / no UI** → behavioral check via integration tests or code inspection against each BC.
- Always print a **BC pass/fail table** into the reply so the evaluator can read it.
