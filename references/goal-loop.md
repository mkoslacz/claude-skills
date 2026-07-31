# Goal Loop — `/goal` handoff package

Single source of truth for **impl-guide goal mode** (`--goal`). When goal mode runs, impl-guide produces a package you hand to Claude Code's built-in `/goal` command so it drives the implement → verify → re-plan loop autonomously until a verifiable end state. Every continuation is governed by `references/lineage-v4.md`: the repo-local append-only case graph, not a report name or semantic-search result, is the genealogy authority.

`/goal` IS the orchestrator. The toolkit only generates its input — there is no orchestrator skill.

## Terminal continuation boundary

After `/goal` itself reaches a terminal success or stop and this invocation has
finished its own graph and quality gates, route the finalized facts through
[`terminal-continuation.md`](terminal-continuation.md). Its generated
`goal_condition` is literal operator text rather than a provenance selector:
it may correctly say not to use `latest` or `HEAD`, contain paths, `$()` and
line breaks, and must be preserved rather than rejected as a dynamic reference.
The continuation may display that condition and write one local pointer; it does
not start another `/goal`, append a graph event, invent a source, or claim that
the goal's terminal state independently verified a case.

## How `/goal` consumes the package (binding constraints)

These come from the `/goal` contract and they shape every template below:

- `/goal <condition>` takes a natural-language condition (**≤ 4000 chars**). The condition **is the directive** — setting it starts a turn immediately, no separate prompt.
- After each turn a small fast model (Haiku by default) checks the condition **from the transcript only** — it does **not** run commands or read files.
- A "no" verdict starts another turn, passing the reason as guidance. A "yes" clears the goal.
- The loop is bounded **inside the condition** (e.g. "or stop after N iterations").
- Across a session resume (`--resume`) the lineage graph restores case and attempt state, but the evaluator still reads only the transcript and its own iteration counter can reset. A resumed turn must therefore re-print the iteration number and each active case's attempt history before any bound below can fire.

Two consequences are baked into the templates:

1. **Every loop turn MUST surface its metrics into the reply** — iteration number, impl-verify completion %, open findings (crit/med/low), weighted open count, and the business-criteria pass/fail table. The evaluator is blind to anything not printed in the conversation.
2. **Guardrails are encoded as "condition met = success OR provably stuck"** — because `/goal` is binary (met / keep going). Without the stuck-branch the loop runs to the iteration cap on every plateau. The stop branch makes Claude print a `BLOCKED` summary and the evaluator returns "yes", ending the loop cleanly.

## The verifiable-condition requirement (MUST, do this first)

`/goal` lives or dies on a checkable end state. Before emitting anything, confirm the goal has one.

- **Good** (checkable from transcript): "the password-reset flow works end-to-end: a user requests reset, receives a link, sets a new password, and logs in — demonstrated by running the app", "every call site compiles and `npm test` exits 0".
- **Bad** (no checkable end): "improve the chat UX", "make the code cleaner", "polish the dashboard". When is that *done*?

If the goal is loose (work is fine to describe loosely — the **success criterion** is what must be concrete), **ask the user 1–2 questions to pin down acceptance criteria** before generating the condition. Do not invent a fake end state and do not emit a condition the evaluator can never confirm.

## Outputs (two files + one string)

1. **The first impl-guide** — normal immutable guide artifact (cards, workstreams, execution plan), with exact source/case/ref IDs.
2. **The goal logical key plus an immutable goal-doc revision** — `goal_id` stays stable in the lineage graph, while every changed goal document is a new artifact such as `docs/impl-guides/{subject-slug}-goal-{artifact_id}.md`. The slug names the subject, never the source document's filename — composing out of a filename makes each generation carry all its ancestors, which is the rule `impl-guide/SKILL.md` fixed for guide names. Do not append a mutable iteration ledger to a prior document.
3. **The paste-ready condition string** — display in chat for the user to paste after `/goal`. Template below.

Goal mode runs **only on iteration 0** (when the user invokes `--goal`). Inside the loop, impl-guide runs in **normal mode** (no flag) on the exact verification artifact/run returned by the previous turn — never a report discovered as newest. Business criteria stay attached to the stable `goal_id`; a changed goal is a new immutable revision with a supersession edge.

## Goal-doc template

