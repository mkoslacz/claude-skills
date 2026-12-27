# Goal Loop — `/goal` package and activation

Single source of truth for **impl-guide goal mode** (`--goal`). Standalone impl-guide emits a package
for Claude Code's built-in `/goal`; a parent Review Cycle `run` consumes and activates that same
package directly so the operator owes no second prompt.

For a delivery package, read the current guide, verification head and live ledger with
`round_close.py resume`. Read it on each turn and follow its next action. In `run`,
`review-cycle` submits that condition directly, or follows the same steps when Goal is unavailable.

## How `/goal` consumes the package (binding constraints)

These come from the `/goal` contract and they shape every template below:

- `/goal <condition>` takes a natural-language condition (**≤ 4000 chars**). The condition **is the directive** — setting it starts a turn immediately, no separate prompt.
- After each turn a cheap mechanical evaluator checks the condition **from the transcript only** —
  it does **not** run commands, read files, interpret evidence, or mint authority. Give it
  the literal success field from `round_close.py resume`, or the blocked result with
  `next_attempt` null and the reason in `next_action`.
- A "no" verdict starts another turn, passing the reason as guidance. A "yes" clears the goal.
- The loop is bounded **inside the condition** (e.g. "or stop after N iterations").

Two consequences are baked into the templates:

1. **Every nonterminal turn writes complete evidence to its authoritative report/ledger first, then
   returns only the eight-field compact projection.** Exact target deltas and evidence paths stay
   visible without copying full card, BC, gate, routing, or cost rows into the transcript.
2. **Goal ends at one of two readings of `resume`.** `cycle_complete` true ends with success.
   A spent bound, stall, gate, or contradiction with no admitted next attempt ends with
   `BLOCKED`. Quote the reason and any operator action. At the round bound, finish a due
   verification or closing outcome first.

## The verifiable-condition requirement (MUST, do this first)

`/goal` lives or dies on a checkable end state. Before emitting anything, confirm the goal has one.

- **Good** (checkable from transcript): "the password-reset flow works end-to-end: a user requests reset, receives a link, sets a new password, and logs in — demonstrated by running the app", "every call site compiles and `npm test` exits 0".
- **Bad** (no checkable end): "improve the chat UX", "make the code cleaner", "polish the dashboard". When is that *done*?

If the goal is loose (work is fine to describe loosely — the **success criterion** is what must be concrete), **ask the user 1–2 questions to pin down acceptance criteria** before generating the condition. Do not invent a fake end state and do not emit a condition the evaluator can never confirm.

## Outputs (two files + one string)

1. **The first impl-guide** — normal impl-guide output, or the exact existing guide selected by a
   Goal-resume input. A dirty planned card stays on that guide; only a newly emitted target finding
   is re-planned from its exact report into a new guide. The first guide and every IV/EFF/full
   replacement guide carry the same Goal doc, First guide, Parent cycle, severity floor, and Start
   profile identity.
2. **The stable goal-doc** — `docs/impl-guides/{first-guide-stem}-goal.md`. Persists across all iterations; the condition points at it. Create it once; a validated resume reuses it and never overwrites it.
3. **The activation-ready condition string** — display it for standalone impl-guide; return it to a
   parent Review Cycle, which submits it directly in `run`. Creating the string never activates it
   or authorizes agents. Template below.

When `review-cycle` is the parent, return the exact guide, goal-doc, and filled condition to it.
Never turn a `run` request into copy/paste instructions. `plan-only` deliberately leaves the same
condition inactive and paste-ready and stops before `/start-impl`; only a later explicit operator
activation starts it.

On Goal-resume, resolve the current guide from the exact guide input or verification report, then
require its complete stable identity and the report's byte-for-byte copy when the input is a report.
For IV, EFF, and full second-generation verification resume, treat Goal doc, First guide, Parent
cycle, Severity floor, and Start profile as one five-value tuple; a guide's `Severity filter` is the
tuple's Severity floor. Resolve Goal doc → First guide → Parent cycle in that order, then require
that exact tuple to equal the values in the current guide and its linked implementation and
verification reports. The parent plan proves the stable package and never needs to pre-name later
guides. Reuse its embedded condition byte-for-byte when it exists; otherwise regenerate the
condition deterministically from that goal-doc. A second-generation guide/report missing or
disagreeing on any identity field is `BLOCKED`; duplicate or empty identity rows fail the same way,
before phase mutation. So does an ambiguous package or occupied unlinked goal path. None permits
overwriting or forking immutable acceptance criteria.

