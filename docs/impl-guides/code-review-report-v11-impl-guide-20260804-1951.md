# Implementation guide — code review v11, operator-scoped 16

**Source:** `docs/audits/code-review-report-v11.md`
**Generated:** 2026-08-04 19:51
**Severity filter:** operator-scoped — 6 critical + 10 medium named explicitly, not a severity threshold
**Toolkit version:** 5.10.1

## Scope and triage notes

The operator scoped this guide to sixteen exact refs from `docs/audits/code-review-report-v11.md`:
`CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-63` (critical) and `CR-07`, `CR-09`, `CR-12`,
`CR-25`, `CR-26`, `CR-30`, `CR-31`, `CR-34`, `CR-38`, `CR-64` (medium). The report is committed and
immutable; nothing in this guide edits it.

The other 63 open v11 findings are **not** triaged here. They were never presented to this planning
step, so they are neither cards nor proposed rejections — they stay open exactly as
`finding_guard.py open` reports them. That includes `CR-16`, `CR-23`, `CR-33` and `CR-35`, which the
operator named as intended rejections: a `## Finding decisions` row needs a reason and a
`Revisit when` trigger confirmed in the conversation that writes it, and neither was supplied. No row
is written for them, and they remain open work.

`CR-37` (splitting `references/review-areas.md`) is **not** taken. The forced `CR-34` → `CR-04`
ordering is satisfied by re-flooring the `review` ceiling instead, which is the alternative the
finding itself records.

### Subject-recurrence count (Step 1.6)

Two subjects trip the recurrence gate. Both are recorded here rather than silently carded:

**`CR-02` — what text licenses reopening a `verified` card. Three prior cycles.**

| Cycle | Commit | What it changed | What it emitted afterwards |
|---|---|---|---|
| 1 | `40872a1` (2026-08-02) | introduced the rule: a re-verification reopening a `verified` card needs an `IV` finding | a fresh finding — any finding row at all licensed the downgrade |
| 2 | `4548bb1` (2026-08-03) | required the downgrade finding to name each reopened card | a fresh finding — prose mentions counted as naming |
| 3 | `22d12ab` (2026-08-03) | collected downgrade coverage from finding rows only | `CR-02` — an incidental ID inside a row's free text still licenses it, and the `IV-` prefix is unenforced |

**`CR-03` — a wedged `git` failing open. Two prior cycles, each followed by a fresh finding.**

| Cycle | Commit | What it changed | What it emitted afterwards |
|---|---|---|---|
| 1 | `0faf8af` | gave every `_git` call `timeout=60` | a fresh finding — the timeout string was folded into the warn path, so a wedged git printed `ok` |
| 2 | `b7d3d5a` | routed timeouts into the error list at `_default_base` and `_changed_paths` | `CR-03` — the third call site, `_active_at_ref`, was not routed |

Cost so far: five delivery cycles across the two subjects, each closing its predecessor's finding and
emitting the next one. **What the count is evidence of is that neither subject is converging** — not
that this cycle will land it. The gate is answered in advance by the operator's own brief, which
names `CR-01`/`CR-02`/`CR-03` as fixes narrower than their invariant and prescribes the remedy: derive
the guard from the **invariant**, not from the reproduction; settle it with a revert probe; record the
reddened **set** of test names. Every card below follows that, and each carries its probe.

The remaining scoped subjects have one prior cycle each and clear the gate: `CR-01` (`8b9def9`,
v10 `CR-02`), `CR-04` (v10 `CR-10`, which fixed the two vault readers and never asked the general
question), `CR-05` (the `impl-verify` template fix CLAUDE.md records), `CR-07` (v10 `CR-20`, the
`--root` fail-open in the sibling argument).

### Measured preconditions

Read live at plan time, not quoted from the report:

- `review` family: ceiling 56,000 B, `extended-code-review` measures 55,684 B → **316 B headroom**.
- `references/untrusted-content.md` is **2,558 B**. Citing it from `extended-code-review` gives
  58,242 B, a breach. This is why `IMPL-10` (`CR-34`) is a hard blocker of `IMPL-11` (`CR-04`).
- After the citation, `start-impl` goes 74,547 → 77,105 B against a 78,000 B ceiling — no breach,
  895 B left. Every other citing skill stays far under its ceiling.
- `findings_emitters()` returns 10 skills; `TEMPLATE_SKILLS` names 3, and 2 of those 3
  (`impl-guide`, `start-impl`) are not emitters — so `IMPL-12` must take the **union**, not a
  replacement.
- `artifact.finding_refs` has exactly two consumers, both inside `_silent_downgrades`
  (`references/finding_guard.py:999,1001`). Narrowing it cannot reach any other derivation.

---

### IMPL-1: Fence visibility is an indentation class, not a 0–3 space special case

**Source:** `docs/audits/code-review-report-v11.md#CR-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — guard parser and Git boundary
**Reasoning tier:** high

#### Context
The invariant is *text inside a fenced block creates no lifecycle identity*. `FENCE`
(`references/finding_guard.py:100`) encodes `^ {0,3}`, so a fence indented 4+ spaces is invisible to
the stripper and its contents parse as live rows. The report's probe closed a real `critical` finding
from a 6-space-indented "EXAMPLE ONLY" block. The v10 fix for this exact invariant was written
against a column-0 reproduction, which is why the class survived it.

#### What to do
1. Widen the opener to match any leading indentation. Keep the two rules that are load-bearing and
   were not the defect: the closer must be the same character and at least as long, and the opener
   accepts **at most one** info token — a wrapped prose line beginning with backticks (this
   repository commits such lines) must still not open a fence.
2. Cover the class in `tests/test_finding_guard.py`, not the reproduction: a `## Card verification`
   row must yield `{}` from `parse_artifact` at **every** indent in 4..7, for `~~~` as well as
   ` ``` `, and for a fence nested inside a list item (where 4-space indentation is legitimate
   continuation, so the case is not hypothetical).
3. Add the negative half in the same test class: the one-info-token rule still holds after the
   widening, and a column-0 fence still strips.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `_visible_lines` returns `[]` for a `## Card verification` table fenced at 4, 5, 6 and 7 spaces
