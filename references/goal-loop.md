# Goal Loop — `/goal` handoff package

Single source of truth for **impl-guide goal mode** (`--goal`). When goal mode runs, impl-guide produces a package you hand to Claude Code's built-in `/goal` command so it drives the implement → verify → re-plan loop autonomously until a verifiable end state.

For a delivery package that carries selective repair, cumulative verification, multiple effect sources,
or an outcome queue, read `references/prototype-delivery-phase-machine.md`; this file keeps the
goal-specific handoff shape while that reference owns the delivery transitions.

`/goal` IS the orchestrator. The toolkit only generates its input — there is no orchestrator skill.

## How `/goal` consumes the package (binding constraints)

These come from the `/goal` contract and they shape every template below:

- `/goal <condition>` takes a natural-language condition (**≤ 4000 chars**). The condition **is the directive** — setting it starts a turn immediately, no separate prompt.
- After each turn a small fast model (Haiku by default) checks the condition **from the transcript only** — it does **not** run commands or read files.
- A "no" verdict starts another turn, passing the reason as guidance. A "yes" clears the goal.
- The loop is bounded **inside the condition** (e.g. "or stop after N iterations").

Two consequences are baked into the templates:

1. **Every loop turn MUST surface its metrics into the reply** — iteration number, impl-verify completion %, open findings (crit/med/low), weighted open count, and the business-criteria pass/fail table. The evaluator is blind to anything not printed in the conversation.
2. **Guardrails are encoded as "condition met = success OR provably stuck"** — because `/goal` is binary (met / keep going). Without the stuck-branch the loop runs to the iteration cap on every plateau. The stop branch makes Claude print a `BLOCKED` summary and the evaluator returns "yes", ending the loop cleanly.

## The verifiable-condition requirement (MUST, do this first)

`/goal` lives or dies on a checkable end state. Before emitting anything, confirm the goal has one.

- **Good** (checkable from transcript): "the password-reset flow works end-to-end: a user requests reset, receives a link, sets a new password, and logs in — demonstrated by running the app", "every call site compiles and `npm test` exits 0".
- **Bad** (no checkable end): "improve the chat UX", "make the code cleaner", "polish the dashboard". When is that *done*?

If the goal is loose (work is fine to describe loosely — the **success criterion** is what must be concrete), **ask the user 1–2 questions to pin down acceptance criteria** before generating the condition. Do not invent a fake end state and do not emit a condition the evaluator can never confirm.

## Outputs (two files + one string)

1. **The first impl-guide** — normal impl-guide output (cards, workstreams, execution plan). This file **churns**: each loop iteration regenerates it from the latest verify-report.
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
1. `/start-impl` on the current guide.
2. `/impl-verify` — record completion %, open findings (crit/med/low).
3. **Business-verify** — check every BC above (run the app if runnable; otherwise a
   behavioral check via integration/inspection). Print a BC pass/fail table.
4. If open findings or unmet BC remain → `/impl-guide` (normal mode) on the latest
   `*-verify-report-*.md` to generate the next iteration's cards. Then continue.

## Surface every turn (so the evaluator can judge)
- Iteration number.
- impl-verify dashboard: completion %, findings crit/med/low.
- Weighted open findings = `3*crit + 2*med + 1*low`.
- BC pass/fail table.
- Test count (must not drop vs previous iteration).

## Guardrails
- Max iterations: {N} (default 5).
- Stall: stop if weighted open findings did not strictly decrease for {K} consecutive iterations (default 2).
- Regression: a previously-passing test now failing, or a new critical finding introduced this iteration → stop.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.

## Iteration ledger (Claude appends one row per turn)
| Iter | Cards ✅/❌ | Completion | Open crit/med/low | Weighted | BC met | Regressions | Decision |
|------|-----------|------------|-------------------|----------|--------|-------------|----------|
```

## Condition-string template

Fill the placeholders, keep it under 4000 chars, display in a fenced block so the user can copy it
verbatim. The condition string is Polish operator-facing output under
`references/polish-output-profile.md`: idiomatic Polish prose around verbatim machine tokens
(commands, paths, IDs, field names, exact states).

```text
Prowadź pętlę implementacyjną z {GOAL-DOC PATH}. Każda tura = jedna iteracja:
/start-impl na bieżącym przewodniku implementacyjnym, potem /impl-verify, potem
zweryfikuj kryteria biznesowe {BC-1..BC-n} z tego goal-doc (uruchom aplikację
jeśli się da, inaczej sprawdź behawioralnie). Wypisz w odpowiedzi: numer iteracji,
podsumowanie /impl-verify (completion %, ustalenia crit/med/low), ważoną liczbę
otwartych ustaleń (3*crit+2*med+low), tabelę pass/fail dla BC oraz liczbę testów.
Jeśli zostają otwarte ustalenia lub niespełnione BC — odpal /impl-guide (tryb
normalny) na najnowszym *-verify-report-*.md, by wygenerować karty następnej
iteracji, i kontynuuj. Nigdy nie usuwaj ani nie osłabiaj testów; liczba testów
nie może spaść między iteracjami. WARUNEK SPEŁNIONY gdy ALBO (sukces)
completion=100% z 0 ustaleń krytycznych ORAZ wszystkie {BC-1..BC-n} zielone jak
wyżej, ALBO (stop) minęło {N} iteracji, lub ważona liczba ustaleń nie spadła
przez {K} iteracje z rzędu, lub /start-impl wdrożył 0 kart — w przypadku stop
wypisz podsumowanie BLOCKED z tym, co nierozwiązane.
```

The success branch and every stop branch are all "condition met" — that is what makes `/goal` terminate instead of looping forever on a plateau.

## Guardrail defaults — rationale (challenge these per project)

- **Max iterations = 5:** a well-scoped goal converges in 2–3; 5 gives a buffer. Beyond that the goal is mis-scoped and needs human re-scoping, not more grinding. Configurable.
- **Stall window = 2:** one non-improving iteration is noise (a hard finding split into two); two in a row is a real plateau. Waiting for 3 burns a whole extra expensive iteration to confirm what 2 already shows. Configurable.
- **Success at completion = 100% + 0 critical** (not "≥ 95%"): the goal-level BC are the real gate, so we can demand full per-card completion here without the thrashing risk that a code-only loop would have. Drop to a threshold only if the user asks.
- **No test-count drop / no test weakening:** the loop's main failure mode is reward-hacking the verifier (deleting or softening tests to raise completion). Business-verify against real app behavior plus this integrity rule are the defenses.

## Business-verify (the BC step) — not a separate skill

It is an inline playbook step, not a new command:
- **Runnable app** → run it and exercise each BC end-to-end (this is the reward-hacking-resistant path; unit tests can't fake it).
- **Library / CLI / no UI** → behavioral check via integration tests or code inspection against each BC.
- Always print a **BC pass/fail table** into the reply so the evaluator can read it.