```markdown
# Goal — {short goal name}

**Toolkit version:** {version from version.txt}
**Generated:** {YYYY-MM-DD HH:MM:SS}
**Goal ID:** {goal_id}
**First guide:** {guide artifact ID, immutable path/digest, exact ref set}
**Lineage project/frontier:** {project_id/project_key, graph event ID and digest}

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
1. Resolve the graph with the exact guide artifact, case IDs, attempt ID, expected graph/code heads. If it is not `complete`, print `BLOCKED` with the resolver reason and stop.
2. `/start-impl` on that exact guide; append/resume one exact attempt and record integration/reconciliation events. It may mark work `implemented`, never a case resolved.
3. `/impl-verify` with the exact guide + attempt + verified ref; record a new verification run/artifact and case observations. Only its passed event may set `verified_resolved`.
4. **Business-verify** — check every BC above (run the app if runnable; otherwise a
   behavioral check via integration/inspection). Print a BC pass/fail table.
5. If active cases or unmet BC remain → `/impl-guide` (normal mode) on the exact
   verify artifact/run/case refs from step 3 to generate the next immutable plan.
   Then continue.

## Surface every turn (so the evaluator can judge)
- Iteration number.
- impl-verify dashboard: completion %, findings crit/med/low.
- Weighted open findings = `3*crit + 2*med + 1*low`.
- BC pass/fail table.
- Test count (must not drop vs previous iteration).
- Per active case: case ID, attempts consumed so far, and whether this turn's
  attempt changed the hypothesis, the root cause, or neither — the
  case-exhaustion stop cannot be evaluated from a transcript that omits it.
  Read all three from `python3 references/lineage-v4.py project-cases --root .
  --case-id {case_id}`: `attempt_count`, and each attempt's `hypothesis_digest`
  and `root_cause_digest` in the `attempts` list. It is the graph's only read
  path for per-case history and appends nothing. Never count attempts from the
  transcript, from card numbers, or from how many guides mention the case.

## Guardrails
- Max iterations: {N} (default 5).
- Stall: stop if weighted open findings did not strictly decrease for {K} consecutive iterations (default 2).
- Regression: a previously-passing test now failing, or a new critical finding introduced this iteration → stop.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Same-hypothesis retry: the same case/head/RCA failed twice → stop until a new
  hypothesis or root-cause evidence is recorded.
- Case exhaustion (terminating): a scoped case is still not `verified_resolved`
  after {M} attempts (default 3) the graph left blocked/abandoned or carrying
  failure-class evidence, **and** the diagnosis has stopped moving — either the
  next attempt would repeat a prior `hypothesis_digest` + `root_cause_digest`
  and be rejected as `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`
  (`references/lineage-v4.md`), or all {M} shared one `root_cause_digest` and
  only the hypothesis moved, which is one fix chased from file to file. Stop and
  name the case ID. Attempt count alone never stops a case: a genuinely new root
  cause each time is progress, and such a case is bounded by the iteration cap
  like any other.
- Integrity: never delete or weaken tests; test count must not drop between iterations.

## Iteration projection (Claude prints one row per turn; the lineage graph stores history)
| Iter | Cards ✅/❌ | Completion | Open crit/med/low | Weighted | BC met | Regressions | Decision |
|------|-----------|------------|-------------------|----------|--------|-------------|----------|
```

## Condition-string template

Fill the placeholders, keep it under 4000 chars, display in a fenced block so the user can copy it verbatim.
The condition is intentional Polish operator-facing output: apply
[`references/polish-output-profile.md`](polish-output-profile.md). Preserve commands,
paths, opaque IDs, and exact machine status values verbatim; do not translate or
inflect them.