- [ ] the same holds for `~~~` fences and for a fence inside a list item
- [ ] a wrapped prose line starting with three backticks plus multiple tokens still does **not** open
      a fence (regression from the v10 round)
- [ ] full Python suite green; `ruff format --check`, `ruff check`, `mypy` clean

#### Revert probe
Revert the widened indentation in `FENCE` back to `^ {0,3}` (`payload_old`/`payload_new` byte-exact,
no prose). Predicted reddened set: **every new indent/`~~~`/list-item test name added by this card**,
enumerated by name in the implementation report — never a count.

#### Edge cases
- An unclosed indented fence swallows the rest of the file, same as a column-0 one. That is the
  existing documented behaviour; do not change it here.
- A 4-space run that is an indented code block rather than a fence is also not live; the widening
  makes both non-live, which is the intended direction.

#### Test scenarios
- **Unit:** `parse_artifact` over a doc whose only `## Card verification` content is fenced at each
  indent 4..7 → `{}`; over the same doc at column 0 → `{}`; unfenced → the row.
- **Integration:** `check --root . --base HEAD` still reports the repository's real open set.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Only a cell that *is* an `IV-` ref may license reopening a verified card

**Source:** `docs/audits/code-review-report-v11.md#CR-02`
**Severity/Priority:** ❌ critical
**Workstream:** A — guard parser and Git boundary
**Reasoning tier:** high

#### Context
Fourth cycle on this subject (table above). `_parse_findings` (:233-234) unions
`_extract_refs(line)` and `_bare_ids(line)` over the **whole row**, so any incidental mention of a
card's ID anywhere in a row — including free prose in the Problem cell — satisfies
`_silent_downgrades`. The report's probe made a `verified` → `failed` regression vanish behind a row
about an unrelated typo, and showed a `CR-99` row licensing it just as well, so the documented
"`IV-nn` row" requirement is not enforced at all. The module docstring at :963-978 asserts the
opposite.

`finding_refs` is consumed **only** at :999 and :1001, both inside `_silent_downgrades` — verified at
plan time. Narrowing it therefore cannot disturb Scope, retention or any other derivation.

#### What to do
1. Collect the licensing mention from a **cell that is the ref or bare ID by itself** (after
   stripping backticks and surrounding whitespace), not from a substring of free text. Keep both
   accepted forms — exact `path#IMPL-nn` ref and, in the single-guide case only, the bare ID.
2. Restrict the licensing row's own first cell to the `IV-` prefix, which is what the contract has
   always said and the guard never checked.
3. Update the two texts that currently describe the wrong rule: the module docstring, and
   `references/review-lifecycle.md`, whose "in any column" wording is exactly what licensed the
   defect. Say "in a cell that is that ref or ID by itself".
4. Add the negative tests: an incidental in-prose mention does **not** license the downgrade, and a
   non-`IV` finding row does not either. (`grep -c 'incidental\|in passing\|mention_in_prose'
   tests/test_finding_guard.py` is 0 today.)

#### Scope
- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] a changed report downgrading a committed-`verified` card, whose only finding row mentions the
      card ID inside prose, **fails** `check` with the downgrade error
- [ ] the same report with a `CR-nn` row naming the card in its own cell also fails (prefix rule)
- [ ] an `IV-nn` row whose cell is the exact ref passes; the bare-ID single-guide form still passes;
      the multi-guide bare-ID rejection still holds
- [ ] docstring and `references/review-lifecycle.md` state the narrowed rule
- [ ] full Python suite green

#### Revert probe
Revert the cell-level narrowing to the whole-row union. Predicted reddened set: the new
in-prose and non-`IV`-prefix test names, listed individually.

#### Edge cases
- `not checked` is an abstention and stays outside the rule.
- A cell holding the ref plus a trailing period is still a naming cell; a cell holding a sentence
  that contains the ref is not. Decide the boundary explicitly and test both sides.

#### Test scenarios
- **Unit:** `_parse_findings` over rows with the ID in prose / in its own cell / absent.
- **Integration:** the repository's own committed verification reports still pass `check`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: `_active_at_ref` must not fail open on a wedged `git show`

**Source:** `docs/audits/code-review-report-v11.md#CR-03`
**Severity/Priority:** ❌ critical
**Workstream:** A — guard parser and Git boundary
**Reasoning tier:** high

#### Context
`_active_at_ref` (:945) collapses three outcomes into `return False`: path absent at base, `_git`
timeout string, and any other non-zero `git show`. Only the first is safe. With `git show` wedged,
a tampered committed artifact gives `exit=0`, `ok`, empty stderr — byte-for-byte the failure
CLAUDE.md already records as fixed in `_default_base`. Second cycle on the subject: v10's timeout fix
routed two call sites and missed this one.

#### What to do
1. Give `_active_at_ref` the `(value, errors)` shape `_default_base` and `_changed_paths` already
   use, and thread the errors to the caller so they reach the sorted `ERROR:` output and exit 1.
2. Treat only a **clean** non-zero `git show` as "not active at base".
3. Add a `wedged_git("show")` case driven through `run_guard_in_process` (`tests/test_finding_guard.py:656`,
   with `wedged_git` at :687). It must be the in-process harness: a `patch.object` in the test
   process never reaches a real subprocess.
4. Walk the remaining `_git` call sites and record in the implementation report which ones route a
   timeout and which do not — the invariant is "no `_git` result is discarded", and this is the
   third cycle of finding it one site at a time.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] with `git show` wedged and a tampered committed artifact, `check` exits **1** and prints a
      timeout ERROR line
- [ ] a genuinely absent path at base still resolves to "not active" without an error
- [ ] the implementation report enumerates every `_git` call site and its timeout routing
- [ ] full Python suite green

#### Revert probe
Revert `_active_at_ref` to the single `return False`. Predicted reddened set: the new
`wedged_git("show")` test name(s), listed individually.