- For `impl-verify` and each outcome root or effect, launch a separate no-history agent.
  Its launch call passes explicit model and effort, never omitted to inherit the session, and a
  protected verifier launches only after `protected_runtime_record.py --preflight` reads `ready`
  (`references/runtime-execution.md` → `### Code-owned capability preflight`).
  Each launched agent receives, in order:
  - first, the validated exact stdout of `python3 <resolved-toolkit>/tools/context_packet.py
    full-prefix --toolkit-root <resolved-toolkit>`, unchanged, as specified in
    `references/worker-execution-protocol.md` → `## Stable launch prefix`;
  - then its mechanical launch envelope from `references/runtime-execution.md`; and
  - as semantic input only, its exact invocation and paths, `references/untrusted-content.md`, and
    a ban on passing implementation reasoning.
  No-history verification and outcome keep `full-prefix` and the complete original source
  tuple. The explicit `protected-dispatch-request-v2` entry permits the independent owner to read
  originals on demand through `read-source` as specified in `references/runtime-execution.md`;
  v1 still requires full reads. A packet or parent summary never replaces original evidence.
  If fresh execution is unavailable, end `BLOCKED` rather than weakening independence.

Goal mode runs **only on iteration 0** (when the user invokes `--goal`). Inside the loop, impl-guide
runs without `--goal` on verify-reports — it must not re-extract criteria; they already live,
immutable, in the goal-doc. Preserve `--runtime-profile promoted` only when that goal-doc says so.
If `Resume artifact` is a verification report, read its committed implementation and verification
ancestry with `round_close.py resume`. Follow the outcome, repair or replan that reading names.

## Package intake and metadata correction

Before package authoring, emission, activation or attempted metadata correction, use
`references/package-intake.md`: identity-only preflight, full editable-package validation, and
committed replay. Unsupported unlimited budgets stop intake; successors preserve history and cost.

## Divergent blocked-ledger continuation

A divergent ledger is never replayed as one serial chain. It carries cost only:
`round_close.py replay` before a guide has any report, `ledger-init --cost-predecessor` for a
metadata successor, and `resume` once reports exist. No head, outcome, IV or check is copied onto a
bootstrap; scope and Goal stay unchanged.

## Legacy unattempted-package migration

A first guide committed before the five-value tuple landed may name a Goal doc yet omit First guide
or Parent cycle, while its Goal doc/parent plan uses an older shape. It is immutable history, not a
normal Goal-resume input. Migrate it only when all of these are true:

1. The exact legacy first guide is committed and has **no** implementation or verification report
   naming it; `finding_guard.py open` still shows its source findings as not attempted.
2. Its exact source refs, severity floor, profile, target scope, and accepted BCs can be copied
   without reinterpretation. A changed source, added scope, or revised BC is a new planning request,
   not a migration.
3. Write one minute-stamped successor **guide, Goal doc, and parent cycle plan**. Across those three
   root surfaces, render the same exact Goal doc, First guide (the successor guide), Parent cycle
   (the successor plan), floor, and profile. Each records all exact legacy paths in a visible
   `**Migration predecessor:**` row; the successor guide's Handoff also names its source report and
   old guide, while its cards keep the original finding refs.

The successor's goal doc copies the legacy target/BC meaning and says it is an explicit migration;
it does not claim the malformed Goal doc was a valid stable package. Do not edit, delete, overlay,
or silently discover around the predecessor. Execute only the successor guide and verify only its
newer report. Outside the explicit metadata-correction route above, if attempted implementation
or verification evidence names the legacy guide,
`BLOCKED`: a replacement would create competing card histories, so obtain an operator decision or
plan a new reported finding instead.

## Adopt-in-place continuation for an attempted pre-Goal guide