```text
Tekst operacyjny pisz po polsku zgodnie z `references/polish-output-profile.md`; zachowuj dosłownie, bez tłumaczenia i odmiany, polecenia, ścieżki, ID i statusy maszynowe.
Prowadź pętlę implementacyjną z {ID I ŚCIEŻKA ARTEFAKTU CELU}. Każda tura to jedna iteracja:
najpierw odczytaj z poprzedniej tury dokładne ID i odniesienia z grafu (projekt, czoło grafu,
plan, przypadki, próba, weryfikacja/uruchomienie, niezmienny zestaw identyfikatorów zmian)
i uruchom rozstrzyganie. Jeśli nie zwróci `complete`, wypisz `BLOCKED` z powodem i zakończ
turę — nie wybieraj najnowszego raportu ani `HEAD`. Potem uruchom `/start-impl` na dokładnym
planie, następnie `/impl-verify` na dokładnym planie, próbie i zweryfikowanym odniesieniu,
potem zweryfikuj kryteria biznesowe {BC-1..BC-n} z tego dokumentu celu (uruchom aplikację,
jeśli się da, inaczej sprawdź zachowanie). Wypisz w odpowiedzi: numer iteracji, panel
`impl-verify` (`completion` %, `findings` crit/med/low), ważoną liczbę otwartych ustaleń
(`3*crit+2*med+low`), tabelę zaliczone/niezaliczone dla BC, liczbę testów oraz dla każdego
aktywnego przypadku jego ID, liczbę dotychczasowych prób i to, czy dana próba zmieniła
hipotezę, przyczynę źródłową czy żadne z nich. Jeśli pozostają ustalenia lub niespełnione
BC — uruchom `/impl-guide` (tryb normalny) na dokładnych odniesieniach weryfikacji,
artefaktu, uruchomienia i przypadku z tej tury, aby wygenerować karty następnej iteracji,
i kontynuuj. Po drugim niepowodzeniu tego samego przypadku nowa próba wymaga nowej hipotezy
lub przyczyny źródłowej (RCA); nie rób trzeciej identycznej poprawki. Nigdy nie usuwaj ani
nie osłabiaj testów; liczba testów nie może spaść między iteracjami.
WARUNEK SPEŁNIONY, gdy ALBO (sukces) `completion`=100% z 0 aktywnych krytycznych ustaleń
ORAZ wszystkie przypadki z zakresu mają dokładny status `verified_resolved` albo jawnie
zatwierdzone przez właściciela `accepted-risk`/`deferred` ORAZ wszystkie {BC-1..BC-n}
są zaliczone jak wyżej, ALBO (stop) minęło {N} iteracji, ważona liczba ustaleń nie spadła
przez {K} iteracje z rzędu, `/start-impl` wdrożył 0 kart, lub któryś przypadek z zakresu
po {M} próbach pozostawionych jako `blocked`/`abandoned` albo z dowodem klasy `failure`
wciąż nie ma `verified_resolved` i diagnoza stoi w miejscu — następna próba musiałaby
powtórzyć tę samą hipotezę i RCA albo wszystkie te próby miały jedno `root_cause_digest`,
a zmieniała się tylko hipoteza (jedna poprawka przenoszona z pliku do pliku); sam licznik
prób nie zatrzymuje pętli, nowe ustalenie przyczyny źródłowej za każdym razem to postęp —
w przypadku zatrzymania wypisz podsumowanie `BLOCKED` z tym, co nierozwiązane, i z ID
zablokowanych przypadków.
```

The success branch and every stop branch are all "condition met" — that is what makes `/goal` terminate instead of looping forever on a plateau.

## Guardrail defaults — rationale (challenge these per project)

- **Max iterations = 5:** a well-scoped goal converges in 2–3; 5 gives a buffer. Beyond that the goal is mis-scoped and needs human re-scoping, not more grinding. Configurable.
- **Stall window = 2:** one non-improving iteration is noise (a hard finding split into two); two in a row is a real plateau. Waiting for 3 burns a whole extra expensive iteration to confirm what 2 already shows. Configurable.
- **Case exhaustion = 3 attempts:** the graph rejects a repeat of the same hypothesis *and* RCA, so attempts 2 and 3 already differ in at least one of the two — but differing in the hypothesis alone is exactly one fix chased from file to file, which is why the count is paired with a frozen root cause and never used alone. Stopping at 2 would kill a case on its first honest re-diagnosis. Configurable — but `impl-verify` escalates a case to a scoping problem at 3 attempts regardless, so raising `{M}` above 3 means the verify report calls the case mis-scoped while this loop is still running it.
- **Success at completion = 100% + 0 critical** (not "≥ 95%"): the goal-level BC are the real gate, so we can demand full per-card completion here without the thrashing risk that a code-only loop would have. Drop to a threshold only if the user asks.
- **No test-count drop / no test weakening:** the loop's main failure mode is reward-hacking the verifier (deleting or softening tests to raise completion). Business-verify against real app behavior plus this integrity rule are the defenses.

## Business-verify (the BC step) — not a separate skill

It is an inline playbook step, not a new command:
- **Runnable app** → run it and exercise each BC end-to-end (this is the reward-hacking-resistant path; unit tests can't fake it).
- **Library / CLI / no UI** → behavioral check via integration tests or code inspection against each BC.
- Always print a **BC pass/fail table** into the reply so the evaluator can read it.