#### Edge cases
- A path that never existed at base and a wedged git must remain distinguishable; that distinction
  is the whole fix.

#### Test scenarios
- **Unit:** `_active_at_ref` under healthy git, clean non-zero, and timeout.
- **Integration:** in-process `main()` exit code under `wedged_git("show")`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Reject an empty `--base` instead of silently skipping every Git guard

**Source:** `docs/audits/code-review-report-v11.md#CR-07`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — guard CLI arguments
**Reasoning tier:** standard

#### Context
`if base:` at :1141 treats `--base ""` as "no base", and because `args.base is not None` the warning
branch at :1130-1136 is skipped too — a fully silent hollow `ok`. It is reachable from CI:
`.github/workflows/tests.yml` interpolates a step output that renders empty if the step fails to set
it. Same fail-open class as v10's `--root`, in the sibling argument.

#### What to do
1. Reject an empty or whitespace-only `--base` explicitly, next to the existing `--root` validation,
   with a message in the same shape.
2. Test it the way the `--root` validation is tested.

Out of scope: `CR-06` (an option-shaped `--base` value) is a different open finding and stays open.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `check --root . --base ""` exits **1** with an explicit ERROR (today: `ok`, exit 0)
- [ ] whitespace-only is rejected the same way
- [ ] omitting `--base` still defaults to `HEAD` inside a work tree, and still warns-and-exits-0
      outside one
- [ ] full Python suite green

#### Revert probe
Revert the validation. Predicted reddened set: the new empty-base test name(s).

#### Edge cases
- `open` must keep its no-default behaviour — it is a pure derivation and runs against drafts.

#### Test scenarios
- **Unit:** empty, whitespace-only, absent, and valid `--base`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Bound and make crash-safe the probe runner's mutation window

**Source:** `docs/audits/code-review-report-v11.md#CR-09`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — probe runner
**Reasoning tier:** high

#### Context
`_run` (`tools/probe_runner.py:334`) calls `subprocess.run(..., shell=True)` with no `timeout`, and
it is called at :312 **after** the target's bytes have been replaced and before the `finally`
restore. The report left a target empty permanently by wedging the command and killing the runner.
Because the runner restores from a working-tree snapshot on an uncommitted round, `git checkout` is
not a recovery. `references/finding_guard.py:831` sets `timeout=60` with a written rationale; this
module has none.

#### What to do
1. Give `_run` a bounded timeout, surfaced as a `refused` (or `restore-failed`) verdict rather than
   an exception that escapes the restore.
2. Write the mutation through a temp file plus `os.replace` so the target is never observed
   truncated.
3. Install SIGTERM/SIGINT handling that restores the snapshot before exiting, and make sure the
   restore is idempotent with the existing `finally`.
4. Test all three: timeout produces the verdict and a byte-identical tree; a signal during the
   window restores; the happy path is unchanged.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Definition of Done
- [ ] a probe whose command exceeds the bound returns a verdict, restores the target byte-for-byte,
      and does not raise
- [ ] `grep -c timeout tools/probe_runner.py` is greater than 0 and the bound carries a written
      rationale, as the guard's does
- [ ] a SIGTERM delivered inside the mutation window leaves the target byte-identical
- [ ] existing 23 probe-runner tests still pass; full Python suite green

#### Revert probe
Revert the `timeout=` argument. Predicted reddened set: the new timeout-verdict test name(s).

#### Edge cases
- A command that writes to the target itself; the restore must still win.
- The bound must not be shorter than the repository's own full-suite probe commands, which already
  run at `ran=103`.

#### Test scenarios
- **Unit:** `_run` with a sleeping command; `measure()` verdict and tree state afterwards.
- **Integration:** a real probe from the recorded set still reports `match`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: A prototype manifest must not be able to name the program that runs

**Source:** `docs/audits/code-review-report-v11.md#CR-63`
**Severity/Priority:** ❌ critical
**Workstream:** C — prototype refresh pipeline
**Reasoning tier:** high

#### Context
`declaredPreviewCommand` (`design-prototype/tools/refresh.js:228`) validates only that
`manifest.refresh.previews.command` is a non-empty array of non-empty strings, then hands
`command[0]` to `spawn` at :172. Every **other** manifest-derived value in the same file goes through
`resolveContainedPath`, and `converter-policy.js:3-6` states prototype manifests are not trusted as
path or resource declarations. The report's probe ran `/bin/sh -c` from a `prototype.json` and the
summary reported `previews: unchanged`.

#### What to do
1. Stop taking the executable from the manifest. Either force `process.execPath` with a
   contained script path (the `resolveContainedPath` pattern already in this file), or route the
   executable through an explicit allowlist — pick one and say why in the implementation report.
2. Make the previews summary **name the command it ran**; `unchanged` for a run that executed a
   program is itself part of the finding.
3. Add a Node test that a manifest declaring a foreign executable is refused, and one that the
   summary names the command on a successful run.
4. Keep `executable-quality-baseline.json` floors satisfied for every non-test `.js` touched.

#### Scope
- Files: `design-prototype/tools/refresh.js`, its Node tests, `executable-quality-baseline.json`

#### Definition of Done
- [ ] a `prototype.json` declaring `["/bin/sh","-c","…"]` is refused with a clear error and writes
      nothing
- [ ] the packaged `npm run refresh:previews` path still works
- [ ] the previews summary names the command that ran
- [ ] `npm run test`, `npm run test:coverage`, `npm run lint`, `npm run format:check` all pass

#### Revert probe
Revert the containment check. Predicted reddened set: the new refusal test name(s).

#### Edge cases
- A manifest with no `refresh.previews` must keep falling through to `packagePreviewCommand()`.
- Arguments may still come from the manifest if they are contained; the executable may not.

#### Test scenarios
- **Unit:** `declaredPreviewCommand` with a foreign executable, with a contained script, absent.
- **Integration:** `node tools/refresh.js --only previews` in a scratch copy writes no marker file.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: `esc` must escape quotes, and style values must not be hand-quoted