The migration above covers an *unattempted* legacy package; a guide already implemented or verified
that carries no `**Goal doc:**` row is the common case its last clause refuses. Adoption **in
place** is that case's continuation, and is safe for the reason the refusal names: the hazard is two
guides carrying the same cards, and adoption mints no second guide.

Adopt only when all of these hold, and stay `BLOCKED` otherwise:

1. Exactly one unambiguous guide, named by the operator or already resolved. Two candidates for one
   chain is `BLOCKED`.
2. Its chain can be read from committed evidence alone: every implementation and verification report
   it names is committed and reachable in the guide's report chain.
3. Source refs, severity floor, target scope, and accepted BCs copy from that guide and its source
   reports **without reinterpretation**. A changed source, added scope, or revised BC is a new
   planning request.
4. No Goal package exists for it yet. An existing goal-doc or parent plan disagreeing on roots,
   floor, profile, or BCs stays `BLOCKED`, unchanged, as does any second-generation mismatch.

Then write the goal-doc — and the cycle plan when a parent is wanted — **against that existing
guide**: `First guide` is its exact path, `Goal doc` and `Parent cycle` are the new files,
`Severity floor` is the guide's own `Severity filter`, and each new root surface carries a visible
`**Adopted guide:**` row naming that path. Mint no successor guide and edit no committed artifact:
the guide, its reports, and its cards keep their identities and history. Later IV/EFF/full
replacement guides and reports copy the adopted tuple like any other package.

## Goal-doc template

```markdown
# Goal — {short goal name}

**Toolkit version:** {version from version.txt}
**Generated:** {YYYY-MM-DD HH:MM:SS}
**Goal doc:** {this exact goal-doc path}
**First guide:** {path to the iteration-0 impl-guide}
**Parent cycle:** {exact Review Cycle plan path | none — standalone goal}
**Severity floor:** {critical | medium | low}
**Start profile:** {default | promoted, copied from the first guide}
**Round bound:** {selected positive integer; historical attempts included}
**Review Cycle pipeline:** {none | full | delivery | capability | direct-change}
**Resume artifact:** {none | exact existing guide or verification report}
**Source reports:** {ordered exact root paths copied from the first guide}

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
   round. Closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`.
   Use `resume` and the launch's own admission before starting agents.
2. Run `round_close.py resume --root <repo> --guide <guide> --verification <head> --ledger <ledger>`.
   Use its exact repair selection, current head, open targets, and next action. Use `none` for
   the first verification head. Commit each report or observation, then read the state again.
   With a contradiction, the command prints the JSON verdict and exits with status 1.
   Every IV or EFF replan through `/impl-guide` copies this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile onto the new guide. It includes `--runtime-profile promoted`
   only when this goal-doc records `promoted`; never infer it from a failure or the current model.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs.
   Record every IV in `O(n)` and carry it through repair verification. Only after no target card is
   cumulatively dirty, check all open target IV/EFF findings against
   `references/inline-repair.md` before invoking `/impl-guide`. If every item qualifies, use
   `--inline-repair` in place once per exact finding ref, following that procedure through its
   targeted gate, independent re-verification of touched cards, and closing outcome. Escalate
   to the full route if a gate fails, the reading is unchanged, or judgment is required.
   For a replan, use `--variant standard` only for a nonempty selection consisting entirely
   of low IVs, and `--variant default` otherwise. Use `--variant high` for redesign under
   `references/judgment-routing.md`.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing.
6. In closing `/outcome-review`, measure every BC and persist the criterion judgments with evidence
   in the outcome report. Read `resume` again after the report is committed.

## Durable turn evidence and compact transcript surface

- Persist package identity, BC and test-count evidence, routing/admission facts, gate results,
  target deltas, and cost rows in the authoritative report or live ledger.