**Source:** `docs/audits/code-review-report-v11.md#CR-64`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — prototype renderer
**Reasoning tier:** standard

#### Context
`esc` (`design-prototype/tools/render.js:57`) escapes `&`, `<`, `>` — not `"`. Node names reach
`title="${title}"` at :365 and :398, and `fontName.family` / image hashes go unescaped into `style`
(`font-family:'${fam}'` :205, `url('${f}')` :87). A third-party `.fig` is a documented input, so it
controls attributes and CSS in a page then opened in Chrome. The report landed both an
`onmouseover=` injection and a CSS rule break-out.

#### What to do
1. Escape `"` and `'` in `esc`.
2. Escape or validate **every** value interpolated into a `style` attribute rather than quoting it by
   hand — the font family and the image URL are the two known sites; sweep for others in the same
   file rather than fixing only the two.
3. Add Node tests asserting the two probed payloads no longer land.

#### Scope
- Files: `design-prototype/tools/render.js`, its Node tests, `executable-quality-baseline.json`

#### Definition of Done
- [ ] a node name of `evil" onmouseover="alert(1)` renders with no live attribute
- [ ] a font family of `Arial';}body{display:none}/*` produces no CSS rule break-out
- [ ] existing rendered output for well-formed input is unchanged apart from the escaping
- [ ] `npm run test`, `npm run test:coverage`, `npm run lint`, `npm run format:check` all pass

#### Revert probe
Revert the quote characters from `esc`. Predicted reddened set: the new attribute-injection test
name(s).

#### Edge cases
- Escaping must not double-escape already-escaped entities.
- ` `/` ` handling at :365 must still work after the change.

#### Test scenarios
- **Unit:** `esc` over each of `& < > " '`.
- **Integration:** render a crafted `nodes.jsonl` and assert the payloads are inert.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: An untested module must score 0%, not leave the denominator