- A nonterminal reply contains exactly the eight fields owned by
  `references/review-lifecycle.md`: `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  It cannot mint or replace lifecycle evidence.
- `target_refs_and_counts` reports cycle-wide total/open/closed counts from the immutable union of
  every admitted OP/IV/EFF/CR ref and the current open subset. It never shrinks to the active
  IV/EFF branch or drops the original roots.
- At SUCCESS, quote the literal `"cycle_complete":true` field. At BLOCKED, quote
  `"next_attempt":null` and the reason and operator route from `next_action`. Include the
  committed report or ledger reference. Preserve any pre-verification stop using
  `references/review-cycle-scheduling.md` → Hand-written pre-verify stop.

## Guardrails
- Max delivery rounds: the plan-selected positive bound `N` (default 5) of executable
  implementation → fresh-verification attempts. The `N`th may reach its cumulative-clean outcome;
  admission for attempt `N + 1` is `BLOCKED` before agents or an implementation
  report.
- Stall: `resume` reads consecutive observations with empty `left(n)` against the effective
  stall window, which defaults to two.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
```

## Condition-string template

Fill the placeholders, including the selected numeric `N` and its numeric `N + 1`, keep it under
4000 chars, and display it in a fenced block. Standalone impl-guide leaves it copyable; parent
Review Cycle `run` also submits it directly. The condition string is Polish operator-facing output under
`references/polish-output-profile.md`: idiomatic Polish prose around verbatim machine tokens
(commands, paths, IDs, field names, exact states).

```text
Prowadź {GOAL-DOC PATH}. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Czytaj round_close.py resume --root <repo> --guide <guide> --verification <head> --ledger <ledger>.
Zapisz BC, routing/admission, gates, target delta i cost w report/ledger.
Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl sprawdź dopuszczenie guide i kart. Dopiero wtedy uruchom agentów.
Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. Po domknięciu dirty cards stosuj kolejność IV/EFF
z Loop playbook, z oceną inline-repair przed re-planem.
Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Po rozliczeniu wszystkich roots wróć do resume.
Zapisz werdykt {BC-1..BC-n} z dowodem w closing outcome; nie osłabiaj testów.
Fresh /impl-verify i każdy /outcome-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
BOUND dla próby {N + 1} po {N}-tym verify, bez zgody na większy budżet; najpierw dokończ dopuszczony
verify i outcome. Zastój odczytaj z resume, które stosuje bieżący stall_window.
SUKCES tylko po dokładnym `"cycle_complete":true` z round_close.py resume.
BLOCKED kończy Goal, gdy resume podaje `"next_attempt":null` i powód w next_action: limit,
zastój, bramka lub sprzeczność. Podaj powód, otwarte cele i krok dla operatora z resume.
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate: BLOCKED i pytanie do operatora. Próba, która nie zrealizowała żadnej karty, kończy bieg z powodem.
Sam brak kolejnej próby nie kończy Goal, gdy bieżący verify lub outcome jest do wykonania.
```

The success branch and every stop branch are all "condition met" — that is what makes `/goal` terminate instead of looping forever on a plateau.

## Guardrail defaults — rationale (challenge these per project)

- **Max delivery rounds = the plan-selected `N` (default 5):** each is one implementation →
  fresh-verification attempt; repair attempts count separately, while a clean outcome does not. Only
  `/start-impl` attempt `N + 1` needs an explicit operator budget amendment
  (`references/package-intake.md`) or a new operator-bounded run; nothing raises `N` automatically.
- **Global-empty-left stall:** `round_close.py observe` measures identity movement.
  `resume` applies the effective stall window.
- **Success requires `cycle_complete` from `resume`:** global legacy remains reported but does not block;
  any target OP/IV/EFF, pending root/effect outcome, or incomplete global gate does.
- **No test-count drop / no test weakening:** the loop's main failure mode is reward-hacking the verifier (deleting or softening tests to raise completion). Business-verify against real app behavior plus this integrity rule are the defenses.

## Business-verify (the BC step) — not a separate skill

The closing outcome owner runs it as part of the existing measurement:
- **Runnable app** → run it and exercise each BC end-to-end (this is the reward-hacking-resistant path; unit tests can't fake it).
- **Library / CLI / no UI** → behavioral check via integration tests or code inspection against each BC.
- Persist the complete **Business criteria** table in the closing outcome report with one
  `met`, `not met` or `not measured` judgment per criterion. The transcript carries the
  committed artifact/digest projection and the verdict from `resume`.