**Source:** `docs/audits/code-review-report-v11.md#CR-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — build and CI configuration
**Reasoning tier:** standard

#### Context
There is no `[tool.coverage]` section anywhere, so `coverage report --include=` scores only files the
run imported. Deleting a module's tests removes it from the denominator: the report's probe dropped
all 23 `test_probe_runner.py` tests and the `tools/*` gate printed `TOTAL 48 stmts … 95%`, exit 0,
with a 404-LOC module simply absent. Both floors also carry unusable slack — 93% vs 82% and 83% vs
47%.

#### What to do
1. Add `[tool.coverage.run] source = ["tools", "references"]` to `pyproject.toml` so an unimported
   module reports 0%.
2. Re-measure both gates on the full suite and re-floor to (actual − 2 points), matching the
   Node-side ratchet logic. Update the two `--fail-under` values in `.github/workflows/tests.yml`.
3. Verify the fix by re-running the report's own probe: with `test_probe_runner.py` excluded, the
   `tools/*` gate must now **fail**.

CLAUDE.md mirrors both floors at :177-178. `CLAUDE.md` is owned by workstream F this round, so the
mirror is updated by `IMPL-17` at integration — do not edit it here.

#### Scope
- Files: `pyproject.toml`, `.github/workflows/tests.yml`

#### Definition of Done
- [ ] `coverage report --include='tools/*'` lists `probe_runner.py` even when its tests do not run
- [ ] with `-p 'test_[!p]*.py'`, the `tools/*` gate exits **non-zero**
- [ ] both floors equal the freshly measured actual minus 2 points, and the measured actuals are
      recorded in the implementation report
- [ ] the full documented gate list passes at the new floors

#### Revert probe
Revert the `[tool.coverage.run]` block. The predicted reddened set is empty at the unit level —
declare a **green control** and state what it demonstrates: the floors alone cannot detect a module
leaving the denominator, which is precisely why the config change and not the floors is the fix.
Pair it with the explicit exclusion re-run recorded above as the measurement that does move.

#### Edge cases
- `source` must not pull `tests/` or `design-prototype/` into the Python denominator.
- `references/` holds exactly one `.py`; confirm no new file silently enters the floor.

#### Test scenarios
- **Integration:** full-suite coverage run at the new floors; exclusion run must fail.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-9: The CI guard base must never be a single commit

**Source:** `docs/audits/code-review-report-v11.md#CR-25`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — build and CI configuration
**Reasoning tier:** standard

#### Context
`.github/workflows/tests.yml:39` falls back to `base="HEAD^"` for every event that is not a push with
a reachable `github.event.before` — `workflow_dispatch`, a new branch's first push, any push after a
force-push. On those runs the immutability guard inspects only the last commit. The report's probe
deleted a `critical` finding row in commit 1, pushed an unrelated commit 2, and `--base "HEAD^"`
returned `ok`, exit 0, with the finding gone.

#### What to do
1. Use `${{ github.event.pull_request.base.sha }}` for pull-request events.
2. For the remaining cases use `git merge-base origin/main HEAD` (fetching enough history for it to
   resolve).
3. Remove the single-commit fallback entirely — if no base can be resolved, fail the step rather
   than inspecting one commit.
4. Note the interaction with `IMPL-4`: the step must never emit an empty `base` output.

#### Scope
- Files: `.github/workflows/tests.yml`

#### Definition of Done
- [ ] no code path can set the guard base to `HEAD^`
- [ ] PR runs use the PR base SHA; push/dispatch runs use the merge-base
- [ ] an unresolvable base fails the job with a clear message
- [ ] the workflow's checkout fetches enough depth for `merge-base` to resolve

#### Revert probe
Not applicable at the unit level — this file has no test harness. **Declare it explicitly** in the
implementation report as text shipping without an executable guard (CLAUDE.md's sixth shape), and
record why: the workflow is exercised only by CI itself. Compensate by recording the two-commit
tampering scenario run at tool level against the new base expression.

#### Edge cases
- A shallow clone where `merge-base` cannot resolve — must fail loudly, not fall back.
- A push directly to `main`, where `origin/main` and `HEAD` share the tip.

#### Test scenarios
- **Integration:** reproduce the report's two-commit tampering probe locally and confirm the base the
  new expression computes yields exit 1.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Replace the stale inlined headroom figure with the command, and re-floor `review`

**Source:** `docs/audits/code-review-report-v11.md#CR-34`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
CLAUDE.md's context-budget gotcha instructs sizing additions against "`review`'s headroom (2,801 B at
`4e1ab9b`)". The live headroom is **316 B** — measured again at plan time. The gotcha ends with
"measure with `invocation_bytes()` rather than trusting a recorded rationale", advice its own inlined
figure does not follow. Following it as written breaches the ceiling and reddens
`test_no_invocation_exceeds_its_family_ceiling`.

#### What to do
1. In CLAUDE.md, replace the inlined byte figure with the command that produces it. The gotcha's
   substance — that `review` is the binding family and `design`'s headroom is irrelevant — stays.
2. Re-floor the `review` ceiling in `tests/fixtures/context-budget.json` to **62,000 B**, the value
   the fixture's own `headroom_rule` gives for today's maximum (55,684 × 1.10 = 61,252.4, rounded up
   to the next 1,000 B). Record the reason in the family's `rationale`, as the fixture requires.
3. Add the contract assertion in this same card: the gotcha must name the command and must not carry
   an inlined headroom byte literal. Without it this is text shipping unguarded — the shape CLAUDE.md
   records as the sixth and hardest to catch.

**Operator note, stated not assumed:** after `IMPL-11` lands, `review`'s measured maximum becomes
58,242 B, so a 62,000 B ceiling leaves 3,758 B — a 6.5% margin where the fixture's `headroom_rule`
asks for 10% (which would be 65,000 B). 62,000 B is the figure the operator named and it breaches
nothing; the narrower margin is recorded here rather than silently widened.

#### Scope
- Files: `CLAUDE.md`, `tests/fixtures/context-budget.json`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] the gotcha names the `invocation_bytes()` command and carries no inlined headroom figure
- [ ] `review` ceiling is 62,000 B with a rationale naming the arithmetic and the reason
- [ ] a new assertion fails if an inlined headroom byte literal returns to that gotcha
- [ ] `test_no_invocation_exceeds_its_family_ceiling` and
      `test_the_recorded_family_maximum_matches_a_live_remeasure` both pass

#### Revert probe
Revert the ceiling to 56,000 B **and** re-inline the stale figure in the gotcha. Predicted reddened
set: the new gotcha assertion by name. (The ceiling half alone reddens nothing until `IMPL-11`
lands — say so, rather than implying one probe covers both halves.)

#### Edge cases
- `measured_max_bytes` is byte-exact-asserted; if any mandatory-path file moves in this round, this
  card re-measures and rewrites it too.

#### Test scenarios
- **Unit:** the gotcha assertion over a fixture text with and without an inlined figure.

#### Dependencies
- Blocked by: none
- **Blocks: IMPL-11** — hard, measured: without the re-floor, `IMPL-11` breaches by 2,242 B.

---

### IMPL-11: Wire the untrusted-content boundary into every skill that reads what it did not author

**Source:** `docs/audits/code-review-report-v11.md#CR-04`
**Severity/Priority:** ❌ critical
**Workstream:** F — instructions and contracts
**Reasoning tier:** high

#### Context
`references/untrusted-content.md` declares itself the shared boundary for every skill that opens
content it did not author and names "a repository you are auditing" first among its sources. Ten of
twenty skills cite it — and the three code-review skills, `product-review`, `learn-project`,
`kickstart`, the three delivery skills and `session-wrap-up` are all absent, while `merge-reviews`,
which reads only in-workspace reports, cites it. A review of a third-party repository fans agents
over attacker-authorable content with no data-not-commands instruction. v10's `CR-10` fixed the two
vault readers it found and never asked the general question — which is exactly why the sweep, not the
citations, is the deliverable here.

#### What to do
1. Write the discovery-derived predicate first, in the `version_display_defects` shape: a skill whose
   procedure reads a path it did not author must cite the boundary on its **mandatory** path. Let the
   predicate name the set; do not hand-list it.
2. Cite the boundary in every skill the predicate names. The finding's own list is the expected
   floor: `extended-code-review`, `redo-code-review`, `latest-changes-review`, `product-review`,
   `learn-project`, `impl-guide`, `start-impl`, `impl-verify`. If the predicate also names
   `kickstart` or `session-wrap-up`, cite them too and record it; if it excludes them, record why.
3. Re-measure every affected family live with `invocation_bytes()` and rewrite
   `tests/fixtures/context-budget.json`. Measured at plan time: `extended-code-review` → 58,242 B
   (needs `IMPL-10`'s 62,000 B ceiling), `start-impl` → 77,105 B against 78,000 B.
4. The sweep must fail in both directions — deleting a citation must redden it. Deleting the single
   live citation is green today, which is how the wiring stayed invisible.

#### Scope
- Files: the SKILL.md of every skill the predicate names, `tests/test_skill_behaviour.py`,
  `tests/fixtures/context-budget.json`

#### Definition of Done
- [ ] `grep -l "untrusted-content" */SKILL.md | wc -l` rises from 10 to at least 18
- [ ] a sweep test derives the obligated set from the skills' own procedures and fails when any
      obligated skill drops the citation
- [ ] every citation is on the **mandatory** path (`mandatory_references()` counts it)
- [ ] no family breaches its ceiling; `context-budget.json` matches a live re-measure byte-exactly
- [ ] each cite is one line — the per-file 30,000 B target and the per-invocation ceiling both hold

#### Revert probe
Delete the citation from one obligated skill. Predicted reddened set: the new sweep test name.
Second probe: revert `IMPL-10`'s ceiling to 56,000 B → predicted reddened set includes
`test_no_invocation_exceeds_its_family_ceiling`.

#### Edge cases
- A skill citing the boundary only inside a conditional branch does not satisfy the predicate.
- `merge-reviews` already cites it and must stay cited even if the predicate does not name it.

#### Test scenarios
- **Unit:** the predicate over a synthetic skill text that reads an external path without citing.
- **Integration:** full budget re-measure across all five families.

#### Dependencies
- Blocked by: **IMPL-10**
- Blocks: nothing

---

### IMPL-12: Every documented report template must pass the check its own skill mandates

**Source:** `docs/audits/code-review-report-v11.md#CR-05`
**Severity/Priority:** ❌ critical
**Workstream:** F — instructions and contracts
**Reasoning tier:** high

#### Context
Four documented templates emit more `## Findings` rows than `## Expected effects` rows, so a report
written from them fails the lossless check the same skill mandates: `extended-code-review:92`,
`latest-changes-review:144` (3 vs 1), `product-review:179` (2 vs 1), `vault-review:370` (3 vs 1).
`DocumentedTemplateTests` reads a literal `TEMPLATE_SKILLS = ("impl-guide","start-impl","impl-verify")`
— 3 of 10 emitters, and 2 of those 3 are not emitters at all. CLAUDE.md already records this exact
shape as fixed for `impl-verify`; it was reproduced in four skills the test does not cover.

#### What to do
1. Widen `TEMPLATE_SKILLS` to the **union** of the current tuple and `findings_emitters()` —
   measured at plan time: `findings_emitters()` returns 10 skills and does **not** include
   `impl-guide` or `start-impl`, so a replacement would silently drop two delivery templates.
2. Run the widened sweep and fix **every** template it reddens, not only the four named. Add the
   missing `## Expected effects` rows — one per documented finding.
3. Add `TEMPLATE_SUBSTITUTIONS` entries for any newly covered template that self-references its own
   report path, or the materialized fixture path makes every row read as another report's effect.
4. Keep the `### IMPL-nn:` colon rule intact: a template that discusses a card writes `### IMPL-nn —`.

#### Scope
- Files: `tests/test_lightweight_contract.py`, the SKILL.md of every skill the widened sweep reddens
  (known: `extended-code-review`, `latest-changes-review`, `product-review`, `vault-review`)

#### Definition of Done
- [ ] `TEMPLATE_SKILLS` is derived, not literal, and covers all 10 emitters plus the delivery three
- [ ] every documented template materializes and passes `check` with exit 0
- [ ] the four named templates carry one `## Expected effects` row per documented finding
- [ ] `vault-review/SKILL.md` stays under the 30,000 B target (it has 446 B of headroom)
- [ ] full Python suite green; budget re-measured if any SKILL.md grew

#### Revert probe
Revert `TEMPLATE_SKILLS` to the literal three-tuple. Predicted reddened set: none at the unit level
once the templates are fixed — so **declare a green control** stating what it demonstrates (the
literal tuple is invisible to the suite, which is the finding), and pair it with the inverse probe
that carries the signal: re-break one fixed template's row count and confirm the widened sweep
reddens by name.

#### Edge cases
- A template with no `## Findings` rows at all needs no effects rows; do not manufacture one.
- The eleventh emitter must be covered the moment it exists — that is the point of deriving.

#### Test scenarios
- **Unit:** materialize each documented template and run `parse_artifact` + the effects check.

#### Dependencies
- Blocked by: none (independent of IMPL-11; both are workstream F and run sequentially)
- Blocks: nothing

---

### IMPL-13: `impl-verify`'s downgrade vocabulary must equal the guard's

**Source:** `docs/audits/code-review-report-v11.md#CR-26`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
`impl-verify/SKILL.md:103` requires an `IV-nn` row for a downgrade to "`failed`/`blocked`". The shared
contract and the guard both use `{"failed","partial","blocked"}`. An agent following the skill
literally omits the row for a `partial` downgrade and produces a report that fails the check the same
skill mandates 233 lines later. CLAUDE.md states the rule correctly; only this restatement is narrow.

#### What to do
1. Fix the vocabulary to `failed`/`partial`/`blocked`, or replace the restatement with a citation of
   the shared contract — prefer whichever leaves fewer copies of the rule.
2. Assert it: the outcome words in the skill's restatement must equal the guard's downgrade set read
   from source, the way `guard_outcome_vocabularies()` (`tests/test_skill_behaviour.py:328`) already
   does elsewhere.

#### Scope
- Files: `impl-verify/SKILL.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] the restatement names all three downgrade outcomes, or cites the contract instead
- [ ] an assertion compares the skill's words to the guard's set read from the AST and fails on drift
- [ ] full Python suite green

#### Revert probe
Revert the vocabulary to `failed`/`blocked`. Predicted reddened set: the new vocabulary-equality test
name.

#### Edge cases
- `not checked` is an abstention and must not enter the set.

#### Test scenarios
- **Unit:** the assertion against a mutated skill text missing `partial`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-14: `EFF-nn` belongs in the shared ID vocabulary

**Source:** `docs/audits/code-review-report-v11.md#CR-30`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
`references/review-lifecycle.md:31` enumerates the stable-ID vocabulary as
`CR/LCR/PR/UX/CONV/LEG/VAULT/IV/OP` — `EFF-nn` is absent, though the guard's `FINDING_TOKEN` accepts
it, `outcome-review/SKILL.md:18` mandates it, and CLAUDE.md documents it. An author reading the file
every workflow skill is told to follow first concludes `EFF-nn` creates no identity. The same stale
list is restated at `references/conversion-review-modes.md:16`, where it is the premise of the
documented `HAND-nn` exclusion.

#### What to do
1. Add `EFF-nn` to both lists.
2. Derive the enumeration from `FINDING_TOKEN` in a contract test, the way `guard_outcome_vocabularies()`
   already reads the outcome sets out of the guard's AST — so the next token added to the guard fails
   the test instead of drifting.
3. `references/review-lifecycle.md` sits on 16 skills' mandatory path: re-measure and rewrite
   `context-budget.json` in this round if this is the last mandatory-path edit of the round.

#### Scope
- Files: `references/review-lifecycle.md`, `references/conversion-review-modes.md`,
  `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] `grep -c "EFF" references/review-lifecycle.md` rises above 0
- [ ] both lists enumerate the same tokens the guard accepts
- [ ] a test derives the list from `FINDING_TOKEN` and fails when the guard gains a token the
      contract does not name
- [ ] the `HAND-nn` exclusion paragraph still reads correctly with `EFF` added
- [ ] full Python suite green

#### Revert probe
Remove `EFF` from `references/review-lifecycle.md`'s list. Predicted reddened set: the new derivation
test name.

#### Edge cases
- `HAND-nn` is deliberately outside `FINDING_TOKEN`; the derivation must not pull it in.

#### Test scenarios
- **Unit:** the derivation against a `FINDING_TOKEN` gaining a synthetic token.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-15: The skill that mints `OP-nn` reports must carry the effects obligation

**Source:** `docs/audits/code-review-report-v11.md#CR-31`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** standard

#### Context
`impl-guide` Step 1.1 instructs saving `operator-findings-YYYYMMDD-HHMM.md` with one `OP-nn` row per
actionable item. That report mints findings, so `references/review-lifecycle.md:126` binds it to one
`## Expected effects` row per finding. `impl-guide` mentions "Expected effects" zero times, and
`tests/test_skill_behaviour.py:1378` explicitly asserts it is a card-only skill never asked for the
section. The guard's check is presence-gated, so the resulting report ships defective and `check`
exits 0 — and `outcome-review` then classifies exactly that report as class C. The toolkit's most
common entry point for conversation-born findings manufactures the defect its own effect-measurement
skill exists to catch.

#### What to do
1. Give Step 1.1 an explicit `## Expected effects` obligation for the report it writes — one row per
   `OP-nn`, in the shape the shared contract already fixes.
2. Key the card-only sweep on **the report a skill instructs writing**, not on the template it
   documents for itself; narrowing
   `test_a_card_only_skill_is_never_asked_for_expected_effects` to `start-impl` alone is the
   acceptable fallback if the keyed predicate proves ambiguous. Record which was chosen and why.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] `grep -c "Expected effects" impl-guide/SKILL.md` rises above 0
- [ ] the obligation is on the mandatory path of Step 1.1, not an aside
- [ ] the card-only assertion no longer contradicts it, and still protects `start-impl`
- [ ] full Python suite green

#### Revert probe
Remove the obligation from Step 1.1. Predicted reddened set: the reworked card-only/obligation test
name(s).

#### Edge cases
- `impl-guide` still writes no effects section for the **guide** it emits — a guide mints no
  findings. Only the operator-findings report is in scope.

#### Test scenarios
- **Unit:** the predicate over `impl-guide` and `start-impl` texts.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-16: An `outcome-review` run that was not eligible must leave a trace the graph can see

**Source:** `docs/audits/code-review-report-v11.md#CR-38`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — instructions and contracts
**Reasoning tier:** high

#### Context
`outcome-review` has run twice and measured zero effects both times. Both deferred because their
source findings were still open, wrote `Scope: none`, and nothing downstream references them.
`outcome-review/SKILL.md:318` gives one Handoff shape to two semantically opposite outcomes — "every
observable moved" and "nothing was eligible to measure yet" — and the distinction survived only as
prose, which is exactly where this toolkit says state must not live. Consequence: `open` reports 0
while work is owed, and that open **set** is the progress measure `review-cycle`'s termination
contract uses, so an autonomous loop terminates declaring success.

#### What to do
1. Split the two empty cases in the skill's own instructions. "Every observable moved" keeps
   `Scope: none`. "The eligible set was empty" must emit a deferral **row** — a finding whose
   expected effect is that the named source findings have left `open` — so the graph carries the owed
   re-run instead of prose.
2. Prefer this over adding a fifth termination element to `review-cycle`: the deferral row uses the
   emission machinery `outcome-review` already has, adds no registry, and keeps the state in the one
   place the toolkit allows.
3. Add a contract assertion in the same card: the skill's Handoff section must distinguish the two
   cases, and a deferral must be a row rather than prose.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] the skill names both empty cases and gives each its own Handoff shape
- [ ] a not-eligible run is instructed to emit a finding row carrying the owed re-run
- [ ] an assertion fails if the two cases collapse back into one shape
- [ ] `outcome-review` stays inside its family ceiling; budget re-measured if it grew
- [ ] full Python suite green

#### Revert probe
Collapse the two Handoff cases back into one. Predicted reddened set: the new distinction assertion
name.

#### Edge cases
- The deferral row must not close or reopen anything — `outcome-review` mutates no prior outcome.
- A run where some findings are eligible and some are not is a normal partial run, not a deferral.

#### Test scenarios
- **Unit:** the assertion over a skill text with the two cases merged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-17: Integration re-measure of the context budget

**Source:** `docs/audits/code-review-report-v11.md#CR-34`
**Severity/Priority:** ⚠️ medium
**Workstream:** G — integration
**Reasoning tier:** standard

#### Context
`test_the_recorded_family_maximum_matches_a_live_remeasure` asserts `measured_max_bytes` and
`measured_max_skill` **byte-exactly** against a live re-measure. This round moves mandatory-path
files from two different workstreams in the same round — `IMPL-2` edits
`references/review-lifecycle.md` (on 16 skills' path) while `IMPL-11` edits eight or more SKILL.md
files — so no single round-2 agent can leave the fixture correct without racing the other. The
repository's own precedent is a dedicated integration re-measure card; this is it.

#### What to do
1. After every other card has landed, re-measure all five families with `invocation_bytes()` and
   rewrite `measured_max_bytes`, `measured_max_skill` and each moved family's `rationale`, naming
   which card moved which bytes.
2. Update `measured_at_commit` to this round's integration state.
3. Update CLAUDE.md's mirrored coverage floors at :177-178 to `IMPL-8`'s new values, and the
   `## Current state` open-count / audit lines to what this round actually produced.
4. Run the full documented gate list with the round's own report staged (`git add`), because
   `tracked_markdown_records()` reads `git ls-files` and an unstaged report is invisible to the
   content-level gates.

#### Scope
- Files: `tests/fixtures/context-budget.json`, `CLAUDE.md`

#### Definition of Done
- [ ] `test_the_recorded_family_maximum_matches_a_live_remeasure` passes with no family stale
- [ ] `test_no_invocation_exceeds_its_family_ceiling` passes
- [ ] CLAUDE.md's floors match `pyproject.toml` and the workflow
- [ ] every documented gate passes with the round's report staged

#### Revert probe
Not applicable — this card records measurements rather than adding a rule. Declare it as such;
its evidence is the byte-exact test passing against a live re-measure.

#### Edge cases
- If a family's maximum changes **skill**, `measured_max_skill` must move with it.

#### Test scenarios
- **Integration:** full documented gate list, report staged.

#### Dependencies
- Blocked by: every other card
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Discovery-derived obligation sweep for a shared boundary citation | IMPL-11 | `tests/test_skill_behaviour.py` | IMPL-11 |
| Contract enumeration derived from the guard's own token regex | IMPL-14 | `tests/test_skill_behaviour.py` | IMPL-13, IMPL-14 |
| Deferral emitted as a finding row rather than prose | IMPL-16 | `outcome-review/SKILL.md` | IMPL-16 |

Cards that create these run before or alongside nothing that depends on them; `IMPL-13` and `IMPL-14`
share the AST-derivation shape `guard_outcome_vocabularies()` already established.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round, cheapest first — then split by file ownership
inside each round. Each agent below owns exactly the files listed for it; no path is owned by two
agents in the same round, and no agent line carries a tier range.

Workstream F is a **single sequential owner** across both rounds: its cards contend on
`tests/test_skill_behaviour.py`, `tests/test_lightweight_contract.py` and the SKILL.md corpus, and
the `CR-34` → `CR-04` order is a measured hard dependency, not a preference.

### Round 1 — `standard` (parallel)
- **Agent 1 — Workstream A: guard CLI** — IMPL-4 — files: `references/finding_guard.py`,
  `tests/test_finding_guard.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream C: prototype renderer** — IMPL-7 — files:
  `design-prototype/tools/render.js`, its Node tests, `executable-quality-baseline.json` —
  complexity: S — reasoning: standard
- **Agent 3 — Workstream D: build and CI configuration** — IMPL-8, IMPL-9 — files:
  `pyproject.toml`, `.github/workflows/tests.yml` — complexity: S — reasoning: standard
- **Agent 4 — Workstream F: instructions and contracts** — IMPL-10, IMPL-13, IMPL-14, IMPL-15 —
  files: `CLAUDE.md`, `impl-verify/SKILL.md`, `impl-guide/SKILL.md`,
  `references/review-lifecycle.md`, `references/conversion-review-modes.md`,
  `tests/test_skill_behaviour.py`, `tests/fixtures/context-budget.json` — complexity: M —
  reasoning: standard

### Round 2 — `high` (parallel; after Round 1)
- **Agent 1 — Workstream A: guard parser and Git boundary** — IMPL-1, IMPL-2, IMPL-3 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md` —
  complexity: L — reasoning: high
- **Agent 2 — Workstream B: probe runner** — IMPL-5 — files: `tools/probe_runner.py`,
  `tests/test_probe_runner.py` — complexity: M — reasoning: high
- **Agent 3 — Workstream C: prototype refresh pipeline** — IMPL-6 — files:
  `design-prototype/tools/refresh.js`, its Node tests, `executable-quality-baseline.json` —
  complexity: M — reasoning: high
- **Agent 4 — Workstream F: instructions and contracts** — IMPL-11, IMPL-12, IMPL-16 — files: the
  SKILL.md corpus, `tests/test_skill_behaviour.py`, `tests/test_lightweight_contract.py` —
  complexity: L — reasoning: high

`tests/fixtures/context-budget.json` is owned by **nobody** in Round 2. Two agents move
mandatory-path bytes in that round, so `test_the_recorded_family_maximum_matches_a_live_remeasure` is
an **expected red** at the end of Round 2. Both agents record its failure explicitly instead of
editing the fixture; `IMPL-17` closes it. Editing the fixture from within Round 2 is a race, not a
fix.

### Round 3 (sequential) — Integration
- IMPL-17 — re-measure the budget, reconcile CLAUDE.md, run the full documented gate list with the
  round's report staged, and confirm the sixteen scoped refs have left `finding_guard.py open`.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 4 | 7 | M | standard | none |
| 2 | 4 | 7 | L | high | Round 1 |
| 3 | 1 sequential | 3 (IMPL-17 + reconciliation) | S | standard | Round 2 |

No round keeps a mixed-tier bundle; every agent line resolves to one tier, so no uplift is paid and
no round boundary is bought.

## Handoff
- Source: `docs/audits/code-review-report-v11.md`
- Scope: `docs/audits/code-review-report-v11.md#CR-01`, `docs/audits/code-review-report-v11.md#CR-02`, `docs/audits/code-review-report-v11.md#CR-03`, `docs/audits/code-review-report-v11.md#CR-04`, `docs/audits/code-review-report-v11.md#CR-05`, `docs/audits/code-review-report-v11.md#CR-07`, `docs/audits/code-review-report-v11.md#CR-09`, `docs/audits/code-review-report-v11.md#CR-12`, `docs/audits/code-review-report-v11.md#CR-25`, `docs/audits/code-review-report-v11.md#CR-26`, `docs/audits/code-review-report-v11.md#CR-30`, `docs/audits/code-review-report-v11.md#CR-31`, `docs/audits/code-review-report-v11.md#CR-34`, `docs/audits/code-review-report-v11.md#CR-38`, `docs/audits/code-review-report-v11.md#CR-63`, `docs/audits/code-review-report-v11.md#CR-64`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`
