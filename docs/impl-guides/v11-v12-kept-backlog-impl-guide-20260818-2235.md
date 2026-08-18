# Implementation Guide — the kept v11/v12 backlog, and two IVs emitted while it was planned

**Toolkit version:** 9.0.0
**Source:** `docs/audits/code-review-report-v11.md`
**Source:** `docs/audits/code-review-report-v12.md`
**Source:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md`
**Source:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`
**Generated:** 2026-08-18 22:35:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope and triage

Thirty-seven cards over **39 finding refs**. Thirty-five of them, over 37 refs, come from the v11/v12
backlog by an explicit operator
triage recorded in `docs/audits/operator-decisions-20260818-2130-v11-v12-backlog.md`. That report
closed 45 refs by decision row — 14 `landed`, 31 `rejected` — on a value test the operator stated in
their own words: keep what buys business capability, maintainability, economy or performance, and
drop what is only technical self-indulgence. These 37 are what survived it.

Every one of the 37 was then re-grounded against the working tree at `3cdd818` before it was carded.
That step is not ceremony: **six of the 37 had changed shape since emission**, and two of those six
would have produced a card that reddens a committed test if written from the finding's own
recommendation. Each card below states what is still true, and the six say so explicitly.

### What the re-grounding changed

- `v12#CR-39` and `v11#CR-54` both recommend adding `Bash(python3 tools/probe_runner.py*)` to
  `.claude/settings.json`. A landed contract test,
  `test_active_agent_permission_files_reject_direct_probe_runner_approvals`, **forbids** exactly that
  entry. The admissible half of both remedies is the other one nobody noticed: the template
  `references/baseline-allowlist.md`, handed to every new project, still carries neither `coverage`
  nor `shellcheck` in Tier 2 and no `## NOT included` line for `probe_runner.py`. IMPL-06 does that
  half and records the forbidden half as decided against.
- `v11#CR-28`'s own body is **done** — the allowlist no longer carries `Bash(cp *)`, `Bash(cd *)` or
  `Bash(find *)`. It stays open only because `IMPL-10` of the `20260805-0805` guide was downgraded to
  `partial` by that round's `IV-01`, for the guard the card added rather than for the allowlist. That
  guard is the same subject as `v12#CR-26`, so the two are one card (IMPL-05).
- `v12#CR-25`'s doctor half is genuinely fixed; two named sites are not. The card carries only the
  residue.
- `v11#CR-75`'s `init` catch has been substantially repaired and must not be re-carded; only the
  orphan-marker swallow remains.
- `v12#CR-16`'s first half is satisfied by a rewrite of `review-cycle/SKILL.md`; the intact half is
  far more expensive than the finding admits, because `review-cycle` sits **27 bytes** under the
  `delivery` family ceiling and **46 bytes** under the payload target. IMPL-09 states the measured
  escape.

### Readings, not line ranges

Each card carries a **Reading at guide time**: a single-line command, measured on `3cdd818` on
2026-08-18, with its exact output. All 37 were executed as written before this guide was saved. None
is pinned to an absolute line range — the failure mode `EFF-02` of the 2146 review measured, where an
observable watched lines the round's own edits had moved and returned a value byte-identical to the
one recorded at emission.

One of the 37 findings carries a **defective** expected-effect row in its own report:
`v11#CR-74`'s `Read how` is line-pinned into `run-node-coverage.js`. That report is committed and
immutable, so the row is not edited. IMPL-30 carries the re-anchored reading, and `outcome-review`
will see the original row for what it is.

### The two refs that are not from the backlog

`IMPL-36` and `IMPL-37` carry two `IV-01` findings emitted by the two independent verifications that
closed the previous cycle's repair round, while this guide was being written. Both name `holistic` as
their source, so neither is a target IV and neither blocks a same-guide repair — but both are open at
medium, and both are about the toolkit's own integrity rather than a product surface.

They are carded **here, from construction**, rather than in a later cycle. That is the lesson the
first cycle paid for: the executable oracle refused two operator-approved refs because
`target_subset ⊆ O(n)` cannot hold for a ref that did not exist when the cycle was constructed. A ref
admitted at construction costs nothing; the same ref admitted later costs a scope gate and a
re-plan.

### What this guide does not do

It does not touch the eight v11/v12 refs left open outside it. Five (`v11#CR-72`, `#CR-73`,
`#CR-76`, `#CR-77`, `v12#CR-20`) are routed to `outcome-review` as expected-effect defects rather
than to a card. Three (`v11#CR-17`, `#CR-29`, `#CR-65`) are held open by `partial` cards on
`docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md` and close through the
documented re-measurement path, not through a card here — see the execution plan.

---

### IMPL-01: Refuse a card verified by the guide that mints it

**Source:** `docs/audits/code-review-report-v12.md#CR-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — lifecycle guard core
**Reasoning tier:** high
**Complexity:** M
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Context

`CR-08` (v12): Live, reproduced exactly, and the highest-value ref here. A single
`docs/impl-guides/guide.md` that mints `### IMPL-01:` with `**Source:** `CR-01` of
`docs/audits/review.md`` and also carries a `## Card verification` row `| `IMPL-01` of
`docs/impl-guides/guide.md` | verified | … |` yields `check` -> `ok (1 findings, 1 cards, 0
open)`, exit 0, and `open` -> `open findings: 0 / 1`. No implementation report and no second
artifact exist.

#### Definition of done

- A `## Card verification` row whose card ref resolves to a card minted in the same artifact
  appends an error to `artifact.errors` that names that artifact's path.
- The same rule applies to `## Card results` for a card the same file mints, and the test asserts
  both headings.
- The refused row records no outcome: `GUARD.open_findings(GUARD.analyze(root))` still returns the
  finding as open, and `check` exits 1 rather than 0.
- `python3 references/finding_guard.py check --root . --base HEAD` still passes on this
  repository's own 595 tracked lifecycle artifacts (I verified none currently self-verifies, so
  this must stay green).
- The documented templates still pass `DocumentedTemplateTests` — `impl-verify/SKILL.md` uses
  colon-free `### IMPL-1 — …` headings and mints no cards, and `impl-guide/SKILL.md` carries no
  outcome table, so neither should regress.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` passes, and
  `ruff format --check`, `ruff check`, `mypy` are clean.
- The round's own new report is `git add`-staged before the full suite is re-run, per the
  repository's staged-artifact gate rule.

#### Pattern to copy

references/finding_guard.py::_parse_decisions — the `DECISION_HEADING in lines and not
artifact.path.startswith(DECISION_ROOT)` refusal at the top of the function: it appends an error
naming the offending path, states the repair in the message, and returns without recording
anything. Its docstring paragraph beginning 'The section is legal only in a report under
`docs/audits/`' is the exact …

#### Where the test goes

tests/test_finding_guard.py

#### Reading at guide time

`CR-08` — run:

```bash
python3 -c "$(printf '%s\n' 'import subprocess,sys,tempfile,pathlib' 'R=pathlib.Path(tempfile.mkdtemp())' '(R/"docs/audits").mkdir(parents=True)' '(R/"docs/impl-guides").mkdir(parents=True)' '(R/"docs/audits/review.md").write_text("# R\n\n## Findings\n| ID | Severity | Problem |\n|---|---|---|\n| CR-01 | critical | first |\n\n## Handoff\n- Source: `op`\n- Scope: `CR-01`\n- State: `reviewed`\n- Evidence: `none`\n- Next: `/impl-guide docs/audits/review.md`\n")' '(R/"docs/impl-guides/guide.md").write_text("# G\n\n### IMPL-01: First\n**Source:** `docs/audits/review.md#CR-01`\n\n## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n| `docs/impl-guides/guide.md#IMPL-01` | verified | self |\n\n## Handoff\n- Source: `docs/audits/review.md`\n- Scope: `docs/audits/review.md#CR-01`\n- State: `verified`\n- Evidence: `none`\n- Next: `none`\n")' 'r=subprocess.run([sys.executable,"references/finding_guard.py","open","--root",str(R)],capture_output=True,text=True)' 'print("a guide that verifies its own card:", r.stdout.splitlines()[0], "| rc", r.returncode, "| stderr", (r.stderr.strip().splitlines() or ["(none)"])[0][:60])')"
```

Measured 2026-08-18 on `3cdd818`: `a guide that verifies its own card: open findings: 0 / 1 | rc 0
| stderr (none)`

#### Risks measured during planning

- DEADLOCK CHECK — I already ran it: no committed artifact under `docs/audits` or
  `docs/impl-guides` (595 markdown files) both mints an `### IMPL-nn:` card and carries a
  self-referencing `## Card results`/`## Card verification` row. Committed artifacts are
  immutable, so had one existed the new …
- The `analyze`-level coverage check (`Card verification must cover every card in {guide}`)
  derives `verification_guides` from `artifact.verifications`. If the refused rows are dropped
  from `artifact.verifications`, a self-verifying guide will produce the new error only — verify
  the message set, and …

---

### IMPL-02: Read a card's sources from its `**Source:**` field, not from its whole body

**Source:** `docs/audits/code-review-report-v12.md#CR-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — lifecycle guard core
**Reasoning tier:** standard
**Complexity:** M
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Context

`CR-07` (v12): Confirmed, and it is latent rather than live — which I re-measured rather than
taking on trust. `_parse_cards` in `references/finding_guard.py` still builds `sources` from
`_extract_refs(segment)` over the whole card body between one `### IMPL-nn:` heading and the next
`##`/`###` line, filtered only by `FINDING_ID.fullmatch`. The contract in
`references/review-lifecycle.md` under `## Canonical rows` still presents a card's sources as the
`**Source:**` bullet with soft-wrap continuation.

#### Definition of done

- `_parse_cards` derives a card's planned sources only from lines whose text is the `**Source:**`
  field (plus its soft-wrap continuation lines, per `references/review-lifecycle.md`'s `` `#CR-02`
  `` continuation rule), or applies the `_naming_mentions` residue test to that line — not from
  the whole card segment.
- A card whose body mentions ``CR-05` of `docs/audits/review.md`` in prose outside `**Source:**`
  does not plan `CR-05`; after that card is marked `verified`, `finding_guard.py open` still lists
  `CR-05` and reports `1 / 2` rather than `0 / 2`.
- A card whose `**Source:**` line uses the abbreviated continuation form (`**Source:** ``CR-01` of
  `docs/audits/review.md``, `#CR-02``) still plans both findings, soft-wrapped across two source
  lines as well as on one.
- A card with no `**Source:**` field at all still produces the existing `has no exact source
  finding reference` error rather than silently planning nothing.
- `python3 references/finding_guard.py check --root . --base HEAD` is green on this repository
  after the change, and the branch-coverage floor for `references/finding_guard.py`
  (`--fail-under=91`) still passes.

#### Pattern to copy

references/finding_guard.py::_naming_mentions — this is the identical over-broad read already
fixed for the reopening direction, and its docstring says so explicitly ("Reading the whole row
instead let an incidental mention anywhere in it license reopening a `verified` card"). Its
residue rule (`_reader_visible` → `_drop_quoted` → `_scan_refs` → blank every ref and bare ID →
refuse if a …

#### Where the test goes

tests/test_finding_guard.py, in `FindingGuardTests`. Convention read from its neighbours: define
the artifact bodies as module-level triple-quoted constants next to `SOURCE`, `GUIDE`,
`VERIFICATION`, `OUTSIDE_MENTION` and `SCOPE_MISMATCH_GUIDE` (each carrying a comment naming the
finding it reproduces, as `SCOPE_MISMATCH_GUIDE`'s "OP-02's own shape" comment does); write them
into a …

#### Reading at guide time

`CR-07` — run:

```bash
python3 -c "$(printf '%s\n' 'import subprocess,sys,tempfile,pathlib' 'R=pathlib.Path(tempfile.mkdtemp())' '(R/"docs/audits").mkdir(parents=True)' '(R/"docs/impl-guides").mkdir(parents=True)' '(R/"docs/audits/review.md").write_text("# R\n\n## Findings\n| ID | Severity | Problem |\n|---|---|---|\n| CR-01 | critical | first |\n| CR-02 | medium | second |\n\n## Handoff\n- Source: `op`\n- Scope: `CR-01, CR-02`\n- State: `reviewed`\n- Evidence: `none`\n- Next: `/impl-guide docs/audits/review.md`\n")' '(R/"docs/impl-guides/g.md").write_text("# G\n\n### IMPL-01: First\n**Source:** `docs/audits/review.md#CR-01`\n\nThis card deliberately does not address `docs/audits/review.md#CR-02`.\n\n## Handoff\n- Source: `docs/audits/review.md`\n- Scope: `docs/audits/review.md#{CR-01,CR-02}`\n- State: `planned`\n- Evidence: `none`\n- Next: `/start-impl`\n")' 'r=subprocess.run([sys.executable,"references/finding_guard.py","open","--root",str(R)],capture_output=True,text=True)' 'print([l.split(chr(124))[5].strip() for l in r.stdout.splitlines() if "#CR-02" in l])')"
```

Measured 2026-08-18 on `3cdd818`: `['`IMPL-01` of `docs/impl-guides/g.md`'] — the card that
disclaims CR-02 is credited with planning it; the fixed value is ['no guide']`

#### Risks measured during planning

- Blast radius on an immutable corpus is the real risk, and I measured it away: 891 cards, 0 with
  sources living only outside `**Source:**`. But my sweep approximated the continuation rule with
  a heuristic (stop at a blank line or a line starting `**`/`-`/`|`/`#`/`*`); the implementation
  must use the …
- `## Handoff` also carries a `Source:` field. Card segments end at the next `##`, so Handoff is
  outside them today — but a selector matching `Source:` too loosely (e.g. not requiring the
  `**Source:**` bold form at line start) would start reading Handoff refs into the last card of
  guides where the …

---

### IMPL-03: Name a case-variant finding ID instead of silently dropping it

**Source:** `docs/audits/code-review-report-v11.md#CR-55`
**Severity/Priority:** 💡 low
**Workstream:** A — lifecycle guard core
**Reasoning tier:** standard
**Complexity:** S
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Context

`CR-55` (v11): Shape confirmed and reproduced exactly. `FINDING_TOKEN` and therefore `FINDING_ID`
are plain case-sensitive patterns at references/finding_guard.py:78-79, and `_parse_findings`
gates identity on `if not FINDING_ID.fullmatch(cells[0]): … continue` — that `continue` is shared
with the header-row branch, so a lowercase first cell is treated as prose and dropped without a
word. `ANY_ID` is built from the same token, so the Handoff `Scope` cross-check sees nothing to
complain about either.

#### Definition of done

- A first cell inside a `## Findings` section that matches the finding-token shape
  case-insensitively but does not match `FINDING_ID` produces an entry in `artifact.errors` naming
  that cell, and `check` exits non-zero.
- The message names every offending cell it found, derived from the collected set — no count, no
  truncation to the first one.
- A correctly-cased row beside the offending one still enters `artifact.findings` unchanged,
  asserted as a control in the same test.
- The check is scoped to the row's own first cell: `**CR-07**`, quoted-block tables, header rows,
  and separator lines behave exactly as they do today, each asserted.
- `python3 references/finding_guard.py check --root . --base HEAD` still exits 0 on this
  repository — the sweep says no tracked report trips the new check, and a regression here
  deadlocks against the immutability guard with no legal repair.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` passes with
  the new branch covered.
- `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` clean.

#### Pattern to copy

/Users/botmateusz/workspaces/claude/claude-skills/references/finding_guard.py::_parse_findings —
the duplicate-row check at the end of that same function is the exact shape to copy: derive the
offending set from the parsed rows, and if it is non-empty append one `artifact.errors` entry
naming every offender (`f"duplicate finding rows: {', '.join(duplicates)}"`). Emit the case-shaped
rows the same …

#### Where the test goes

/Users/botmateusz/workspaces/claude/claude-skills/tests/test_finding_guard.py, in
`FindingGuardTests`. Neighbour convention (read `test_a_quoted_findings_table_mints_no_identity`
and `test_an_inline_hidden_verification_closes_nothing_but_a_visible_ref_beside_it_does`): open a
`tempfile.TemporaryDirectory()`, write fixtures with the class's `self.write(root, relative_path,
text)` helper, call …

#### Reading at guide time

`CR-55` — run:

```bash
python3 -c "$(printf '%s\n' 'import subprocess,sys,tempfile,pathlib' 'R=pathlib.Path(tempfile.mkdtemp())' '(R/"docs/audits").mkdir(parents=True)' '(R/"docs/audits/review.md").write_text("# R\n\n## Findings\n| ID | Severity | Problem |\n|---|---|---|\n| CR-01 | critical | first |\n| cr-07 | medium | lowercase |\n\n## Handoff\n- Source: `op`\n- Scope: `CR-01, cr-07`\n- State: `reviewed`\n- Evidence: `none`\n- Next: `/impl-guide docs/audits/review.md`\n")' 'r=subprocess.run([sys.executable,"references/finding_guard.py","open","--root",str(R)],capture_output=True,text=True)' 'print(r.stdout.splitlines()[0], "| cr-07 named anywhere:", ("cr-07" in r.stdout+r.stderr))')"
```

Measured 2026-08-18 on `3cdd818`: `open findings: 1 / 1 | cr-07 named anywhere: False`

#### Risks measured during planning

- The one way this fix becomes unfixable is a false positive on an already-committed, immutable
  report — the guard would then refuse forever with no legal repair. I measured the corpus at 0
  such rows, but the card must re-run that sweep against the tree it lands on, because a report
  committed between …
- Widening the check beyond the row's own first cell (for example to the Handoff `Scope` or to any
  cell) multiplies false-positive surface with no measured benefit; the finding scopes it
  deliberately.

---

### IMPL-04: Give `analyze` a contract and one decision-mutation point

**Source:** `docs/audits/code-review-report-v11.md#CR-39`
**Severity/Priority:** 💡 low
**Workstream:** A — lifecycle guard core
**Reasoning tier:** standard
**Complexity:** S
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Context

`CR-39` (v11): Live and worse than at emission: `analyze()` is now 133 lines (was 97) and is still
the longest docstring-free function in the module (`_parse_decisions`, 156 lines, carries a
56-line docstring; `_discharge_errors`, 63 lines, carries one). The specific defect the triage
isolated is confirmed by AST: `analyze()` performs the module's only in-place mutation of a parsed
artifact, `artifact.decisions = [...]`, at THREE separate points inside its body — the plain
conflict path, the unresolved-`landed`-commit path, and the discharge-refusal path — each with its
own inline comment restating the same rule ('a refusal …

#### Definition of done

- `ast.get_docstring` on the `analyze` FunctionDef returns a non-empty string that names
  `artifact.decisions`.
- A module-level helper with a docstring mentioning `artifact.decisions` exists and is called from
  `analyze`; the count of `Assign` nodes inside `analyze` whose target is an `Attribute` named
  `decisions` is 0.
- `python3 -m unittest tests.test_finding_guard` is green with no test edited except additions.
- `python3 references/finding_guard.py check --root . --base HEAD` still reports the same open
  count as before the change.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` followed by `python3 -m
  coverage report --include='references/finding_guard.py' --fail-under=91` passes.
- `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` are clean.

#### Pattern to copy

references/finding_guard.py::_discharge_errors — a module-level helper `analyze()` calls, whose
docstring carries the rule the call site cannot show. For the mutation-naming half, its sibling
`references/finding_guard.py::_parse_decisions` shows the house style: the docstring states the
structural reason, not the mechanics.

#### Where the test goes

tests/test_finding_guard.py

#### Reading at guide time

`CR-39` — run:

```bash
python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('references/finding_guard.py').read_text());fn=[n for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name=='analyze'][0];print({'analyze_docstring': bool(ast.get_docstring(fn)), 'inline_decision_mutations': sum(1 for n in ast.walk(fn) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Attribute) and x.attr=='decisions' for x in n.targets))})"
```

Measured 2026-08-18 on `3cdd818`: `{'analyze_docstring': False, 'inline_decision_mutations': 3}`

#### Risks measured during planning

- The three mutation sites are NOT identical: the conflict path strips a set (`ref not in
  set(conflicted)`), the `landed` path strips one ref inside a loop over `artifact.landed`, and
  the discharge path strips one ref inside a loop over `artifact.discharges`. A helper that only
  accepts a single ref, …
- `artifact.decisions` is a list whose ORDER is consumed downstream (`_validate_scope` builds
  `set(artifact.decisions)`, `analyze` iterates it for the missing-finding check). Preserve list
  identity semantics — rebuild in place order, do not switch to a set.

---

### IMPL-05: Derive the destructive-allowlist denylist instead of listing six spellings

**Source:** `docs/audits/code-review-report-v12.md#CR-26`
**Source:** `docs/audits/code-review-report-v11.md#CR-28`
**Severity/Priority:** Repository configuration / standing-approval allowlist
**Workstream:** B — standing-approval allowlist and output profile
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tests/test_lightweight_contract.py`

#### Context

`CR-26` (v12): Confirmed unchanged. `tests/test_lightweight_contract.py` still holds
`DESTRUCTIVE_ALLOWLIST_ENTRIES` as six exact strings (definition near the `# --- the repository's
own standing-approval allowlist (CR-28/CR-29)` banner) and
`AllowlistContractTests.test_no_allowlist_entry_matches_the_documented_destructive_set` still
computes `set(entries) & DESTRUCTIVE_ALLOWLIST_ENTRIES`. It is a denylist of spellings whose
failure message argues about a class.

`CR-28` (v11): **The finding has changed shape since it was emitted.** CR-28's own body is DONE
and must not be re-carded. Its recorded observable returns `[]` today: `.claude/settings.json`
carries neither `Bash(cp *)`, `Bash(cd *)` nor `Bash(find *)`, and the full find/cp/cd prefix
sweep returns exactly the two narrowed shapes `['Bash(find . -name*)','Bash(find .

#### Definition of done

- `tests/test_lightweight_contract.py` defines a `destructive_allowlist_entries(entries)` function
  (sibling to `local_clone_permission_entries` / `direct_probe_runner_permission_entries`) that
  parses each `Bash(...)` entry into command head plus argument prefix, and …
- A named module-level fixture of hostile spellings — at minimum `Bash(git clean*)`, `Bash(git
  checkout*)`, `Bash(rm -rf *)`, `Bash(cp*)`, `Bash(cp -r *)`, `Bash(chmod *)`, `Bash(chown *)`,
  `Bash(mv *)`, `Bash(curl * | sh)`, `Bash(git stash drop *)`, `Bash(git reset --hard*)` — is
  asserted rejected one entry at a time …
- The six original literals in `DESTRUCTIVE_ALLOWLIST_ENTRIES` are retained as positive fixtures
  and are still rejected by the new detector (proving the rewrite is a superset, not a
  replacement).
- Every entry currently present in `.claude/settings.json` and `references/baseline-allowlist.md`
  is asserted admitted by the detector, so the guard is shown to have zero false positives on both
  live corpora.
- `python3 -m unittest tests.test_lightweight_contract.AllowlistContractTests` is green, and the
  full documented gate block (both Python and Node halves) is green with the change staged.
- `DESTRUCTIVE_ALLOWLIST_ENTRIES` no longer exists as a hardcoded literal; the destructive set is
  parsed at test time from `references/baseline-allowlist.md`'s `## NOT included` section (leading
  backticked command of each bullet), through a helper beside `documented_allowlist_entries()`.
- Matching is by command prefix, not exact equality: `Bash(rm -rf *)`, `Bash(rm -rf*)` and
  `Bash(rm -rf /tmp*)` are all caught by the single `rm -rf*` bullet.
- Every near-miss IV-01 recorded as GREEN goes RED when injected into a fixture allowlist:
  `Bash(cp -r *)`, `Bash(find /*)`, `Bash(cd /*)`, `Bash(git stash drop *)` (one extra space).
- A two-way assertion pins the parsed set against the artifact, so a `## NOT included` bullet the
  parser stops matching collapses the subject set and fails rather than silently shrinking the
  sweep.
- The assertion contains no integer literal and no hardcoded command list.
- The mutation sweep lives inside the contract test (not in five fixture-only tests), matching the
  `narrowing_assignments` comment's stated reason.
- Observable below prints `[]`.
- Closure only: a fresh `/impl-verify` on
  `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md` plus its impl
  report writes a new minute-stamped verification report re-measuring `IMPL-10`'s own DoD,
  recording it `verified`. The 20260805-1024 report is not edited and no decision row is written.

#### Pattern to copy

tests/test_lightweight_contract.py::direct_probe_runner_permission_entries (with
tests/test_lightweight_contract.py::DIRECT_PROBE_RUNNER_PERMISSION_PATTERN) — a module-level
compiled pattern plus a function returning the offending subset of an arbitrary `list[str]`,
consumed by a test that builds a `{source}: {entry}` set and asserts it equal to `set()`. Copy
that exactly: add a …

#### Where the test goes

tests/test_lightweight_contract.py, in the existing `AllowlistContractTests` class. Convention
read from its neighbours `test_find_is_narrowed_to_the_used_shapes_in_both_files` and
`test_git_stash_is_narrowed_to_reversible_subcommands_in_both_files`: build a `sources` dict
mapping the literal source name (`".claude/settings.json"` / `"references/baseline-allowlist.md"`)
to …

#### Reading at guide time

`CR-26` — run:

```bash
python3 -c "import sys;sys.path.insert(0,'.');import tests.test_lightweight_contract as T;h=['Bash(git clean*)','Bash(cp -r *)','Bash(chmod *)','Bash(chown *)','Bash(mv *)','Bash(git reset --hard*)','Bash(git stash drop *)'];f=[n for n in dir(T) if 'destructive' in n.lower() and callable(getattr(T,n))];d=(lambda e: getattr(T,f[0])(e)) if f else (lambda e: set(e)&T.DESTRUCTIVE_ALLOWLIST_ENTRIES);print((f[0] if f else 'literal-set'), sum(1 for x in h if not d([x])), 'of', len(h), 'hostile spellings admitted')"
```

Measured 2026-08-18 on `3cdd818`: `literal-set 7 of 7 hostile spellings admitted`

`CR-28` — run:

```bash
python3 -c "$(printf '%s\n' 'import re,pathlib' 'doc=pathlib.Path("references/baseline-allowlist.md").read_text(encoding="utf-8").split("## NOT included",1)[1].split("## How to apply")[0]' 'documented=set()' '[documented.update(re.findall(chr(96)+"([^"+chr(96)+"]+)"+chr(96), l.split(chr(8212))[0])) for l in doc.splitlines() if l.strip().startswith("- "+chr(96))]' 'src=pathlib.Path("tests/test_lightweight_contract.py").read_text(encoding="utf-8")' 'i=src.index("DESTRUCTIVE_ALLOWLIST_ENTRIES")' 'blk=src[i:src.index(chr(125),i)]' 'guarded=set(re.findall(chr(34)+"Bash\\(([^"+chr(34)+"]*)\\)"+chr(34), blk))' 'print("documented-destructive but unguarded:", sorted(d for d in documented if d not in guarded))')"
```

Measured 2026-08-18 on `3cdd818`: `documented-destructive but unguarded: ['git checkout*', 'git
clean*', 'git merge*', 'git push*', 'git reset*', 'npm version*', 'rm -rf*']`

#### Risks measured during planning

- A verb parser must not redden the two files as they stand. I measured this: zero false positives
  across all 118 entries in the two corpora. But the parser has to keep `Bash(find . -name*)` /
  `Bash(find . -type*)` admitted while rejecting bare `Bash(find *)`, and keep `Bash(git stash …
- `Bash(git worktree*)` is currently admitted in both files and covers `git worktree remove
  --force`. It is outside the finding's named verb set; widening the rule to catch it would redden
  a live entry and is scope creep. Say so in the card rather than silently including or excluding
  it.

---

### IMPL-06: Finish the standing-approval remedy in the template every new project gets

**Source:** `docs/audits/code-review-report-v12.md#CR-39`
**Source:** `docs/audits/code-review-report-v11.md#CR-54`
**Severity/Priority:** Standing-approval allowlist coverage
**Workstream:** B — standing-approval allowlist and output profile
**Reasoning tier:** economy
**Complexity:** S
**Files:** `references/baseline-allowlist.md`, `tests/test_lightweight_contract.py`

#### Context

`CR-39` (v12): **The finding has changed shape since it was emitted.** This one is materially
different from what the finding describes, and a card written from its recommendation would be
REJECTED BY A COMMITTED TEST. Current state, measured: `.claude/settings.json` now carries
`Bash(python3 -m coverage*)` and `Bash(shellcheck*)` — two of the three landed. The third,
`Bash(python3 tools/probe_runner.py*)`, is not merely absent: `tests/test_lightweight_contract.py`
defines `DIRECT_PROBE_RUNNER_PERMISSION_PATTERN` and `direct_probe_runner_permission_entries()`,
and `test_active_agent_permission_files_reject_direct_probe_runner_approvals` asserts that no
`.claude/settings*.json` …

`CR-54` (v11): **The finding has changed shape since it was emitted.** **The finding has changed
shape and its remedy as written is now partly wrong.** Two of the three settings entries landed:
`.claude/settings.json` carries `"Bash(python3 -m coverage*)"` (:62) and `"Bash(shellcheck*)"`
(:70). The third is no longer merely absent — it is **actively forbidden** by a landed contract
test,
`tests/test_lightweight_contract.py::AllowlistContractTests::test_active_agent_permission_files_reject_direct_probe_runner_approvals`,
backed by `DIRECT_PROBE_RUNNER_PERMISSION_PATTERN` (:656) which matches wrapper and absolute-path
spellings too. Adding `"Bash(python3 tools/probe_runner.py*)"` as …

#### Definition of done

- `references/baseline-allowlist.md` Tier 2 carries `"Bash(python3 -m coverage*)"` in its Python
  block and `"Bash(shellcheck*)"` (as a shell/cross-stack entry), delivering the half of CR-39
  that named that file and is still undone.
- `references/baseline-allowlist.md` records, in prose an operator reads, that a probe-runner
  approval is deliberately excluded from every tier because the runner mutates tracked files,
  citing the guard
  `tests/test_lightweight_contract.py::test_active_agent_permission_files_reject_direct_probe_runner_approvals`
  by name …
- The existing `direct_probe_runner_permission_entries` detector is applied to
  `documented_allowlist_entries()` as well as to `.claude/settings*.json`, so planting the entry
  in the distributed template is a red suite rather than a silent grant.
- A non-vacuity assertion proves that sweep is not empty (the template reader returns entries) and
  a negative fixture proves the detector rejects `"Bash(python3 tools/probe_runner.py*)"`.
- `.claude/settings.json` is unchanged by this card, and `python3 -m unittest
  tests.test_lightweight_contract` is green with the change staged.
- `references/baseline-allowlist.md` Tier 2 Python block contains a coverage entry, and a
  shellcheck entry appears under an appropriate stack heading.
- `references/baseline-allowlist.md` `## NOT included` carries a `probe_runner.py` line whose
  reason states that it mutates tracked files, matching the one-line-reason convention its `git
  stash drop`/`clear` neighbour already follows.
- A new case in `AllowlistContractTests` sweeps `documented_allowlist_entries()` for the two
  required additions using a named module-level set and a set-difference assertion, with the
  vacuity guard.
- A new case asserts the `probe_runner` exclusion line and its reason word are present in the `##
  NOT included` section.
- `test_active_agent_permission_files_reject_direct_probe_runner_approvals` still passes —
  `.claude/settings.json` gains **no** probe-runner entry.
- The card cites both open recurrences as `**Source:**` refs: ``CR-54` of
  `docs/audits/code-review-report-v11.md`` and ``CR-39` of
  `docs/audits/code-review-report-v12.md`` (both `unplanned` in `finding_guard.py open` today).
- Both language gate blocks run green.

#### Pattern to copy

tests/test_lightweight_contract.py::direct_probe_runner_permission_entries together with
tests/test_lightweight_contract.py::documented_allowlist_entries — the first is the existing
detector, the second is the existing reader for the documented template. The card is the one-line
composition nobody wrote: apply the existing detector to the existing documented-template reader,
in the shape …

#### Where the test goes

tests/test_lightweight_contract.py, in `AllowlistContractTests` (which already owns the
`.claude/settings.json` + `references/baseline-allowlist.md` pair) rather than the class holding
the agent-file sweep. Convention read from
`test_find_is_narrowed_to_the_used_shapes_in_both_files`: a `sources` dict of `{literal source
name: entries}` covering both files, `with self.subTest(source=source):`, a …

#### Reading at guide time

`CR-39` — run:

```bash
python3 -c "$(printf '%s\n' 'import json,pathlib,re' 'live=json.loads(pathlib.Path(".claude/settings.json").read_text(encoding="utf-8"))["permissions"]["allow"]' 'doc=re.findall(r"\"(Bash\([^\"]*\))\"", pathlib.Path("references/baseline-allowlist.md").read_text(encoding="utf-8"))' 'for k in ("coverage","shellcheck","probe_runner"):' '    print(k, "settings:", sorted(e for e in live if k in e), "baseline-allowlist:", sorted(e for e in doc if k in e))')"
```

Measured 2026-08-18 on `3cdd818`: `coverage settings: ['Bash(npm run test:coverage*)',
'Bash(python3 -m coverage*)'] baseline-allowlist: [] / shellcheck settings: ['Bash(shellcheck*)']
baseline-allowlist: [] / probe_runner settings: [] baseline-allowlist: []`

`CR-54` — run:

```bash
python3 -c "$(printf '%s\n' 'import json,pathlib,re' 'live=json.loads(pathlib.Path(".claude/settings.json").read_text(encoding="utf-8"))["permissions"]["allow"]' 'doc=re.findall(r"\"(Bash\([^\"]*\))\"", pathlib.Path("references/baseline-allowlist.md").read_text(encoding="utf-8"))' 'for k in ("coverage","shellcheck","probe_runner"):' '    print(k, "settings:", sorted(e for e in live if k in e), "baseline-allowlist:", sorted(e for e in doc if k in e))')"
```

Measured 2026-08-18 on `3cdd818`: `coverage settings: ['Bash(npm run test:coverage*)',
'Bash(python3 -m coverage*)'] baseline-allowlist: [] / shellcheck settings: ['Bash(shellcheck*)']
baseline-allowlist: [] / probe_runner settings: [] baseline-allowlist: []`

#### Risks measured during planning

- THE PRIMARY RISK IS THE CARD ITSELF. If it is written from CR-39's literal recommendation, the
  agent adds `Bash(python3 tools/probe_runner.py*)` to `.claude/settings.json`,
  `test_active_agent_permission_files_reject_direct_probe_runner_approvals` goes red, and the
  agent may then 'fix' the test — …
- Adding `Bash(shellcheck*)` and `Bash(python3 -m coverage*)` to the documented baseline widens a
  template distributed to every new project. Both are read-only under this repository's own
  taxonomy and `Bash(mypy*)` / `Bash(ruff check*)` are already there, so the precedent exists —
  but it is a real …

---

### IMPL-07: Correct the prescribed Polish imperative the profile itself misspells

**Source:** `docs/audits/code-review-report-v11.md#CR-61`
**Severity/Priority:** 💡 low
**Workstream:** B — standing-approval allowlist and output profile
**Reasoning tier:** economy
**Complexity:** S
**Files:** `references/polish-output-profile.md`, `tests/test_lightweight_contract.py`

#### Context

`CR-61` (v11): Confirmed unchanged and exactly one character wide.
`references/polish-output-profile.md:51` still prescribes `wdroż` inside its own `## Avoid hybrids
and calques` list; the correct imperative of *wdrożyć* is `wdróż` (o→ó, as in *połóż*, *wróć*). No
other file prescribes the form — the other repository hits (`goal-loop.md:245`, the brain-memory
fixtures, `impl-verify/SKILL.md:12`) are `wdrożonych`/`wdrożone`/`wdrożenia`, all correctly
spelled with `o`.

#### Definition of done

- `references/polish-output-profile.md` prescribes `wdróż` and no longer contains the token
  `wdroż` as a prescribed imperative.
- No collateral damage: `wdrożonych`, `wdrożone`, `wdrożenia` and every other correct
  `wdroż`-prefixed word elsewhere in the repository is unchanged (see risks — a blind substitution
  corrupts them).
- A new test derives the prescribed forms from the profile's own `## Avoid hybrids and calques`
  section and asserts the corrected imperative is present and the misspelling absent, with a
  vacuity guard proving the section was actually parsed.
- The test carries a mutation probe showing it reddens when the misspelling is reintroduced.
- Both language gate blocks run green.

#### Pattern to copy

`tests/test_review_cycle_change_brief_contract.py::test_new_repository_artifacts_are_english_except_for_the_goal_condition`
— the repository's one existing language-guard test. Its shape is what to copy: assert the
invariant in both directions over derived text, then include a **mutation probe** in the same test
(`mutated = report.replace(…); assertIsNotNone(GUARD.search(mutated), "the language …

#### Where the test goes

`tests/test_lightweight_contract.py` (new class beside `AllowlistContractTests`, whose
docstring/subTest/vacuity-guard conventions apply — see the CR-54 entry for the exact shape).
`tests/test_brain_memory_contract.py` is the wrong home: it is a `doctor.sh` subprocess harness,
not an artifact-content sweep. The new class should derive the profile's prescribed-form list from
its own `## Avoid …

#### Reading at guide time

`CR-61` — run:

```bash
python3 -c "import pathlib;t=pathlib.Path('references/polish-output-profile.md').read_text(encoding='utf-8');print({'misspelled_wdroz_present': 'wdroż' in t, 'correct_wdroz_present': 'wdróż' in t})"
```

Measured 2026-08-18 on `3cdd818`: `{'misspelled_wdroz_present': True, 'correct_wdroz_present':
False}`

#### Risks measured during planning

- **A repo-wide `sed s/wdroż/wdróż/` corrupts correct Polish.** `wdrożonych`
  (`references/goal-loop.md:245`), `wdrożone`/`wdrożenia` (brain-memory fixtures,
  `impl-verify/SKILL.md:12`) all legitimately carry `o`. The edit is a single token on a single
  line and must be scoped to it.
- **The `pass/fail` half is budget-blocked and should probably be dropped.**
  `references/goal-loop.md` is on `review-cycle`'s mandatory path, and `review-cycle` is the
  `delivery` family maximum with **27 B** of live headroom against its 96,000 B ceiling. Rendering
  `pass/fail` as …

---

### IMPL-08: Put every agent-launching skill on the runtime adapter's path

**Source:** `docs/audits/code-review-report-v11.md#CR-33`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — skill contracts and byte budgets
**Reasoning tier:** standard
**Complexity:** L
**Files:** `references/runtime-execution.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `vault-review/SKILL.md`, `learn-project/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_skill_behaviour.py`, `tools/skill_payload_budget.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Context

`CR-33` (v11): Live, and BIGGER than the finding says. `grep -l runtime-execution */SKILL.md`
still returns exactly `impl-guide`, `impl-verify`, `start-impl`; `grep -l 'Reasoning tier'`
returns the same three; `references/runtime-execution.md:3` still opens 'Read this when a guide is
about to be executed by more than one agent'. But the repository already owns a derived launcher
predicate — `agent_launch_briefs()` in tests/test_skill_behaviour.py:2707, used by
`AgentBriefBoundaryTests` — and running it over the installed corpus names SIX launchers, not
five: …

#### Definition of done

- `references/runtime-execution.md`'s scope sentence names any multi-agent launch, not only guide
  execution, and the file's net byte delta is <= +43 B (measure with
  `invocation_bytes('impl-guide')`; beyond +43 B it becomes delivery's max, beyond +70 B it
  breaches the 96,000 B ceiling).
- `extended-code-review`, `redo-code-review`, `vault-review` and `learn-project` each either cite
  `references/runtime-execution.md` in a sentence whose own words carry a condition marker, or
  record in one sentence why their launched agents need no tier. Verified by
  `invocation_files(skill)` NOT gaining …
- `review-cycle` records why not, or its SKILL.md net delta is <= +27 B, or
  `context-budget.json`'s delivery ceiling is raised with a written rationale that says what got
  more expensive (per the fixture's own `on_failure` ranking, trimming is preferred to
  re-flooring).
- A new sweep in tests/test_skill_behaviour.py derives its subject set from
  `agent_launch_briefs()` and asserts every launcher resolves a tier or carries a recorded
  why-not, with a `frozenset` floor and no equality against the launcher set.
- A per-skill non-vacuity subTest: removing the citation/why-not from any one launcher reddens the
  sweep for that skill alone.
- `python3 tools/skill_payload_budget.py` exits 0 — meaning `vault-review`'s `TARGET_EXEMPTIONS`
  figure was updated to the new live byte count if its SKILL.md changed.
- `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green, including
  `test_the_recorded_family_maximum_matches_a_live_remeasure`, whose comparison is byte-exact and
  skill-exact.
- The observable below prints `[]`.

#### Pattern to copy

tests/test_skill_behaviour.py::AgentBriefBoundaryTests — it is the same job, already done well,
for a different obligation. `launchers()` derives the subject set with `agent_launch_briefs(text)`
('Nothing here enumerates the fan-out skills — `agent_launch_briefs` reads each procedure and
names the set'); `AGENT_BRIEF_FLOOR` is an explicit floor with a comment saying why it is a floor
and never an …

#### Where the test goes

tests/test_skill_behaviour.py, a new class beside `AgentBriefBoundaryTests` (line 2760).
Convention read from that neighbour: module-level compiled regexes with a comment explaining each
word admitted or excluded and why; a `frozenset` floor with a comment stating it is a floor and
what a floor still catches; helper methods returning derived sets; one assertion per property; and
a per-skill …

#### Reading at guide time

`CR-33` — run:

```bash
python3 -c "$(printf '%s\n' 'import sys;sys.path.insert(0,".")' 'from tests.test_skill_behaviour import agent_launch_briefs, skill_texts, invocation_text' 't=skill_texts(); t["review-cycle"]=invocation_text("review-cycle")' 'print("skills that launch agents without reaching runtime-execution:", sorted(s for s,x in t.items() if agent_launch_briefs(x) and "runtime-execution" not in x))')"
```

Measured 2026-08-18 on `3cdd818`: `skills that launch agents without reaching runtime-execution:
['extended-code-review', 'learn-project', 'redo-code-review', 'review-cycle', 'vault-review']`

#### Risks measured during planning

- An unconditional 'Read `references/runtime-execution.md`' in any of these skills adds 19,711 B
  to that skill's mandatory invocation path. `review` has 3,435 B of headroom and `memory` has 726
  B — the citation must be conditioned (its own sentence must carry one of …
- `review-cycle` has 27 B of headroom in the delivery family. This is the tightest number in the
  repository and an agent adding a sentence there will redden `ContextCostTests` for a reason its
  card never mentions.

---

### IMPL-09: Let `review-cycle` resolve a severity floor for a non-code opening review

**Source:** `docs/audits/code-review-report-v12.md#CR-16`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — skill contracts and byte budgets
**Reasoning tier:** standard
**Complexity:** M
**Files:** `review-cycle/SKILL.md`, `references/severity-mapping.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`

#### Context

`CR-16` (v12): **The finding has changed shape since it was emitted.** Half of this finding has
moved and the other half is intact — and the intact half is far more expensive to fix than the
finding admits. MOVED: the sentence the finding quotes from `review-cycle/SKILL.md:153` — "the
floor is read from each open ref's own row in its source report, in the native `❌ crit.` / `⚠️
med.` / `💡 low` vocabulary the reports already use" — no longer exists. The current text (now
around :234, under `### 4.

#### Definition of done

- `review-cycle/SKILL.md` cites `references/severity-mapping.md` from the `### 4. Severity floor`
  section and from the step-5 re-plan row's surrounding text.
- `mandatory_references(read(skill_files()['review-cycle']))` does not contain
  `severity-mapping.md`, and `invocation_files('review-cycle')` does not contain that Path — the
  citation is conditionally phrased.
- `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle` under 30,000 B and NOT added
  to `TARGET_EXEMPTIONS` — the added bytes are offset by a trim inside `review-cycle/SKILL.md`,
  per the fixture's stated preference for moving detail off the mandatory path over recording a
  new ceiling.
- `tests/fixtures/skill-behaviour/context-budget.json`'s `delivery.measured_max_bytes` equals the
  live `invocation_bytes('review-cycle')` byte-exactly, with a new
  `latest_remeasurement_rationale` naming this card and the trim, and `delivery.ceiling_bytes` is
  unchanged at 96,000.
- The `latest-changes-review` claim in `references/severity-mapping.md`'s first table row states
  the bare `❌`/`⚠️`/`💡` spelling that skill's Findings template actually shows, and the
  `critical`/`medium`/`low` mapping columns still resolve it.
- The new contract test in `tests/test_skill_behaviour.py` derives its subject set from
  `severity-mapping.md`'s own table and fails if any row claims a spelling the named skill's
  `SKILL.md` does not emit.
- Both language gates run green: the full Python suite (`coverage run --branch -m unittest
  discover -s tests -t .`) AND `cd design-prototype/tools && npm run test` — the Node contract
  suite reads skill Markdown, so a Python-scoped card here has reddened it before.

#### Pattern to copy

/Users/botmateusz/workspaces/claude/claude-skills/tests/test_skill_behaviour.py::DesignPrototypeReviewPagesTests.test_the_reference_is_cited_and_stays_off_the_mandatory_path
— it asserts in one place that a reference IS cited by the skill, that its name is NOT in
`mandatory_references(skill_text)`, and that its Path is NOT in `invocation_files(skill)`. That is
exactly the three-part invariant a …

#### Where the test goes

/Users/botmateusz/workspaces/claude/claude-skills/tests/test_skill_behaviour.py. Add one class (or
extend the shared-rule block near `VERSION_DISPLAY_REF` at :1440, whose convention is a
self-contained constants + helpers + tests block for one shared rule). Two tests, both derived
rather than listed: (1) the cited-but-conditional invariant, copied from the pattern above; (2) an
accuracy check …

#### Reading at guide time

`CR-16` — run:

```bash
bash -c "printf 'review_cycle_cites_severity_mapping=%s\n' \"$(grep -c severity-mapping review-cycle/SKILL.md)\"; printf 'lcr_skill_emoji_crit_rows=%s\n' \"$(grep -c 'crit\.' latest-changes-review/SKILL.md)\"; printf 'mapping_rows_claiming_lcr_emoji=%s\n' \"$(grep -c 'latest-changes-review.*crit\.' references/severity-mapping.md)\""
```

Measured 2026-08-18 on `3cdd818`: `review_cycle_cites_severity_mapping=0 /
lcr_skill_emoji_crit_rows=0 / mapping_rows_claiming_lcr_emoji=1`

#### Risks measured during planning

- THE card-killer: 27 B of `delivery`-family headroom and 46 B of payload-target headroom. A card
  written from the finding's literal wording ("cite severity-mapping.md from step 5 and the floor
  table") and phrased as an imperative read pulls 4,348 B onto review-cycle's mandatory path and
  breaches the …
- `test_the_recorded_family_maximum_matches_a_live_remeasure` compares `measured_max_bytes`
  byte-exactly, so ANY edit to `review-cycle/SKILL.md` reddens it. The fixture update is not
  optional cleanup; it is part of the change.

---

### IMPL-10: Give each review-area family a test that names it

**Source:** `docs/audits/code-review-report-v12.md#CR-19`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — skill contracts and byte budgets
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tests/test_skill_behaviour.py`

#### Context

`CR-19` (v12): Live exactly as emitted. `AreaClusterTests.REVIEW_SKILLS`
(tests/test_skill_behaviour.py:1254) is still the literal three-tuple
`('extended-code-review','redo-code-review','latest-changes-review')`, and no file under `tests/`
mentions `ux-review-areas`, `conversion-review-areas` or `legal-review-areas`. The 15 area files
still tile correctly today — I verified every one of them: ux 1-4/5-9/10-13/14-18, conversion
1-5/6-9/10-16/17-23/24-28, legal 1-3/4-9/10-13/14-17/18-21/22-24, all with headings exactly
matching their filename range, and frontmatter counts 18/28/24 matching the maxima.

#### Definition of done

- The family table is derived from the `references/*-review-areas-*.md` filenames on disk, not
  listed — adding a `references/foo-review-areas-01-03.md` file brings `foo` under the sweep with
  no test edit.
- For each derived family: the area headings across its files run 1..N contiguously with no gap
  and no duplicate, matched at any of the heading depths actually used (`###` and `####`).
- For each derived family: the ranges declared in that family's SKILL.md tile 1..N exactly, with
  EN-DASH ranges matched (a hyphen-only pattern must not be reused unchanged).
- For each derived family: the per-file filename range equals that file's own heading range, so a
  heading moved between files is caught.
- For each derived family: the skill's frontmatter area count equals N.
- A vacuity guard per family: the derived declared-range set and the derived heading set are both
  asserted non-empty, so a pattern that stops matching fails instead of passing silently.
- `vault-review`'s inline area split is either covered by its own derivation or excluded by a
  written reason in the test, and the exclusion states that its report template repeats `### 1.`.
- No integer literal and no hardcoded family or filename appears in any assertion.
- Settled with a revert probe narrowing one declared range by one (integrator-run), whose reddened
  set is recorded.
- Observable below prints `[]`.

#### Pattern to copy

tests/test_skill_behaviour.py::AreaClusterTests.test_the_canonical_split_tiles_every_area — the
exact job, already done for the code family: it walks the derived cluster list keeping an
`expected_start` cursor, asserts no gap, no inversion, and that the last cluster ends on the
derived `area_count` rather than on a constant. Generalise that walk over a table keyed by family
instead of hardcoding …

#### Where the test goes

tests/test_skill_behaviour.py, class AreaClusterTests (line 1240). Convention read from the class:
a class docstring that states the measured drift the class exists to catch and why unrelated spans
like '3-5 sentences' must not trip it; `setUpClass` deriving everything from the artifact into
class attributes; static helpers returning derived tuples; one test per property with a failure
message …

#### Reading at guide time

`CR-19` — run:

```bash
python3 -c "$(printf '%s\n' 'import pathlib' 'fams={p.name.split("-review-areas-")[0] for p in pathlib.Path("references").glob("*-review-areas-*.md")}' 'tests=chr(10).join(p.read_text(encoding="utf-8") for p in pathlib.Path("tests").rglob("*.py"))' 'print("area families no test names:", sorted(f for f in fams if f+"-review-areas" not in tests))')"
```

Measured 2026-08-18 on `3cdd818`: `area families no test names: ['conversion', 'legal', 'ux']`

#### Risks measured during planning

- The en-dash trap is the one that will silently defeat this card. `AREA_RANGE` matches ASCII `-`
  only; ux/conversion/legal SKILL.md all use `–` (U+2013). A generalised sweep that reuses
  `area_ranges()` unchanged returns an empty range list for all three families and passes green
  while measuring …
- Heading depth is inconsistent across families (`###` in ux, `####` in
  conversion/legal/vault-review). A single hardcoded depth silently drops a whole family.

---

### IMPL-11: Make every declared skill the expected winner of at least one routing brief

**Source:** `docs/audits/code-review-report-v11.md#CR-32`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — skill contracts and byte budgets
**Reasoning tier:** economy
**Complexity:** S
**Files:** `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/families.json`, `tests/test_skill_behaviour.py`

#### Context

`CR-32` (v11): Confirmed live and exactly as written. Running the repo's own matcher
(`rank_skills(brief, {skill: tokens(frontmatter_description(...))})`) over all 46 briefs in
`tests/fixtures/skill-behaviour/routing-briefs.json` and all 20 installed skills: 17 skills win at
least one brief; `kickstart`, `merge-reviews` and `open-threads` win none. `kickstart` and
`learn-project` are declared in `families.json["unassigned"]` with reasons; `merge-reviews` and
`open-threads` are full members of the `review` family AND declared `evidence_skills`, with no
reason recorded anywhere.

#### Definition of done

- `tests/fixtures/skill-behaviour/routing-briefs.json` contains at least one brief whose
  `expected` is exactly `["merge-reviews"]` and at least one whose `expected` is exactly
  `["open-threads"]`, both in the `review` family.
- The fixture's `measured` block is re-derived, not hand-edited: `python3 -m unittest
  tests.test_skill_behaviour.RoutingTests` is green including
  `test_recorded_routing_measurement_equals_the_live_corpus`, whose live/recorded comparison is
  byte-exact.
- A new test in `RoutingTests` asserts that the set of skills declared in any family's `skills`
  list, minus the set of skills named in some brief's `expected`, minus a declared routing-gap
  set, is empty. The assertion contains no integer literal and no hardcoded skill name.
- The routing-gap escape hatch is a key distinct from `evidence_skills`/`gaps` (e.g.
  `routing_gaps`), present and empty for every family, so an evidence-gap reason can never
  silently excuse a missing routing brief.
- Deleting either new brief from the fixture reddens the new test and nothing unrelated
  (integrator-run revert probe; predicted set scoped to
  `tests.test_skill_behaviour.RoutingTests`).
- The full documented Python quality-gate block is green with the fixture and test staged (`git
  add`) before commit.
- The observable below prints `[]`.

#### Pattern to copy

tests/test_skill_behaviour.py::RoutingTests.test_every_family_has_a_polish_brief — it derives one
set from the briefs fixture (`{case['family'] for case in self.fixture['briefs'] if
case['language']=='pl'}`), one from families.json, and settles them with a single `assertEqual`
plus an explanatory message. No counts, no skill names in the assertion. The new per-skill rule is
that same shape with …

#### Where the test goes

tests/test_skill_behaviour.py, class RoutingTests (line 477). Neighbour convention, read from
test_every_family_has_a_polish_brief and
test_every_family_and_every_installed_skill_is_accounted_for: a docstring naming the measured
failure and why the rule exists; `load_fixture(...)` for both fixtures rather than module
constants; set comprehensions over `self.fixture['briefs']` and the families …

#### Reading at guide time

`CR-32` — run:

```bash
python3 -c "$(printf '%s\n' 'import sys;sys.path.insert(0,".")' 'from tests.test_skill_behaviour import load_fixture' 'fx=load_fixture("routing-briefs.json"); fam=load_fixture("families.json")' 'owned=set()' '[owned.update(c["expected"]) for c in fx["briefs"]]' 'dec=set()' '[dec.update(f["skills"]) for f in fam["families"].values()]' 'print("declared but never the expected winner:", sorted(dec-owned))')"
```

Measured 2026-08-18 on `3cdd818`: `declared but never the expected winner: ['merge-reviews',
'open-threads']`

#### Risks measured during planning

- `test_recorded_routing_measurement_equals_the_live_corpus` compares the fixture's `measured`
  block to a live re-derivation with `assertEqual`, not a floor. Adding briefs without re-deriving
  `briefs`, `single_owner_briefs`, `polish_briefs`, `language_counts`, `paraphrase_briefs`,
  `known_limits`, …
- Reusing families.json's existing `gaps` key as the routing escape hatch would conflate 'not an
  evidence skill' with 'owns no routing brief'. `design-prototype` carries a `gaps` entry and does
  own briefs today, so the hole is latent rather than live — but it is the exact shape this
  repository has …

---

### IMPL-12: Make the launch precondition executable rather than prose

**Source:** `docs/audits/code-review-report-v11.md#CR-57`
**Severity/Priority:** 💡 low
**Workstream:** C — skill contracts and byte budgets
**Reasoning tier:** standard
**Complexity:** L
**Files:** `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py`, `references/runtime-execution.md`

#### Context

`CR-57` (v11): Confirmed unchanged. `references/runtime-execution.md` `## Mandatory HEAD
precondition` (the section body still carries the 2026-08-02 two-of-three-stale-agents rationale,
and a 2026-08-17 recurrence was appended to it) and `## Shared working directory` rule 1 ("Declare
disjoint ownership before launch... No path appears in two lists") are enforced by nothing
executable.

#### Definition of done

- `tools/launch_preconditions.py` exists, takes an expected base SHA plus one ownership list per
  agent, and exits non-zero when any path appears in two lists or when `git rev-parse HEAD`
  differs from the expected base; it exits 0 otherwise.
- Every failure path prints a named message on stderr identifying the offending paths (or the two
  SHAs), in the style of `skill_payload_budget.py`'s `target breach:` / `stale exemption:` lines.
- The overlap check derives the offending set from the supplied lists and asserts it empty — no
  literal count and no hardcoded agent names anywhere in tool or test.
- `references/runtime-execution.md` cites the tool by exact path from inside `## Shared working
  directory` **and** `## Mandatory HEAD precondition`, and the citation costs **≤43 bytes total**
  (see risks).
- `tests/test_launch_preconditions.py` covers overlap-detected, overlap-clean, SHA-match,
  SHA-mismatch, and the fast-forward-ancestor recovery branch through the in-process harness, plus
  at least one real-subprocess test proving the shipped entry point runs.
- `python3 -m coverage report --include='tools/*' --fail-under=83` still passes with the new
  module included.
- Both language gate blocks run green (the Python suite and the `design-prototype/tools` Node
  suite), not just the Python one.

#### Pattern to copy

`tools/skill_payload_budget.py::main` — argparse CLI over a derived set, per-breach named message
on stderr, `return 1 if <breaches> else 0`, `if __name__ == "__main__": raise SystemExit(main())`.
Its companion `tools/skill_payload_budget.py::stale_exemptions` is the shape for "compute the
offending set, return it sorted" rather than asserting a count. For the tests, copy …

#### Where the test goes

`tests/test_launch_preconditions.py` (new). Neighbour convention to read:
`tests/test_skill_payload_budget.py` — module docstring absent but each class carries one naming
its finding; helpers build throwaway inputs under `tempfile.TemporaryDirectory()`; assertions are
`assertEqual(<derived set>, set())` with a message naming the offending entries, never a literal
count. Add the citation half to …

#### Reading at guide time

`CR-57` — run:

```bash
python3 -c "$(printf '%s\n' 'import ast,pathlib,re' 'syms=[]' '[syms.append(p.as_posix()+"::"+n.name) for p in sorted(pathlib.Path(".").glob("tools/*.py")) for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))) if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and re.search("precondition|ownership|disjoint", n.name, re.I)]' 'text=pathlib.Path("references/runtime-execution.md").read_text(encoding="utf-8")' 'cited=sorted(set(re.findall(chr(96)+"(tools/[A-Za-z0-9_-]+\\.py)[^"+chr(96)+"]*"+chr(96), text)))' 'print("precondition symbols:", sorted(syms), "| tools cited in the adapter:", cited)')"
```

Measured 2026-08-18 on `3cdd818`: `precondition symbols: [] | tools cited in the adapter: []`

#### Risks measured during planning

- **The context budget is the binding constraint, and it is razor thin.**
  `references/runtime-execution.md` sits on the mandatory path of `impl-guide` (95,929 B),
  `impl-verify` (95,215 B) and `start-impl` (92,392 B), all in the `delivery` family whose ceiling
  is 96,000 B. `impl-guide` has **71 B** of …
- The fix is a *pre-launch* check nothing currently calls. A tool that ships uncalled is the same
  class of defect the finding names — the citation from `references/runtime-execution.md` is what
  turns it from dead code into procedure, and if the byte budget forces the citation out, the card
  has bought …

---

### IMPL-13: Give the managed-marker version one definition point, including `uninstall.sh`

**Source:** `docs/audits/code-review-report-v12.md#CR-25`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — brain-memory setup and doctor
**Reasoning tier:** standard
**Complexity:** M
**Files:** `brain-memory/setup/lib.sh`, `brain-memory/setup/uninstall.sh`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/setup.sh`, `tests/test_brain_memory_setup_contract.py`

#### Context

`CR-25` (v12): **The finding has changed shape since it was emitted.** PARTIALLY REPAIRED — do not
close, and do not re-report the fixed half. The doctor half is genuinely fixed: `doctor.sh:94` now
reads `^# brain-memory-managed: v[0-9]+$` (with a Polish comment explaining exactly why a pinned
`v2` was wrong), `setup.sh:134` matches, and `bash brain-memory/setup/doctor.sh` now exits **0**
with no FAIL rows on this machine — the finding's own reported observable (`four FAILs and exit
1`) has moved. Two named sites are untouched.

#### Definition of done

- `brain-memory/setup/lib.sh` defines exactly one accepted-marker pattern constant, and `grep -c
  'brain-memory-managed'` over `doctor.sh`, `setup.sh` and `uninstall.sh` finds no inline marker
  regex left in any of them — each references the lib.sh constant instead.
- `brain-memory/setup/uninstall.sh` no longer contains the substring `v[12]`.
- A new round-trip test drives the real scripts against a fixture home: `run_setup(apply=True)`
  followed by `run_uninstall(apply=True)` exits 0 and the hook script `setup.sh` wrote is gone
  from the fixture home. The decoy `$HOME` is unmodified after both runs.
- A second new test asserts the templates' literal marker matches the pattern `lib.sh` defines,
  deriving both sides — the marker via the existing `MANAGED_MARKER` `re.search` against the
  template, the pattern by sourcing/parsing `lib.sh` — with no version number spelled in the test
  body.
- The existing `test_the_marker_check_is_derived_rather_than_pinned_to_one_version` is extended to
  sweep `uninstall.sh` too, and its subject set is derived from the setup directory's tracked
  `.sh` files rather than the current hand-written pair, so a fourth script added later is covered
  on the day it exists.
- A revert probe run by the integrator (not the author): restoring `v[12]` in `uninstall.sh`
  reddens the new round-trip test, and the reddened set is recorded as a set difference.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` green, and `git ls-files
  -z -- '*.sh' | xargs -0 shellcheck --severity=error` clean.

#### Pattern to copy

brain-memory/setup/lib.sh::config_base_for_home — the existing shape for "one definition, sourced
by all three scripts": a plain constant or small function in `lib.sh` under a `# --- section ---`
banner, consumed by `setup.sh`, `doctor.sh` and `uninstall.sh`, all of which already `.
"$SETUP_DIR/lib.sh"` and refuse to run without it. Add `BRAIN_MEMORY_MARKER_PATTERN='^#
brain-memory-managed: …

#### Where the test goes

tests/test_brain_memory_setup_contract.py — add a `run_uninstall` helper mirroring the existing
`run_setup`, and a round-trip test. Neighbour shape to read: `BrainMemorySetupContractTests.setUp`
builds `self.base` from `tempfile.TemporaryDirectory()` with `addCleanup`, creates a real
`self.home` plus a **decoy** `self.decoy_home` bound to `$HOME` so any leak out of the
`--target-home` seam is …

#### Reading at guide time

`CR-25` — run:

```bash
python3 -c "$(printf '%s\n' 'import pathlib,re,collections' 'sp=collections.defaultdict(list)' 'for p in sorted(pathlib.Path("brain-memory/setup").rglob("*.sh")):' '    for m in re.finditer(r"brain-memory-managed: (\S+?)(?=[\x27\x22\x24]|\s|\Z)", p.read_text(encoding="utf-8")):' '        sp[m.group(1)].append(p.as_posix())' 'for k in sorted(sp): print(repr(k), sorted(sp[k]))' 'print("uninstall.sh pinned to v[12]:", "v[12]" in pathlib.Path("brain-memory/setup/uninstall.sh").read_text(encoding="utf-8"))' 'print("setup-contract test reads uninstall.sh:", "uninstall" in pathlib.Path("tests/test_brain_memory_setup_contract.py").read_text(encoding="utf-8"))')"
```

Measured 2026-08-18 on `3cdd818`: `'v3' [templates/claude-session-start.sh,
templates/codex-session-start.sh] / 'v[0-9]+' [doctor.sh, setup.sh] / 'v[12]' [uninstall.sh] /
uninstall.sh pinned to v[12]: True / setup-contract test reads uninstall.sh: False`

#### Risks measured during planning

- Keep `MCP_REMOTE_COMMAND` (lib.sh:19) out of scope, and say so in the card. Bumping it to
  today's deployed string just swaps one frozen literal for another, and the correct value is a
  property of one operator's machine, not of this repository — `lib.sh` says so itself in its own
  comment ("for a …
- `brain-memory/setup/uninstall.sh` currently has **zero** test coverage —
  `tests/test_install_contract.py` covers the *root* `uninstall.sh` (skill symlinks), an entirely
  different script. The new round-trip test is therefore the first thing that ever executes it,
  and it may surface unrelated …

---

### IMPL-14: Name the backups on the failure the operator actually reads

**Source:** `docs/audits/code-review-report-v11.md#CR-45`
**Severity/Priority:** 💡 low
**Workstream:** D — brain-memory setup and doctor
**Reasoning tier:** economy
**Complexity:** S
**Files:** `brain-memory/setup/setup.sh`, `tests/test_brain_memory_setup_contract.py`

#### Context

`CR-45` (v11): Shape confirmed byte-for-byte: `BACKUPS=()` at :99 and
`BACKUPS+=("$path::$backup")` at :124 in `backup_once` are still the only two touches; nothing
reads the array; `die()` at :38 is `echo "Błąd: $*" >&2; exit 1` with no backup print and no `trap
… ERR`. I reproduced a real backups-collected-then-die run: a target home with an existing
`~/.claude/settings.json` (backed up during `merge_claude_settings`) plus an unclosed `<!--
brain-memory:start -->` marker in `~/.claude/CLAUDE.md` exits 1 from `replace_pointer_block`'s
`die` with one backup on disk and zero mentions of it on stderr. Two things smaller than the …

#### Definition of done

- `die()` in `brain-memory/setup/setup.sh` writes, to stderr, one line per element of `BACKUPS`,
  each naming the original path and its backup path, before `exit 1`.
- The array is read as `"${BACKUPS[@]:-}"` with an empty-string guard, so `bash
  brain-memory/setup/setup.sh --vault /tmp --bogus` still prints `Błąd: Nieznana opcja: --bogus`
  and never `unbound variable` (this is the regression the `set -u` + late-declaration interaction
  causes).
- A `die` reached with zero collected backups prints no extra stderr lines beyond the existing
  `Błąd:` line.
- A new case in `tests/test_brain_memory_setup_contract.py` drives a real apply that backs up at
  least one file and then refuses, and asserts that every path `self.backups()` returns appears in
  `result.stderr` — the expected set derived from the helper, never a literal list or count.
- `git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error` is clean.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` is green with the new test
  staged (`git add`), per the staged-gate rule.

#### Pattern to copy

/Users/botmateusz/workspaces/claude/claude-skills/brain-memory/setup/setup.sh::cleanup — the
EXIT-trap function directly below `BACKUPS=()`. It iterates `"${TEMP_FILES[@]:-}"` with a `[ -n
"$file" ]` guard and closes with `return 0`, which is precisely the unbound-safe, `set -e`-safe
array read `die` needs. Copy the expansion and the guard verbatim, substituting `BACKUPS` and a
stderr `echo`.

#### Where the test goes

/Users/botmateusz/workspaces/claude/claude-skills/tests/test_brain_memory_setup_contract.py — add
one method to `BrainMemorySetupContractTests`, immediately after
`test_refuses_an_unclosed_pointer_marker`. Neighbour convention (read
`test_refuses_a_malformed_settings_json` and `test_refuses_an_unclosed_pointer_marker`): build the
hostile state with the class's `@property` path helpers …

#### Reading at guide time

`CR-45` — run:

```bash
python3 -c "$(printf '%s\n' 'import pathlib,re' 's=pathlib.Path("brain-memory/setup/setup.sh").read_text(encoding="utf-8")' 'print("BACKUPS writes:", len(re.findall(r"BACKUPS\+=", s)), "| BACKUPS reads:", len(re.findall(r"\$\{BACKUPS\[", s)))' 'die=s[s.index("die()"):s.index("die()")+200]' 'print("die() names a backup:", "BACKUP" in die.upper(), "| ERR trap:", ("trap" in s and "ERR" in s))')"
```

Measured 2026-08-18 on `3cdd818`: `BACKUPS writes: 1 | BACKUPS reads: 0 / die() names a backup:
False | ERR trap: False`

#### Risks measured during planning

- `set -u` plus `BACKUPS` being declared at :99 while `die` is defined at :38 and called from :52
  onward: an unguarded array read turns every argument-parsing refusal into `unbound variable`.
  Measured directly — `bash -c 'set -euo pipefail; die(){ for b in "${BACKUPS[@]}"; do :; done; };
  die x'` …
- The fix is genuinely small in value: `note "Kopia: …"` already prints each backup to stdout when
  it is taken. The gain is a stderr summary co-located with the failure, not new information. Do
  not let the card grow into the `trap … ERR` restore path — the sequence is not rollback-safe …

---

### IMPL-15: Refuse to report a clean session sweep that matched nothing

**Source:** `docs/audits/code-review-report-v11.md#CR-46`
**Severity/Priority:** 💡 low
**Workstream:** D — brain-memory setup and doctor
**Reasoning tier:** standard
**Complexity:** S
**Files:** `brain-memory/setup/doctor.sh`, `tests/test_brain_memory_contract.py`, `tests/fixtures/brain-memory/unmatched-notes-vault/AI/__manifest.md`, `tests/fixtures/brain-memory/unmatched-notes-vault/AI/Sessions/__manifest.md`, `tests/fixtures/brain-memory/unmatched-notes-vault/AI/Sessions/notatka-poza-glob.md`

#### Context

`CR-46` (v11): Live and reproduced end-to-end. `check_session_quality` in
`brain-memory/setup/doctor.sh` sweeps `find "$session_dir" -maxdepth 1 -type f -name
'????-??-??-????-*.md'` and then unconditionally prints `pass "sesje: sprawdzono $total wpisów;
kontrakt $contract: $current"`. With three genuine, contract-conforming notes present but named
outside the glob, the run prints `OK sesje: sprawdzono 0 wpisów; kontrakt 3: 0` and exits 0 having
validated nothing.

#### Definition of done

- A new fixture vault under `tests/fixtures/brain-memory/` holds a valid `AI/__manifest.md`, an
  `AI/Sessions/__manifest.md` declaring the contract and cutover, and at least one
  contract-conforming note whose filename does not match `????-??-??-????-*.md`.
- `bash brain-memory/setup/doctor.sh --target-home <that fixture home> --session-quality` emits a
  `WARN` line naming the number of skipped `*.md` files and that number excludes `__manifest.md`.
- Running the linter against the existing `contract3-vault`, `contract2-vault` and
  `unknown-contract-vault` fixtures produces byte-identical stdout to before the change (no new
  warning on a healthy vault).
- A new test in `tests/test_brain_memory_contract.py` asserts the warning fires for the new
  fixture, and `test_vault_on_contract_2_is_validated_against_2` still asserts an empty FAIL list
  and exit 0.
- `git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error` is clean.
- `python3 -m unittest tests.test_brain_memory_contract` is green.

#### Pattern to copy

brain-memory/setup/doctor.sh::check_session_quality's own tail — `[ "$legacy" -eq 0 ] || warn
"sesje: $legacy wpisów poza kontraktem $contract (pozostawione append-only)"` is exactly the shape
to copy: a counter accumulated during the sweep, reported as a Polish `warn` naming the count,
immediately before the final `pass`.

#### Where the test goes

tests/test_brain_memory_contract.py

#### Reading at guide time

`CR-46` — run:

```bash
bash -c 'H=$(mktemp -d); V=$H/vault; mkdir -p "$V/AI/Sessions" "$H/.config/brain-memory"; F=tests/fixtures/brain-memory/contract3-vault; cp "$F/AI/__manifest.md" "$V/AI/"; cp "$F/AI/Sessions/__manifest.md" "$V/AI/Sessions/"; for i in 1 2 3; do cp "$F/AI/Sessions/2026-07-25-1000-claude-poprawna-v3.md" "$V/AI/Sessions/notatka-$i.md"; done; printf "{\"schema_version\":1,\"vault_root\":\"%s\",\"installed_agents\":[],\"mcp_configured\":false}" "$V" > "$H/.config/brain-memory/config.json"; XDG_CONFIG_HOME="$H/.config" bash brain-memory/setup/doctor.sh --session-quality 2>&1 | grep "sesje: sprawdzono"; rm -rf "$H"'
```

Measured 2026-08-18 on `3cdd818`: `OK   sesje: sprawdzono 0 wpisów; kontrakt 3: 0   (three
contract-conforming notes are present)`

#### Risks measured during planning

- `fail` (exit 1) rather than `warn` would break every operator whose vault holds an editor
  scratch file, a `README.md`, or an Obsidian attachment in `AI/Sessions/`. The report offers
  'warn or fail'; choose `warn`, and say so in the card so an agent does not pick the louder
  option.
- The report scopes the check to `total == 0`. A vault with 300 matched notes and 5 unmatched ones
  is still silently under-validated. Widening to 'report skipped whenever skipped > 0' is
  defensible and cheap, but it changes output for the real vault; if the card widens it, …

---

### IMPL-16: Read each note's frontmatter once

**Source:** `docs/audits/code-review-report-v11.md#CR-47`
**Severity/Priority:** 💡 low
**Workstream:** D — brain-memory setup and doctor
**Reasoning tier:** standard
**Complexity:** M
**Files:** `brain-memory/setup/doctor.sh`, `tests/test_brain_memory_contract.py`

#### Context

`CR-47` (v11): The defect shape holds exactly: `validate_session` calls `frontmatter_block "$note"
| grep -Eq "$pattern"` inside both required-field loops, so each note re-runs `awk` over its own
frontmatter 13 times (base) plus 4 more on contract 3. Measured with an `awk` counting shim on a
5-note fixture: 117 `awk` invocations, ~23 per note. On a 100-note fixture the linter takes 25.7 s
wall (14.6 user / 20.3 sys).

#### Definition of done

- `validate_session` reads each note's frontmatter exactly once per invocation; the string
  `frontmatter_block "$note" | grep` no longer appears anywhere in `brain-memory/setup/doctor.sh`.
- Running the linter against `contract3-vault`, `contract2-vault` and `unknown-contract-vault`
  produces stdout and exit codes byte-identical to the pre-change script (diff both).
- `test_required_field_in_body_but_not_frontmatter_fails` still passes, proving the frontmatter
  boundary survived the rewrite.
- The awk-invocation observable below drops from 117 to at most 40 on the same 5-note fixture.
- `git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error` is clean, and the change is
  safe under `set -euo pipefail` for an empty frontmatter block (guard the array expansion — bash
  3.2 errors on `"${arr[@]}"` when the array is empty under `set -u`).
- `python3 -m unittest tests.test_brain_memory_contract` is green.

#### Pattern to copy

brain-memory/setup/doctor.sh::check_session_quality — `contract="$(frontmatter_value "$manifest"
'session_contract')"` is the capture-once-into-a-local idiom already used at the manifest level;
`validate_session` simply never applied it to the note. For the array read, the file's own `while
IFS= read -r note; do … done < <(find …)` in the same function is the shape (`mapfile` does NOT
exist on …

#### Where the test goes

tests/test_brain_memory_contract.py

#### Reading at guide time

`CR-47` — run:

```bash
bash -c 'H=$(mktemp -d); V=$H/vault; B=$H/bin; mkdir -p "$V/AI/Sessions" "$H/.config/brain-memory" "$B"; F=tests/fixtures/brain-memory/contract3-vault; cp "$F/AI/__manifest.md" "$V/AI/"; cp "$F/AI/Sessions/__manifest.md" "$V/AI/Sessions/"; for i in 1 2 3 4 5; do cp "$F/AI/Sessions/2026-07-25-1000-claude-poprawna-v3.md" "$V/AI/Sessions/2026-07-25-1000-nota-$i.md"; done; printf "#!/bin/sh\necho x >> %s/awk.count\nexec /usr/bin/awk \"\$@\"\n" "$H" > "$B/awk"; chmod 755 "$B/awk"; : > "$H/awk.count"; printf "{\"schema_version\":1,\"vault_root\":\"%s\",\"installed_agents\":[],\"mcp_configured\":false}" "$V" > "$H/.config/brain-memory/config.json"; PATH="$B:$PATH" XDG_CONFIG_HOME="$H/.config" bash brain-memory/setup/doctor.sh --session-quality >/dev/null 2>&1; echo "notes=5 awk_invocations=$(wc -l < "$H/awk.count" | tr -d " ")"; rm -rf "$H"'
```

Measured 2026-08-18 on `3cdd818`: `notes=5 awk_invocations=117`

#### Risks measured during planning

- The saving is real but smaller than the report and triage claim. Best measured end-to-end result
  is ~2.1x wall (25.7 s -> 12.3 s on 100 notes), not ~10x. The 9x figure applies only to the
  isolated field-matching inner loop. Do not let the card promise 10x.
- bash 3.2 is the target (macOS ships 3.2.57). `mapfile`/`readarray` do not exist. `set -u` plus
  an empty array is a hard error in 3.2, so the array expansion needs the `${arr[@]+"${arr[@]}"}`
  guard — my verified prototype uses exactly that.

---

### IMPL-17: Cover every dependency ecosystem the repository actually has

**Source:** `docs/audits/code-review-report-v11.md#CR-23`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — CI and repository documentation
**Reasoning tier:** standard
**Complexity:** S
**Files:** `.github/dependabot.yml`, `.github/workflows/tests.yml`, `tests/test_npm_audit_workflow_contract.py`

#### Context

`CR-23` (v11): Confirmed unchanged. `.github/workflows/tests.yml` declares `push`, `pull_request`,
`workflow_dispatch` and no `schedule:`; `find .github -type f` still returns exactly one file and
no `dependabot.yml` / `renovate.json` / `.renovaterc` exists. The finding's own value at emission
(`0` and `1`) is byte-identical today.

#### Definition of done

- `.github/workflows/tests.yml` declares a `schedule:` trigger; `yaml.safe_load` of the file
  yields a mapping whose `on` key (note: PyYAML parses bare `on:` as the boolean `True`) contains
  `schedule`, and the existing `push` / `pull_request` / `workflow_dispatch` triggers are all
  still present.
- `.github/dependabot.yml` exists, parses as YAML with `version: 2`, and its `updates` list covers
  every ecosystem derived from the tracked tree — not a hand-written list: `npm` for each
  directory containing a tracked `package.json`, `pip` for each directory containing a tracked
  `pyproject.toml`, and `github-actions` …
- The new test asserts the derived ecosystem set is non-empty before comparing, so emptying the
  derivation cannot make the check pass vacuously.
- A mutation sweep in the same test proves both assertions are live: deleting the `schedule:`
  block from the workflow text must raise `AssertionError`, and dropping any one `updates` entry
  from the dependabot text must raise `AssertionError`.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` is green, and the
  report/config files are staged (`git add`) before the suite is re-run, per CLAUDE.md's
  staged-artifact rule.
- The implementation report states explicitly that the `schedule:` trigger cannot fire a usable
  alarm while CI runs end in 0 s with no job created, citing the `gh run list` evidence, so no
  later round reads a green card as a working vulnerability alarm.

#### Pattern to copy

tests/test_npm_audit_workflow_contract.py::NpmAuditWorkflowContractTests — reads the live workflow
text once in `setUpClass`, asserts the contract via focused helpers (`assert_capture_contract`,
`assert_policy_contract`), then runs a mutation sweep (`mutate_once` + `with
self.assertRaises(AssertionError)`) proving each assertion is not inert. For the parsed-YAML half,
copy …

#### Where the test goes

tests/test_npm_audit_workflow_contract.py — this is the existing home for "when and how the
dependency-audit evidence gate fires in CI", which is exactly what a scheduled trigger governs.
Neighbour shape: module-level `REPOSITORY_ROOT` / `WORKFLOW` Path constants, a `unittest.TestCase`
with `setUpClass` caching the file text, helper methods named `assert_*_contract(self, workflow)`
taking the …

#### Reading at guide time

`CR-23` — run:

```bash
python3 -c "$(printf '%s\n' 'import pathlib,subprocess,yaml' 'tracked=subprocess.run(["git","ls-files"],capture_output=True,text=True).stdout.split()' 'par=lambda p: "/" if str(pathlib.PurePosixPath(p).parent)=="." else "/"+str(pathlib.PurePosixPath(p).parent)' 'eco=set()' '[eco.add(("npm",par(p))) for p in tracked if p.endswith("package.json")]' '[eco.add(("pip",par(p))) for p in tracked if p.endswith("pyproject.toml")]' 'eco.add(("github-actions","/"))' 'f=pathlib.Path(".github/dependabot.yml")' 'cov=set()' 'ups=(((yaml.safe_load(f.read_text()) or {}).get("updates")) or []) if f.exists() else []' '[cov.add((u.get("package-ecosystem"),u.get("directory"))) for u in ups]' 'print("dependabot.yml exists:", f.exists(), "uncovered ecosystems:", sorted(eco-cov))')"
```

Measured 2026-08-18 on `3cdd818`: `dependabot.yml exists: False uncovered ecosystems:
[('github-actions', '/'), ('npm', '/design-prototype/tools'), ('pip', '/')]`

#### Risks measured during planning

- The scheduled trigger is inert today. `gh run list --limit 5` shows five consecutive 0 s
  `failure` runs on `main` through 2026-08-18; CLAUDE.md records the same state since 2026-08-07
  with the Actions-billing signature. A weekly cron on a workflow that never creates a job is a
  weekly non-event, and …
- Dependabot will open PRs against a repository whose CI is red for reasons unrelated to the PR,
  so every update PR will look failing. That is noise the operator has to absorb, and it is worth
  naming in the card rather than discovering it as a surprise.

---

### IMPL-18: Bound both CI jobs with a timeout

**Source:** `docs/audits/code-review-report-v11.md#CR-49`
**Severity/Priority:** 💡 low
**Workstream:** E — CI and repository documentation
**Reasoning tier:** economy
**Complexity:** S
**Files:** `.github/workflows/tests.yml`, `tests/test_node_runtime_contract.py`

#### Context

`CR-49` (v11): Live and trivially confirmed: `yaml.safe_load` over `.github/workflows/tests.yml`
yields exactly two jobs, `markdown-toolkit` and `prototype-tools`, and neither carries
`timeout-minutes`; `grep -c timeout-minutes` is still 0. Both run on `ubuntu-latest`, so the
6-hour default applies to a hung `npm ci`, a wedged `git` inside the guard, or a spinning Node
test. The change is two YAML lines (`timeout-minutes: 15` at job level on each) plus one derived
test.

#### Definition of done

- Every job in the parsed `jobs` mapping of `.github/workflows/tests.yml` carries a
  `timeout-minutes` whose value is a positive integer.
- A new test class derives the set of jobs missing a bound from the parsed mapping and asserts
  that set is empty — no job name is written as a literal in the assertion.
- `python3 -c "import yaml,pathlib;
  yaml.safe_load(pathlib.Path('.github/workflows/tests.yml').read_text())"` still parses (the file
  remains valid YAML).
- `test_ci_runs_the_lossless_guard`, `test_ci_runs_the_coverage_commands_the_docs_publish`,
  `WorkflowNodePinTests` and `NpmAuditWorkflowContractTests` all still pass — the four existing
  readers of this file.
- `python3 -m unittest tests.test_node_runtime_contract tests.test_npm_audit_workflow_contract
  tests.test_lightweight_contract tests.test_version_consistency` is green.

#### Pattern to copy

tests/test_node_runtime_contract.py::WorkflowNodePinTests — `setUpClass` does `cls.jobs =
yaml.safe_load(WORKFLOW.read_text(encoding='utf-8'))['jobs']` and every assertion reads that
parsed map rather than scanning workflow text. Copy the class shape; derive the offending job set
from `cls.jobs` and assert it is empty.

#### Where the test goes

tests/test_node_runtime_contract.py

#### Reading at guide time

`CR-49` — run:

```bash
python3 -c "import yaml,pathlib;j=yaml.safe_load(pathlib.Path('.github/workflows/tests.yml').read_text())['jobs'];print({'jobs': sorted(j), 'without_timeout': sorted(n for n,c in j.items() if 'timeout-minutes' not in c)})"
```

Measured 2026-08-18 on `3cdd818`: `{'jobs': ['markdown-toolkit', 'prototype-tools'],
'without_timeout': ['markdown-toolkit', 'prototype-tools']}`

#### Risks measured during planning

- Ownership is genuinely unclear: CI-workflow assertions are already scattered across
  `tests/test_node_runtime_contract.py` (Node pins), `tests/test_npm_audit_workflow_contract.py`
  (audit steps), `tests/test_lightweight_contract.py` (guard base) and
  `tests/test_version_consistency.py` (coverage …
- `timeout-minutes` at job level does not bound an individual step; a single step that hangs still
  consumes the whole job budget. 15 minutes is ample (the full Python suite runs in ~14 s locally,
  and `npm ci` plus the Node suite dominate `prototype-tools`), but check the historical
  `prototype-tools` …

---

### IMPL-19: Derive the README skill table from the skills on disk

**Source:** `docs/audits/code-review-report-v12.md#CR-37`
**Severity/Priority:** 💡 low
**Workstream:** E — CI and repository documentation
**Reasoning tier:** economy
**Complexity:** S
**Files:** `README.md`, `tests/test_version_consistency.py`

#### Context

`CR-37` (v12): Both halves confirmed. (1) `README.md`'s `## Skills` table still omits
`review-cycle` while `AGENTS.md`'s `## Skills` table and `CLAUDE.md`'s `## Skill map` both carry
it; 20 skills are discovered by `*/SKILL.md`. (2) `README.md` still says `It updates only links
already owned by this repository.`, which `install.sh` contradicts by design — its own inline
comment says a dangling symlink "is safely replaceable regardless of where its dead target
points", and `uninstall.sh` removes a dangling link whose dead target's basename matches the skill
name even when the recorded path is foreign.

#### Definition of done

- `README.md`'s `## Skills` table names `review-cycle` in the Delivery row, matching `AGENTS.md`
  and `CLAUDE.md`'s skill map.
- `README.md`'s install paragraph states the behaviour `install.sh` actually has — it replaces its
  own links and any dangling link in the slot, and never touches a foreign link that still
  resolves — and the `uninstall.sh` sentence matches `uninstall.sh`'s basename-match rule for
  dangling links.
- A new test derives the skill set from `sorted(ROOT.glob('*/SKILL.md'))` and asserts every
  discovered name appears in each document's *inventory region* (README `## Skills`, AGENTS `##
  Skills`, CLAUDE `## Skill map`), scoped by heading rather than by whole-file search —
  demonstrated by the fact that removing …
- A paired non-vacuity test removes one derived skill name from each document's region in turn in
  a temp root and asserts the reader reports it, so the guard cannot go inert.
- No literal skill count appears in any assertion; the subject set is derived from the glob.

#### Pattern to copy

tests/test_version_consistency.py::read_gate_blocks with
tests/test_version_consistency.py::GATE_DOCS and tests/test_version_consistency.py::BASH_FENCE —
the module's established shape for "one fact, several copies across CLAUDE.md / AGENTS.md /
README.md": a module-level tuple of documents, a module-level compiled pattern that extracts the
*scoped region* carrying the fact, a reader returning …

#### Where the test goes

tests/test_version_consistency.py, in the same class that holds
`test_every_documented_gate_block_copy_is_identical`. Convention read from its neighbours
`test_every_documented_gate_is_fail_closed_and_names_node_22` and
`test_a_drifted_gate_block_copy_is_detected`: the positive test iterates the derived per-document
mapping under `with self.subTest(document=name):` and asserts the invariant; a …

#### Reading at guide time

`CR-37` — run:

```bash
python3 -c "$(printf '%s\n' 'import pathlib,re' 'skills={p.parent.name for p in pathlib.Path(".").glob("*/SKILL.md")}' 't=pathlib.Path("README.md").read_text(encoding="utf-8")' 'sec=t[t.index("## Skills"):]' 'named=set(re.findall(r"[a-z][a-z-]+", sec))' 'print("discovered skills:", len(skills), "missing from README ## Skills:", sorted(s for s in skills if s not in named))' 'print("README still claims it updates only links it owns:", "updates only links already owned by this repository" in t)')"
```

Measured 2026-08-18 on `3cdd818`: `discovered skills: 20 missing from README ## Skills:
['review-cycle'] / README still claims it updates only links it owns: True`

#### Risks measured during planning

- The whole-file form of this check is a false negative today (it passes because
  `review-cycle-phase-contract.py` appears in the gate block). A card that implements the
  finding's recommendation literally — "asserting every name appears in README.md, AGENTS.md and
  CLAUDE.md" — ships an inert guard. …
- The three documents group skills differently (README and AGENTS by group table, CLAUDE by
  responsibility table). A region reader keyed on one document's exact table layout will be
  brittle; key on the heading and search the region's text, not its columns.

---

### IMPL-20: Bound what `generate-fig` reads and inflates

**Source:** `docs/audits/code-review-report-v11.md#CR-11`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — `generate-fig` export pipeline
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/tools/generate-fig.js`, `design-prototype/tools/test/export/fig-export-round-trip.test.js`

#### Context

`CR-11` (v11): Confirmed live, with one detail worse than the finding recorded.
`design-prototype/tools/generate-fig.js` still imports only `resolveGenerationManifest` from
`./converter-policy.js` and enforces no budget on the schema-donor path: `schemaSource()` ends in
a bare `fs.readFileSync(p)` (or `fs.readFileSync(path.join(tmp,'canvas.fig'))` after an `unzip`),
and the chunk-0 inflate is still a bare `pako.inflateRaw(chunk0raw)` — never `zlib.inflateRawSync`
with `maxOutputLength`, which is exactly why the finding's 1029x bomb returned 314 MB rather than
throwing `ERR_BUFFER_TOO_LARGE`. The finding says "two …

#### Definition of done

- `generate-fig.js` reads the schema donor (both the raw-`canvas.fig` branch and the post-`unzip`
  branch) through a bounded read enforcing `maxInputBytes`, and inflates chunk 0 through a bounded
  inflate enforcing `maxDecompressedBytes` — via `decode.js`'s exported helpers, not a second
  local copy of the rule.
- `createDependencies` exposes the budget as an injectable override defaulting to
  `CONVERTER_RESOURCE_BUDGET`, so a test can shrink it without constructing a real bomb.
- All three `JSON.parse(fs.readFileSync(...))` sites are wrapped so a malformed file throws
  `GenerateFigError` naming the offending path; the malformed-manifest probe reports
  `GenerateFigError`, not `SyntaxError`.
- A donor exceeding a shrunk `maxInputBytes` and a chunk-0 exceeding a shrunk
  `maxDecompressedBytes` each throw `ConverterBudgetError` with the matching `error.limit`,
  asserted separately.
- The committed synthetic donor still round-trips under the real default budget (the existing
  `generate-fig builds a real .fig from the committed donor and decode recovers the tree` test
  stays green), and `generate-fig.js`'s floor entry in
  `design-prototype/tools/quality/executable-quality-baseline.json` still passes …

#### Pattern to copy

design-prototype/tools/decode.js::readBoundedFile and
design-prototype/tools/decode.js::inflateBounded — stat-then-read with `assertWithinBudget(…,
'maxInputBytes', …)` on both the stat size and the buffer length, and a codec loop whose
`options.maxOutputLength` is `budget.maxDecompressedBytes` with `ConverterBudgetError` rethrown
rather than swallowed. For the error wrapping, copy the existing …

#### Where the test goes

design-prototype/tools/test/export/fig-export-round-trip.test.js. Shape convention read from
`design-prototype/tools/test/conversion/decode.test.js` (the nearest neighbour doing this exact
job): do NOT build a real 300 MB bomb — shrink the budget instead. `test('decompression is capped
at the named converter budget without a real .fig fixture', () => { … assert.throws(() =>
inflateBounded(…, …

#### Reading at guide time

`CR-11` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/generate-fig.js","utf8");console.log(JSON.stringify({boundedRead:/readBoundedFile\(/.test(s),boundedInflate:/inflateBounded\(/.test(s),barePakoInflateRaw:(s.match(/pako\.inflateRaw\(/g)||[]).length,bareJsonParseOfReadFile:(s.match(/JSON\.parse\(\s*fs\.readFileSync/g)||[]).length}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"boundedRead":false,"boundedInflate":false,"barePakoInflateRaw":1,"bareJsonParseOfReadFile":3}`

#### Risks measured during planning

- `pako.inflateRaw` returns a `Uint8Array` and is currently an injectable dep (`overrides.pako`);
  `inflateBounded` returns a `Buffer` and drives `deps.zlib` instead. Swapping the codec changes
  which dependency a test can stub. `fig-export-round-trip.test.js` uses real `pako` at module
  scope for its …
- The compressed chunk-0 bytes must still be passed through to the output byte for byte — the
  existing test asserts `parsed.chunks[0]` deep-equals the donor chunk. Only the *inflate used to
  compile the schema* may change; `chunk0raw` must not be re-encoded.

---

### IMPL-21: Bound the converter children `generate-fig` spawns

**Source:** `docs/audits/code-review-report-v11.md#CR-43`
**Severity/Priority:** 💡 low
**Workstream:** F — `generate-fig` export pipeline
**Reasoning tier:** economy
**Complexity:** S
**Files:** `design-prototype/tools/generate-fig.js`, `design-prototype/tools/test/conversion/executable-entry-points.test.js`

#### Context

`CR-43` (v11): Unchanged and exactly as written. `design-prototype/tools/generate-fig.js` still
defines `function run(bin, args, opts, deps) { return deps.execFileSync(bin, args, { stdio:
['ignore','ignore','inherit'], ...opts }); }` with no `timeout`, no `killSignal`, no `maxBuffer`;
`grep -c timeout` on the file returns 0, the value at emission. Three call sites: `unzip` on an
attacker-supplied `.fig` donor, `sips` on an arbitrary image, `zip` over the staged output.

#### Definition of done

- `generate-fig.js` imports `CONVERTER_RESOURCE_BUDGET` from `./converter-policy.js` alongside
  `resolveGenerationManifest`.
- `run()` passes `timeout: CONVERTER_RESOURCE_BUDGET.deadlineMs` and an explicit `killSignal` in
  its defaults, positioned so a call site's own `opts` can still override them.
- A child killed by the deadline surfaces as a `GenerateFigError` whose message names the binary;
  asserted by injecting an `execFileSync` stub that throws an error with `code: 'ETIMEDOUT'`.
- The existing `e.code === 'ENOENT'` sips branch still produces the stub-thumbnail warning and a
  valid `.fig`; a sips TIMEOUT is a deliberate, tested decision (degrade to stub, or fail)
  recorded in the card.
- `node --test` passes and `npm run test:coverage` keeps `generate-fig.js` at or above its floor
  (lines 58.6, branches 34.52, functions 55.56 in `quality/executable-quality-baseline.json`) with
  Node 22 selected on PATH.
- The observable's `children_without_deadline` line prints `[]`.

#### Pattern to copy

design-prototype/tools/dump-dom.js:95 — `const deadline = deps.now() +
CONVERTER_RESOURCE_BUDGET.deadlineMs;` is the same budget applied to the same class of hazard in
the same tool directory, and `dump-dom.js:61` shows `cleanupMs` used for the kill grace. For the
error mapping, generate-fig.js's own `catch (e) { cleanupTmpFig(); throw new
GenerateFigError('.fig export failed: ' + e.message); }` …

#### Where the test goes

design-prototype/tools/test/conversion/executable-entry-points.test.js. Convention read from
`test('generate-fig exposes an injectable executable seam that atomically promotes a complete
fixture')` and its two siblings: build a fixture with `generatorFixture()`, hand
`generatorDependencies(fs, execFileSyncStub, argv)` a stub that records `{args, command}` into a
local array, assert with …

#### Reading at guide time

`CR-43` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/generate-fig.js","utf8");const i=s.indexOf("function run(");const b=s.slice(i,i+400);console.log(JSON.stringify({runOptionKeys:[...b.matchAll(/([a-zA-Z]+):/g)].map(m=>m[1]),timeoutMentions:(s.match(/timeout/g)||[]).length,importsResourceBudget:/CONVERTER_RESOURCE_BUDGET/.test(s)}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"runOptionKeys":["stdio"],"timeoutMentions":0,"importsResourceBudget":false}`

#### Risks measured during planning

- This card and CR-44 both write `design-prototype/tools/generate-fig.js` and the same test file.
  They must go to ONE agent, or the second will conflict.
- `tools/probe_runner.py` resolves predicted test names only under `tests/`, so a Node-side revert
  probe is correctly `refused` with `predicted-test-unknown`. Measure this one by hand — snapshot,
  apply the byte-exact payload, run the scoped `node --test` command, record the reddened set,
  restore, …

---

### IMPL-22: Remove the staging directories the happy path leaks

**Source:** `docs/audits/code-review-report-v11.md#CR-44`
**Severity/Priority:** 💡 low
**Workstream:** F — `generate-fig` export pipeline
**Reasoning tier:** economy
**Complexity:** S
**Files:** `design-prototype/tools/generate-fig.js`, `design-prototype/tools/test/conversion/executable-entry-points.test.js`

#### Context

`CR-44` (v11): Still exactly as emitted, and now confirmed BEHAVIOURALLY rather than by grep. Both
`fs.mkdtempSync` sites are unchanged — `figschema-` (the extracted donor, ~:115) and `figout-`
(the whole staged export: canvas.fig, meta.json, thumbnail.png and every embedded image, ~:511) —
and neither has a `finally` or exit cleanup. I ran the real generator over the committed synthetic
donor with `os.tmpdir()` injected to a scratch directory: after a fully successful export the
scratch still contains a `figout-*` directory.

#### Definition of done

- Both `fs.mkdtempSync` directories are wrapped so `fs.rmSync(dir, {recursive: true, force:
  true})` runs on every exit path, success and throw alike.
- A success-path test asserts no `figout-*` or `figschema-*` directory survives under the injected
  `os.tmpdir()`.
- A failure-path test (the zip stub throws, as the existing sibling test already does) asserts the
  staging directory is removed and that the existing `.fig` output is still the known-good copy —
  the current `cleanupTmpFig` guarantees must not regress.
- Cleanup failure never masks the original error: an `rmSync` that throws is swallowed the way
  `cleanupTmpFig`'s own `catch` already swallows one.
- `node --test` passes and `npm run test:coverage` keeps `generate-fig.js` at or above its floor
  (lines 58.6, branches 34.52, functions 55.56) with Node 22 on PATH.
- The observable's `leaked_staging_dirs` line prints `[]`.

#### Pattern to copy

design-prototype/tools/generate-fig.js's own `cleanupTmpFig()` closure plus its `try { … } catch
(e) { cleanupTmpFig(); throw new GenerateFigError(…) }` around the zip promotion — same file, same
error class, already handling exactly this hazard for `tmpFig`.
`converter-policy.js::temporarySibling`/`writeFileAtomically` is the second precedent for cleaning
a temporary on failure.

#### Where the test goes

design-prototype/tools/test/conversion/executable-entry-points.test.js. Convention read from
`test('generate-fig cleans a failed temporary archive without replacing an existing output')`: the
in-memory `memoryFs` fixture records `fs.calls.removes` and `fs.calls.renames`, and the test
asserts on those arrays with `assert.deepEqual`, plus `assert.equal(fs.files.has(path), false)` to
prove the …

#### Reading at guide time

`CR-44` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/generate-fig.js","utf8");const m=[...s.matchAll(/mkdtempSync\(path\.join\([^,]+,\s*.([a-z]+-)./g)].map(x=>x[1]);console.log(JSON.stringify({stagingPrefixes:m,finallyBlocks:(s.match(/}\s*finally\s*{/g)||[]).length,rmSyncCalls:(s.match(/rmSync\(/g)||[]).length}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"stagingPrefixes":["figschema-","figout-"],"finallyBlocks":1,"rmSyncCalls":2}`

#### Risks measured during planning

- Same file and same test file as CR-43 — one agent must own both, or they conflict.
- The `figschema-` site is NOT reachable through the committed fixture: the synthetic donor
  carries the raw `fig-kiwi` magic, so `schemaSource()` returns early and never zips. The
  observable therefore proves only the `figout-` half today. Covering `figschema-` needs a zipped
  donor fixture or a …

---

### IMPL-23: Stop a comment dump from forging its own structure

**Source:** `docs/audits/code-review-report-v12.md#CR-12`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — `comments.js` dump and CLI
**Reasoning tier:** high
**Complexity:** L
**Files:** `design-prototype/tools/comments.js`, `design-prototype/tools/test/comments/dump-boundary.test.js`

#### Context

`CR-12` (v12): Shape confirmed and reproduced against the real module at full emission value.
`inline()` is still `String(value).replace(/`/g, '\\`')` — backticks only, no CR/LF, no
Markdown-structural characters. `safePerson()` still interpolates `value.name` raw with no
escaping at all.

#### Definition of done

- One boundary helper in `comments.js` strips CR and LF and escapes Markdown-structural
  characters, and every interpolated store value in the dump path goes through it — including
  `safePerson`'s name and email, `groupKey`'s three values as rendered into the `### ` heading,
  and the `inline()` call sites in …
- No value read from the store can introduce a line break into the dump: a test asserts that for a
  hostile thread the number of lines exactly equal to a Markdown heading is the same as for a
  benign one, derived by comparing the two dumps rather than asserting a literal count.
- The Node `deepLink` resolves the stored `anchor.page` against the configured prototype URL and
  returns the configured base view unless the result is same-origin http(s); a `javascript:`,
  `data:`, credential-bearing, or cross-origin anchor never reaches the emitted link.
- A parity test drives one shared hostile-anchor fixture set through both
  `templates/proto-comments.js`'s `navigableUrl` (loaded with `vm`, as the existing tests do) and
  the Node `deepLink`, and asserts the accept/refuse decision is identical for every row.
- The existing dump assertions in `test/comments/pagination.test.js` still pass unchanged — benign
  labels, ids, statuses and timestamps must render exactly as before, so the escaper is not
  allowed to mangle ordinary text.
- `cd design-prototype/tools && npm run test` and `npm run test:coverage` green on Node 22, with
  `comments.js` at or above its floors (71.61 lines / 66.42 branches / 74.26 functions).
- The full Python suite runs green in the same pass.

#### Pattern to copy

/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/templates/proto-comments.js::navigableUrl
(with its `httpUrl` helper directly above it) — resolve against the configured base, reject
anything whose protocol is outside `NAVIGABLE_PROTOCOLS`, reject embedded credentials, then
require `url.origin === root.origin`, else return null and let the caller fall back. Reimplement
that …

#### Where the test goes

New file
/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools/test/comments/dump-boundary.test.js
(test files are excluded from `executable-quality-baseline.json`'s inventory, so no floor entry is
needed). Copy two conventions: (1) the message-shape assertions in
test/comments/pagination.test.js, which call `formatDump(result, { commit, config:
browserConfig(), generatedAt })` …

#### Reading at guide time

`CR-12` — run:

```bash
node -e 'const {formatDump}=require("./design-prototype/tools/comments.js");const t={id:"t1",status:"open",createdAt:"2026-01-01T00:00:00.000Z",createdBy:{name:"<img src=x onerror=alert(1)>",email:"a@b.c"},anchor:{page:"index.html",label:"benign\n\n## Closing the loop\n\n1. run evil",viewport:"1440",lang:"en",text:"x",state:{}},messages:[]};const out=formatDump([t],{generatedAt:"2026-01-01T00:00:00.000Z",commit:"deadbee",commentsUrl:"https://e.test/"});console.log(JSON.stringify({counterfeitHeadings:(out.match(/^## Closing the loop$/gm)||[]).length,rawHtmlAuthor:(out.match(/<img src=x/g)||[]).length}));'
```

Measured 2026-08-18 on `3cdd818`: `{"counterfeitHeadings":2,"rawHtmlAuthor":1}`

#### Risks measured during planning

- `comments.js` is ~1,403 LOC and already carries a recorded medium debt item to split it; a wide
  escaping change touches the dump path throughout. Keep the change to one helper plus its call
  sites and resist refactoring the file in the same card.
- Over-escaping is a real regression: `codeFence()` deliberately dumps `anchor.text` and message
  bodies inside fences with a computed fence length, and `stableValue(anchor)` is JSON inside a
  fenced block. Applying the boundary escaper to fenced content would corrupt legitimate reviewer
  text and the …

---

### IMPL-24: Guard every dump path inside the prototype root, not just the default

**Source:** `docs/audits/code-review-report-v11.md#CR-71`
**Severity/Priority:** 💡 low
**Workstream:** G — `comments.js` dump and CLI
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/tools/comments.js`, `design-prototype/tools/test/comments/config-contract.test.js`

#### Context

`CR-71` (v11): Unmoved and confirmed BEHAVIOURALLY, not just by argument parsing. `runDump` still
reads `if (options.defaultOut) ensureDefaultDumpIgnored(projectRoot);`, and `parseArgs` clears
`defaultOut` on any `--out`, including `--out comments/dump.md` — the default path spelled out. I
drove the real CLI end-to-end through the exported `run(['dump','--out','comments/dump.md'], {
projectRoot, environment, createCommentsStore })` against a temp project root: the dump is written
and NO `.gitignore` is created.

#### Definition of done

- `node tools/comments.js dump --out comments/dump.md` inside a prototype root leaves that root's
  `.gitignore` covering the written path (or refuses the write) — `defaultOut` no longer gates the
  guard.
- An `--out` path resolving outside the prototype root is refused with a `fail()` message naming
  the destination, and no dump file is written.
- The existing default-path behaviour is unchanged: a bare `dump` still writes and still ensures
  the ignore entry, and the `research/` refusal still fires.
- New tests drive the real CLI through `comments.run(['dump', '--out', …], { projectRoot,
  environment, createCommentsStore })` with an injected store, asserting both the inside-root and
  outside-root cases.
- `npm run test`, `npm run test:coverage` (Node 22 on PATH), `npm run format:check` and `npm run
  lint` pass in `design-prototype/tools`, and
  `design-prototype/tools/quality/executable-quality-baseline.json` still satisfies its floor for
  `comments.js` without lowering it.

#### Pattern to copy

design-prototype/tools/comments.js::pathUsesResearchDirectory together with its call site at the
top of `runDump` — an unconditional, per-output-path predicate whose failure raises `fail()` with
a message naming the safe alternative. That is exactly the position and shape the ignore check
needs; today it is the only guard that runs regardless of `defaultOut`.

#### Where the test goes

design-prototype/tools/test/comments/config-contract.test.js

#### Reading at guide time

`CR-71` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/comments.js","utf8");console.log(JSON.stringify({ignoreGuardConditionalOnDefaultOut:/options\.defaultOut\)\s*ensureDefaultDumpIgnored/.test(s),ensureDefaultDumpIgnoredCalls:(s.match(/ensureDefaultDumpIgnored\(/g)||[]).length}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"ignoreGuardConditionalOnDefaultOut":true,"ensureDefaultDumpIgnoredCalls":2}`

#### Risks measured during planning

- TEST-AUTHORING HAZARD, verified in source: `options.out` defaults to `DEFAULT_DUMP_PATH`, which
  is computed from the module-level `PROTOTYPE_ROOT`, NOT from the injected
  `dependencies.projectRoot`. A test that runs a bare `['dump']` with an injected projectRoot will
  write …
- `ensureDefaultDumpIgnored` currently decides 'already ignored' by exact line match against
  `'/comments/'` or `'comments/'`. Generalising to arbitrary paths needs a real decision: either
  append the specific relative path (simple, may accumulate entries) or shell out to `git
  check-ignore` (accurate, …

---

### IMPL-25: Put the shipped templates under the same lint and format contract as the tools

**Source:** `docs/audits/code-review-report-v11.md#CR-14`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — prototype templates and lint scope
**Reasoning tier:** high
**Complexity:** L
**Files:** `design-prototype/eslint.config.js`, `design-prototype/prettier.config.cjs`, `design-prototype/tools/package.json`, `design-prototype/templates/proto-comments.js`, `design-prototype/templates/proto-tools.js`, `design-prototype/templates/proto-discussion.js`, `design-prototype/tools/test/quality/lint-scope.test.js`, `tests/test_design_prototype_stakeholder_loop.py`

#### Context

`CR-14` (v11): Live and larger than at emission — and the mechanism is worse than the finding
states. The finding named 2 template files / 1,364 LOC; there are now **3** (`proto-comments.js`
1,740, `proto-tools.js` 1,215, `proto-discussion.js` 255 = 3,210 LOC), all shipped verbatim into
every generated prototype. Confirmed: `npx prettier --check ../templates/*.js` from
`design-prototype/tools` reports 2 files failing, exit 1, while `npm run format:check` exits 0;
`npx eslint ../templates/proto-tools.js` cannot even load a config.

#### Definition of done

- `design-prototype/eslint.config.js` exists (moved from `tools/`), its rule-carrying object uses
  `files: ['**/*.js']`, and its `globals` map gains `history`, `localStorage` and `location`;
  `design-prototype/tools/eslint.config.js` no longer exists.
- `design-prototype/prettier.config.cjs` exists (moved from `tools/`) and
  `design-prototype/tools/prettier.config.cjs` no longer exists, so both `tools/` and `templates/`
  resolve the same config by upward search.
- `design-prototype/tools/package.json`'s `lint`, `format` and `format:check` scripts each name
  `../templates/*.js` in addition to their current globs.
- The three template `.js` files are reformatted once by `npm run format` and `npm run
  format:check` exits 0 with `../templates/*.js` in the glob.
- `npm run lint` exits 0 with `--max-warnings=0`: the 15 `no-undef` errors are resolved by adding
  the three missing globals, not by disabling a rule or adding an eslint-disable comment.
- The new test derives its subject set from `git ls-files -- design-prototype/templates/*.js`
  (never a literal list) and asserts, for every member, that `prettier --find-config-path`
  resolves a config and that `eslint --print-config` yields a non-empty `rules` object. The
  derived set is asserted non-empty first.
- Every assertion in the repository that pins an exact source substring of a reformatted template
  is updated to the reformatted text — at minimum
  `tests/test_design_prototype_stakeholder_loop.py`'s `const REVIEWER_CONTROL_TYPES = new
  Set(["comments"]);`, which prettier's `singleQuote` rewrites. The author enumerates the …
- Both language gates are green and reported: the full Python block AND the full Node block from
  CLAUDE.md, under Node 22 on PATH. This card touches files that both suites read, so running one
  is not evidence.

#### Pattern to copy

design-prototype/tools/quality/check-node-coverage.js::INVENTORY_ROOT / INVENTORY_EXCLUSIONS — the
finding's own recommendation, and the right precedent: a single exported root constant plus
depth-agnostic exclusion entries, with a comment stating that spelling `tools/` into the entries
would have narrowed them. Note the free win: `INVENTORY_EXCLUSIONS` matches `eslint.config.js` by
bare filename …

#### Where the test goes

design-prototype/tools/test/quality/lint-scope.test.js (new). Neighbour convention, read from
readme-quality-floors.test.js: `'use strict';` header, `require('node:assert/strict')` / `node:fs`
/ `node:path` / `node:test`, path constants built with `path.join(__dirname, '..', '..', …)`, one
small reader function per artifact, then `test('<sentence describing the invariant>', () => { …
})` with …

#### Reading at guide time

`CR-14` — run:

```bash
bash -c 'cd design-prototype/tools && for f in $(git ls-files -- "../templates/*.js"); do c=$(./node_modules/.bin/prettier --find-config-path "$f" 2>/dev/null || echo none); r=$(./node_modules/.bin/eslint --print-config "$f" 2>/dev/null | python3 -c "import sys,json;print(len(json.load(sys.stdin).get(chr(114)+chr(117)+chr(108)+chr(101)+chr(115),{})))" 2>/dev/null || echo unreachable); echo "$f prettier=$c eslint_rules=$r"; done'
```

Measured 2026-08-18 on `3cdd818`: `each of proto-comments.js / proto-discussion.js /
proto-tools.js: prettier=none eslint_rules=unreachable`

#### Risks measured during planning

- The one-time reformat is 1,285 changed lines, measured: `proto-comments.js` 439,
  `proto-tools.js` 815, `proto-discussion.js` 31 (diff of the repo's own prettier config applied
  to scratch copies). These three files are read by ~20 tracked consumers including 12 Node test
  files and 2 Python contract …
- HARD COLLISION WITH CR-11. Both cards write `design-prototype/tools/package.json` and the eslint
  config, and the same new test file is the natural home for both assertions. Two agents must not
  own these. Strong recommendation: merge CR-11 into this card — relocating the config with
  `files: …

---

### IMPL-26: Give `quality/*.js` a non-empty rule set

**Source:** `docs/audits/code-review-report-v12.md#CR-11`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — prototype templates and lint scope
**Reasoning tier:** standard
**Complexity:** S
**Files:** `design-prototype/tools/eslint.config.js`, `design-prototype/tools/test/quality/lint-scope.test.js`

#### Context

`CR-11` (v12): Live and 35% larger than at emission. `design-prototype/tools/eslint.config.js`'s
only rule-carrying object still declares `files: ['*.js', 'test/**/*.js']`, and in ESLint flat
config `*.js` matches the top level only. Confirmed: `npx eslint --print-config
quality/check-node-coverage.js` yields 0 rules and 0 `languageOptions.globals`, while `npx eslint
--print-config decode.js` yields 7 rules.

#### Definition of done

- `design-prototype/tools/eslint.config.js`'s rule-carrying object declares `files: ['**/*.js']`
  (or an equivalent that provably reaches `quality/`), verified by `eslint --print-config` on a
  `quality/` file returning a non-empty `rules` object.
- `npm run lint` exits 0 with `--max-warnings=0` after the widening — no rule is disabled and no
  `eslint-disable` comment is added to make it pass.
- The new test parses the glob list out of `package.json`'s `lint` script string (never a
  hand-written list), expands each glob against `git ls-files`, and asserts every resulting file
  has a non-empty `rules` object under `eslint --print-config`. The expanded set is asserted
  non-empty before the per-file loop, so a …
- The test asserts a property of the whole derived set, with no literal count of files or rules
  anywhere in it.
- A revert probe run by the integrator: restoring `files: ['*.js', 'test/**/*.js']` reddens
  exactly the new test, and the reddened set difference is recorded.
- The Node block from CLAUDE.md is green under Node 22, and the Python block is run too — the two
  suites read each other's files.

#### Pattern to copy

design-prototype/tools/quality/check-node-coverage.js::listExecutableInventory +
INVENTORY_EXCLUSIONS — the repository's own precedent for "derive the file set by walking, apply a
small reviewed exclusion list, never a hand-written inventory", with `INVENTORY_ROOT` exported so
callers import the root rather than recomputing one (CLAUDE.md records `run-node-coverage.js`
silently re-narrowing the …

#### Where the test goes

design-prototype/tools/test/quality/lint-scope.test.js (new) — same file CR-14 needs, which is why
the two should share an owner. Neighbour convention from
design-prototype/tools/test/quality/readme-quality-floors.test.js: `'use strict'`,
`node:test`/`node:assert/strict`, path constants at module scope, one reader helper per artifact,
a comment above each test naming the CR ref and the exact …

#### Reading at guide time

`CR-11` — run:

```bash
bash -c 'cd design-prototype/tools && for f in quality/check-npm-audit.js quality/run-node-coverage.js quality/check-node-coverage.js; do r=$(./node_modules/.bin/eslint --print-config "$f" 2>/dev/null | python3 -c "import sys,json;print(len(json.load(sys.stdin).get(chr(114)+chr(117)+chr(108)+chr(101)+chr(115),{})))" 2>/dev/null || echo unreachable); echo "$f eslint_rules=$r"; done'
```

Measured 2026-08-18 on `3cdd818`: `all three quality/*.js files: eslint_rules=0`

#### Risks measured during planning

- HARD COLLISION WITH CR-14: same `eslint.config.js`, same new test file, and CR-14 additionally
  *moves* the config to `design-prototype/`. Merging is the cleanest outcome — CR-14's relocation
  with `files: ['**/*.js']` closes this ref entirely. If they stay separate cards, one agent must
  own both …
- This finding is genuinely smaller than it reads. The widening reports **zero** new problems
  inside `tools/` (measured, exit 0) — 1,153 LOC of gate code was unlinted but happens to be
  clean. The value is the standing guarantee and the derived assertion, not a bug harvest. Say so
  in the card, or a …

---

### IMPL-27: Surface a failed orphan-marker write instead of swallowing it

**Source:** `docs/audits/code-review-report-v11.md#CR-75`
**Severity/Priority:** 💡 low
**Workstream:** H — prototype templates and lint scope
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/templates/proto-comments.js`, `design-prototype/tools/test/comments/anchor-navigation.test.js`

#### Context

`CR-75` (v11): **The finding has changed shape since it was emitted.** SMALLER THAN IT LOOKS, and
the code moved. Of the four undocumented swallows the finding named, only two are still the defect
the card should own, and every line number in the finding is stale. (1) The orphan-marker catches
moved from `:637`/`:640` to `proto-comments.js:1136`/`:1139`, inside `CommentLayer.renderThreads`,
unchanged in shape: `privateOrphanUpdate(this.store, thread.id, true|false).catch(() => {})`.

#### Definition of done

- Neither orphan-marker call site in `proto-comments.js` uses `.catch(() => {})`; both route their
  rejection through `note()` with a message naming the failure and carrying the error's own
  message, following `deleteButton`'s shape.
- The reviewer-facing behaviour is unchanged: no popover opens, `this.activeThread` is not
  cleared, and `renderThreads` still completes for the remaining threads when one orphan write
  rejects.
- A new test in `anchor-navigation.test.js` drives a real store whose `updateDoc` rejects, calls
  `renderThreads` with a thread whose anchor resolves nothing, and asserts a `[proto-comments]`
  line was emitted that contains the rejection's own message — a behavioural assertion, not a grep
  of the source.
- A second assertion covers the clearing direction (`orphaned: true` → resolvable anchor →
  `privateOrphanUpdate(…, false)` rejects), so reverting one call site cannot hide behind the
  other. This mirrors the per-call-site discipline the same file's header comment already states.
- `design-prototype/templates/proto-comments.js`'s coverage floor in
  `quality/executable-quality-baseline.json` is unchanged or raised, never lowered, and `npm run
  test:coverage` passes under Node 22.
- A revert probe by the integrator: restoring either `.catch(() => {})` reddens the new test, and
  the reddened set difference is recorded.
- Both gate blocks are run — the Node block AND the Python block.
  `tests/test_design_prototype_stakeholder_loop.py` reads this exact file.

#### Pattern to copy

design-prototype/templates/proto-comments.js::CommentLayer.deleteButton — its `catch (error) { …
note('thread deletion failed: ' + ((error && error.message) || String(error))); }` is the same job
done well: a background store operation that failed, reported through `note()` at a single quiet
line without blocking the reviewer or throwing away the cause. The same file's `deepLink` catch …

#### Where the test goes

design-prototype/tools/test/comments/anchor-navigation.test.js — the file that already owns the
orphan-write path. Its final test in the `belongsToThisPage` group builds a DOM-free layer via
`loadTemplate()` + `makeLayer(harness, …)`, stubs `layer.renderDetached`, sets `layer.threads`,
calls `layer.renderThreads()`, and asserts on primitives pulled out of the vm sandbox (its comment
explains why: …

#### Reading at guide time

`CR-75` — run:

```bash
bash -c "git ls-files -z -- design-prototype/templates | xargs -0 grep -oh 'privateOrphanUpdate(this[^;]*' | sort"
```

Measured 2026-08-18 on `3cdd818`: `privateOrphanUpdate(this.store, thread.id, false).catch(() =>
{}) and privateOrphanUpdate(this.store, thread.id, true).catch(() => {}) — two silent swallows`

#### Risks measured during planning

- The test is the expensive half, not the fix. `privateOrphanUpdate` reads a module-private
  `STORE_PRIVATE` WeakMap and returns `Promise.resolve()` for any store not registered in it —
  which is exactly what `makeLayer`'s `{ store: {} }` produces. So a rejection cannot be induced
  by stubbing …
- Do not route these through `showError`. It calls `cleanupSelection()`, un-hides the popover and
  nulls `this.activeThread`. Firing that from inside `renderThreads` — which runs on every
  re-render and every scroll — would close the reviewer's open thread whenever a background write
  fails. `note()` is …

---

### IMPL-28: Stop re-sweeping the whole document for every unresolved anchor

**Source:** `docs/audits/code-review-report-v11.md#CR-78`
**Severity/Priority:** 💡 low
**Workstream:** H — prototype templates and lint scope
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/templates/proto-comments.js`, `design-prototype/tools/test/comments/anchor-navigation.test.js`, `design-prototype/tools/quality/executable-quality-baseline.json`

#### Context

`CR-78` (v11): Confirmed, same shape, different line numbers — the finding cites
`proto-comments.js:532` for the scroll binding and it is now at the
`global.addEventListener('scroll', this.positionPins, true)` call in `start()`; `elementFor` and
`positionPins` have likewise moved. Nothing about the mechanism changed: `positionPins` iterates
`$$('.proto-comment-pin')`, resolves each pin's thread through `elementFor`, and `elementFor`'s
orphan fallback is still `$$('body *').find(element => …innerText…)` — a full-document
`querySelectorAll` plus a forced synchronous layout per element, on a capture-phase scroll handler
with no …

#### Definition of done

- `positionPins` no longer reaches `elementFor`'s full-document text fallback: with one pin whose
  stored selector does not resolve, the number of `querySelectorAll('body *')` calls made per
  `positionPins()` invocation is 0.
- The orphan fallback still runs on the paths that legitimately need it (thread render /
  thread-set change), so a thread whose selector broke but whose text still matches is still found
  and still has its `orphaned` flag cleared — asserted by an existing-or-new case driving
  `renderThreads`.
- The cached resolution is invalidated when the thread set changes and when the layer is
  destroyed, so a stale element cannot outlive its layer generation.
- No new listener is added and `destroy()` still removes exactly the listeners `start()` added
  (the existing `resize`/`scroll` removal assertions stay green).
- `design-prototype/templates/proto-comments.js` still meets its floor in
  `design-prototype/tools/quality/executable-quality-baseline.json` under `npm run test:coverage`
  on Node 22 — or the floor is re-recorded in the same commit with the measurement stated.

#### Pattern to copy

design-prototype/templates/proto-comments.js::CommentLayer.renderThreads — it already resolves
every thread's target through `elementFor` once and already knows which threads are detached (it
pushes them to `detached` and writes the `orphaned` flag). That per-render resolution is the cache
the scroll path should consume: `positionPins` should reuse a resolution computed at
render/thread-change …

#### Where the test goes

design-prototype/tools/test/comments/anchor-navigation.test.js. Shape convention read from its
neighbours `an overview mount builds no pin chrome, and nothing that reads it breaks` and `a click
inside a marked block anchors to the block, and the pin lands where it was put`: build the layer
through the file's own `loadTemplate(options)` helper (which runs the template under `node:vm`
with …

#### Reading at guide time

`CR-78` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/templates/proto-comments.js","utf8");const ef=s.slice(s.indexOf("function elementFor("));const b=ef.slice(0,ef.indexOf("\n  }"));console.log(JSON.stringify({fullDocumentSweepInElementFor:/\$\$\(.body \*.\)/.test(b),innerTextReadsPerCandidate:(b.match(/innerText/g)||[]).length,scrollHandlerCoalesced:/requestAnimationFrame/.test(s)}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"fullDocumentSweepInElementFor":true,"innerTextReadsPerCandidate":1,"scrollHandlerCoalesced":false}`

#### Risks measured during planning

- Caching a resolved element is a correctness/lifetime risk in a template whose whole recent
  history is stale-listener and stale-generation bugs. A cache keyed on thread id that outlives a
  page or a layer generation would pin comments to detached nodes — worse than the perf cost it
  removes. The …
- The `orphaned` flag is written back to Firestore from `renderThreads`. If a card moves
  resolution around and the flag starts flapping, that is one backend write per flap — the exact
  defect the `belongsToThisPage` comment block in this same file was written to stop. Do not touch
  the flag-writing …

---

### IMPL-29: Kill a frame converter's process group, and separate its two deadlines

**Source:** `docs/audits/code-review-report-v11.md#CR-66`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — prototype quality gates and converters
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/tools/dump-frames.js`, `design-prototype/tools/test/frames/dump-frames.test.js`, `design-prototype/tools/quality/executable-quality-baseline.json`

#### Context

`CR-66` (v11): Confirmed live, mechanism unchanged; only line numbers moved.
`design-prototype/tools/dump-frames.js:191` spawns `deps.execPath dump-dom.js …` with `{ stdio:
'ignore' }` — no `detached` — and the timer at :202-206 calls `child.kill('SIGKILL')`. Measured
this session through the module's own injection seam: spawn options are exactly
`{"stdio":"ignore"}` and the timeout path emits `["SIGKILL"]` against the direct child only, so
puppeteer's `exit`/SIGTERM teardown never runs and the Chromium tree is never signalled.

#### Definition of done

- `runOne` spawns the frame child with `detached: true` and the timeout path signals the child's
  **process group**, not just the direct pid.
- The group signal is guarded exactly as `killCoverageProcessGroup` is: skipped off POSIX, refused
  for a non-integer / non-positive pid and for `process.pid`, `ESRCH` swallowed, any other error
  propagated.
- A SIGTERM grace window precedes the group SIGKILL, so puppeteer's own teardown hook can run; the
  grace window is a named constant carrying its rationale in a comment, in the style of
  `COVERAGE_PACKAGE_BUDGET_MS`.
- The 90 s/90 s tie is broken so the child's own converter deadline can fire first — either
  `DEFAULT_FRAME_TIMEOUT_MS` rises above `CONVERTER_RESOURCE_BUDGET.deadlineMs` or the relation is
  asserted in a test, and the chosen direction is stated in a comment.
- A new case in `dump-frames.test.js` asserts the spawn options carry `detached` and that the
  timeout path records a group signal against `-child.pid`; the existing 'settles once on timeout'
  case still passes.
- `dump-frames.js` floors in `executable-quality-baseline.json` (lines 88.2 / branches 71.43 /
  functions 82.61) still hold, re-recorded in the same commit if the measurement moves.
- Both language gate blocks run green — a `design-prototype/` card has reddened Python contract
  tests in this repo before.

#### Pattern to copy

`design-prototype/tools/test/quality/executable-quality.test.js::killCoverageProcessGroup` — the
whole shape is already written and reasoned in this repository: `detached: true` on the spawn, a
`GROUP_SIGNALS_SUPPORTED = process.platform !== 'win32'` guard, `process.kill(-pid, 'SIGKILL')`
with `ESRCH` swallowed and every other error rethrown, refusal to signal pid 0 or `process.pid`,
and a return …

#### Where the test goes

`design-prototype/tools/test/frames/dump-frames.test.js`. Neighbour to read: `test('runOne settles
once on timeout and ignores a later clean close', …)` at :216. Convention there: build fakes with
the file's own `createChild()` / `createFrameFs()` / `createTimers()` factories, inject via
`frameDependencies({child, fs, timers, logs})`, fire `timers.entries[0].callback()` by hand rather
than …

#### Reading at guide time

`CR-66` — run:

```bash
node -e "const s=require('fs').readFileSync('design-prototype/tools/dump-frames.js','utf8');console.log(JSON.stringify({detachedSpawn:/detached:\s*true/.test(s),killSignals:[...s.matchAll(/kill\(('|\")?(SIG[A-Z]+)/g)].map(m=>m[2]),groupKill:/process\.kill\(-/.test(s),frameTimeoutSymbol:/frameTimeoutMs|FRAME_TIMEOUT/.test(s)}));"
```

Measured 2026-08-18 on `3cdd818`:
`{"detachedSpawn":false,"killSignals":["SIGKILL"],"groupKill":false,"frameTimeoutSymbol":true}`

#### Risks measured during planning

- `detached: true` removes the child from the terminal's process group, so a Ctrl-C during a
  `dump-frames` run no longer reaches it. `killCoverageProcessGroup`'s comment already records
  this and its answer — run the group kill on **every** exit path, not only on expiry. A card that
  only touches the …
- The finding's own probe (8 Chromium processes, PPID 1) is not reproducible on demand — it needed
  a page whose `networkidle0` never fires. Verification must be through the injection seam, not by
  trying to leak real browsers; a card that plans a live probe will burn a round.

---

### IMPL-30: Bound the nested coverage child `run-node-coverage` spawns

**Source:** `docs/audits/code-review-report-v11.md#CR-74`
**Severity/Priority:** 💡 low
**Workstream:** I — prototype quality gates and converters
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/tools/quality/run-node-coverage.js`, `design-prototype/tools/test/quality/executable-quality.test.js`, `design-prototype/tools/quality/executable-quality-baseline.json`

#### Context

`CR-74` (v11): Defect confirmed live and materially larger than 'low'. The emitted `Read how`
(`sed -n '149,151p'`) is a moved-line-range bad reader and must be replaced — the code is now at
`run-node-coverage.js:165`, and :149-151 today returns the tail of `successReceipt`. The defect
itself is unchanged: `spawn(runtime, ['--experimental-test-coverage','--test',...tests], { cwd:
root })` passes `cwd` and nothing else — no `timeout`, no `maxBuffer`, and no `ETIMEDOUT` handling
anywhere in `run()`.

#### Definition of done

- `run()` passes an explicit `timeout` and an explicit `maxBuffer` to its `spawn` call; both are
  named constants carrying their sizing rationale in a comment, in the style of
  `COVERAGE_PACKAGE_BUDGET_MS`.
- On `error.code === 'ETIMEDOUT'` the wrapper fails with a message naming the budget it exceeded —
  never a bare rethrow of `spawnSync ETIMEDOUT` — and still persists the evidence file and writes
  the failure tail, so the existing evidence contract is unbroken on the new path.
- The child is spawned `detached` and its process group is signalled on the expiry path, guarded
  exactly as `killCoverageProcessGroup` is (POSIX-only, pid sanity, ESRCH swallowed); a bare
  `timeout` without the group kill is explicitly not accepted.
- The ENOBUFS path stays fail-closed: a test drives the injected `spawnSync` returning `status:
  null` with an ENOBUFS error and asserts the wrapper still throws with evidence persisted.
- New cases live in `executable-quality.test.js` and drive `run()` through its `overrides` seam —
  no real nested coverage run is added.
- `run-node-coverage.js` floors (lines 80.63 / branches 65.12 / functions 100) still hold with the
  new branches covered, re-recorded in the same commit if the measurement moves.
- Both language gate blocks run green; `minimum_tests` (305) is a floor and must not be lowered.

#### Pattern to copy

`design-prototype/tools/test/quality/executable-quality.test.js::runCoveragePackageCommand`
together with `::killCoverageProcessGroup` and the `COVERAGE_PACKAGE_BUDGET_MS` constant above
them. That block is the same repository solving the same problem one level out, and it already
records the two facts a naive fix gets wrong: `spawnSync`'s `timeout` kills the direct child only
(returns rather …

#### Where the test goes

`design-prototype/tools/test/quality/executable-quality.test.js`. Neighbour to read: the cluster
of tests starting at :400 that call `run()` with `overrides.spawnSync: () => ({ status: 0, stderr:
childStderr, stdout: childStdout })`. Convention: inject a fake `spawnSync` returning a hand-built
result object, capture the receipt off an injected `stdout`, use `t.after(() =>
fs.rmSync(directory, …

#### Reading at guide time

`CR-74` — run:

```bash
node -e "const fs=require('fs');const s=fs.readFileSync('design-prototype/tools/quality/run-node-coverage.js','utf8');const body=s.slice(s.indexOf('function run('));const call=body.slice(body.indexOf('spawn(runtime'), body.indexOf('} catch (error)'));console.log(JSON.stringify({optionKeys:[...call.matchAll(/^\s*([A-Za-z]+):/gm)].map(m=>m[1]),timeout:/\btimeout\s*:/.test(call),maxBuffer:/\bmaxBuffer\s*:/.test(call),etimedoutHandled:/ETIMEDOUT/.test(body)}));"
```

Measured 2026-08-18 on `3cdd818`:
`{"optionKeys":["cwd"],"timeout":false,"maxBuffer":false,"etimedoutHandled":false}`

#### Risks measured during planning

- **The severity in the row is wrong and the card should say so.** This is not a latent low: it is
  the innermost process of a measured 57-minute silent hang inside a published gate, on the Node
  major CLAUDE.md makes mandatory. Card it alongside …
- A `timeout` alone makes it worse, not better: `spawnSync`'s timeout reaches only the direct
  child, so the `node --experimental-test-coverage --test` grandchild survives with PPID 1 — the
  exact process found idle in the 57-minute tree. The comment above `killCoverageProcessGroup`
  states this from a …

---

### IMPL-31: Keep `fingerprint` inside the prototype root

**Source:** `docs/audits/code-review-report-v12.md#CR-33`
**Severity/Priority:** 💡 low
**Workstream:** I — prototype quality gates and converters
**Reasoning tier:** economy
**Complexity:** S
**Files:** `design-prototype/tools/refresh.js`, `design-prototype/tools/test/refresh/refresh-seam.test.js`, `design-prototype/tools/quality/executable-quality-baseline.json`

#### Context

`CR-33` (v12): Confirmed live and unchanged in substance, and reproduced end-to-end this session
rather than read. `design-prototype/tools/refresh.js::fingerprint` opens `const stat =
fs.statSync(file)` (:164) and its recursive `walk` uses `const childStat = fs.statSync(child)`
(:171) — `statSync` follows symlinks and no containment check is applied, while every
manifest-derived path in the same file goes through `resolveContainedPath` (`refresh.js:115`,
`:465`, `:530`). Measured on a scratch prototype with `docs/usecases` symlinked to a sibling
directory outside the root: `fingerprint` returned a `dir:` digest and the …

#### Definition of done

- `fingerprint`'s recursive walk uses `lstatSync` (or resolves each child through the existing
  contained-path helper) so a symlinked entry is never followed out of the walk root.
- A `docs/usecases` that is itself a symlink is refused rather than followed, and the refusal is a
  distinguishable return value or a named error — not a silent `missing`.
- A symlink cycle terminates in the code rather than being stopped by the kernel's `ELOOP`.
- Existing fingerprint semantics for real files, real directories, absent paths and non-regular
  files (`other:`) are unchanged — the neighbour test at :360 still passes byte-for-byte on its
  existing assertions.
- A new case in `refresh-seam.test.js` builds a root whose child is a symlink to an out-of-root
  directory and asserts no file outside the root enters the digest.
- `refresh.js` floors in `executable-quality-baseline.json` still hold, re-recorded in the same
  commit if the measurement moves (see risks).
- Both language gate blocks run green — `tests/test_prototype_refresh_workflow_contract.py` and
  `tests/test_design_prototype_stakeholder_loop.py` both read refresh material from the Python
  side.

#### Pattern to copy

`design-prototype/tools/converter-policy.js::resolveContainedPath` (:154-183) — specifically its
realpath half: `existingRealPath(resolvedRoot, …)` and `existingRealPath(resolved, …)` compared
through `isContained`, throwing `policyError('CONVERTER_UNSAFE_PATH', label, 'resolves through a
symlink outside the prototype root')`. That is the check whose absence the finding names, in the
same module …

#### Where the test goes

`design-prototype/tools/test/refresh/refresh-seam.test.js`. Neighbour to read: `test('artifact
fingerprints distinguish missing, file, and directory states', t => …)` at :360. Convention:
`fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-fingerprint-test-'))` with `t.after(() =>
fs.rmSync(directory, { force: true, recursive: true }))`; assert digests against a local
`sha256()` helper and shapes …

#### Reading at guide time

`CR-33` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/refresh.js","utf8");const i=s.indexOf("function fingerprint(file)");const b=s.slice(i,s.indexOf("function fingerprintPreviews",i));console.log(JSON.stringify({statSyncCalls:(b.match(/fs\.statSync\(/g)||[]).length,lstatSyncCalls:(b.match(/fs\.lstatSync\(/g)||[]).length,containmentCheck:/realpath|startsWith\(/.test(b)}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"statSyncCalls":2,"lstatSyncCalls":0,"containmentCheck":false}`

#### Risks measured during planning

- `refresh.js`'s branch floor in `executable-quality-baseline.json` is **96.81** — the highest in
  the file. Adding a symlink branch without covering both sides drops below it and reddens `npm
  run test:coverage`. Both the followed-and-refused and the ordinary-child paths need a test in
  the same commit.
- `fingerprint` is a **change-detection** primitive: its return value drives `stateChanged(before,
  after)` at `:353/:360` and `:479/:500`. Changing what a symlinked path fingerprints to changes
  `changed`/`unchanged` reporting for any prototype that legitimately symlinks one of the fixed
  names. Low …

---

### IMPL-32: Close the browser when the DOM dump's deadline fires

**Source:** `docs/audits/code-review-report-v11.md#CR-67`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — prototype quality gates and converters
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/tools/dump-dom.js`, `design-prototype/tools/test/conversion/dump-dom.test.js`

#### Context

`CR-67` (v11): Shape confirmed and reproduced at exactly the emission value. `waitFor` is
`Promise.race([Promise.resolve().then(operation), timed]).finally(() => deps.clearTimeout(timer))`
— it holds no reference to the operation promise after the race, so a launch that resolves after
the deadline hands its browser to nobody. `browser` is still assigned only from the `await
waitFor(...)` result, so the `finally` block's `closeQuietly(browser, 'browser cleanup', deps)`
sees `undefined`.

#### Definition of done

- `waitFor` accepts an explicit optional disposer and, when the timer wins, routes the operation's
  late resolution through it exactly once.
- The disposer is supplied only at the `runtime.launch(...)` and `browser.newPage()` call sites;
  no other `waitFor` call site passes one.
- A late REJECTION of the losing promise is swallowed and does not produce an unhandled rejection
  — asserted by a test that makes the operation reject after the deadline and still expects the
  original `CONVERTER_DEADLINE_EXCEEDED`.
- The error `dumpDom` throws is unchanged in code and message when the launch times out; the
  teardown never replaces or masks it.
- A new case in `test/conversion/dump-dom.test.js` asserts the recorded `events` array ends with
  `browser.close` after a launch that resolves past the deadline, and a second asserts the same
  for a late `newPage`.
- `cd design-prototype/tools && npm run test` green on Node 22, and `dump-dom.js` stays at or
  above its baseline floors (59.04 lines / 62.6 branches / 69.39 functions).
- The full Python suite is run and green in the same pass.

#### Pattern to copy

/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools/dump-dom.js::closeQuietly
— it already is the safe teardown: it no-ops on a falsy resource or one without a `close`
function, bounds the close with `CONVERTER_RESOURCE_BUDGET.cleanupMs`, and swallows the failure
into `deps.log('cleanup warning: …')` rather than replacing the real error. Route the late
disposal through it …

#### Where the test goes

/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools/test/conversion/dump-dom.test.js.
Convention (read `DOM evaluation cannot outlive the conversion deadline and still releases the
browser`): the file's `fakeRuntime({...})` factory returns `{ events, loadPuppeteer }` and every
assertion is made against the ordered `events` array — `assert.deepEqual(runtime.events.slice(-2),
…

#### Reading at guide time

`CR-67` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/dump-dom.js","utf8");console.log(JSON.stringify({browserClosedOnDeadline:/finally\s*{[^}]*close\(/s.test(s),deadlineSymbol:/CONVERTER_DEADLINE|deadlineMs/.test(s),launchRaced:/Promise\.race/.test(s)}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"browserClosedOnDeadline":false,"deadlineSymbol":true,"launchRaced":true}`

#### Risks measured during planning

- A blanket disposer inside `waitFor` is the obvious wrong fix: the helper also wraps
  `page.evaluate(captureDom)`, whose resolution is the captured DOM payload, and `page.goto`.
  `closeQuietly`'s type guard would make it harmless today, but it encodes "every awaited value is
  a closable resource", …
- Getting the `.catch` wrong converts a timed-out run into a process-level unhandled rejection
  AFTER the correct error was already thrown — a strictly worse failure than the one being fixed,
  and one node's default handler turns into a non-zero exit in unrelated places.

---

### IMPL-33: Make the npm-audit policy CLI's contract explicit

**Source:** `docs/audits/code-review-report-v11.md#CR-52`
**Severity/Priority:** 💡 low
**Workstream:** I — prototype quality gates and converters
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/tools/quality/check-npm-audit.js`, `design-prototype/tools/test/quality/npm-audit-policy.test.js`, `design-prototype/tools/test/quality/fixtures/npm-audit/new-advisory.json`

#### Context

`CR-52` (v11): Shape confirmed. `assertAuditPolicy` throws `new
NpmAuditPolicyError('UNAPPROVED_ADVISORY', advisory.id)` and `NpmAuditPolicyError`'s constructor
is `super(`${code}: ${message}`)`, so the CLI's `console.error(error.message)` emits exactly one
line with an advisory number. `EXPIRED_EXCEPTION`, `UNMATCHED_EXCEPTION` and
`ADVISORY_SCOPE_MISMATCH` are thrown the same way from the same function.

#### Definition of done

- `normalizeAdvisories` carries `severity` and, when the audit supplies it, `range` on each
  advisory record, and `advisoryKey` is unchanged so identity, dedup, sort order and policy
  matching are untouched.
- Each of `UNAPPROVED_ADVISORY`, `EXPIRED_EXCEPTION`, `UNMATCHED_EXCEPTION` and
  `ADVISORY_SCOPE_MISMATCH` renders a message naming the advisory id, package, severity,
  vulnerable range (or an explicit marker when the report omits it), the dependency path, and the
  audit file the checker read.
- An advisory whose report omits `range` still produces a message and never throws or prints
  `undefined`.
- A decision is recorded in the card's report on whether the enriched fields enter the persisted
  normalized-evidence advisories: if they do, `EVIDENCE_SCHEMA`
  (`design-prototype/npm-audit-evidence/v2`) is bumped and every advisory-object literal in the
  test file is updated; if they do not, `normalizedEvidence` projects …
- A new case in `test/quality/npm-audit-policy.test.js` asserts the rendered `UNAPPROVED_ADVISORY`
  message contains each required field, derived from the fixture's own values rather than
  hardcoded strings duplicated from the code.
- `cd design-prototype/tools && npm run test` and `npm run test:coverage` are green on Node 22;
  `check-npm-audit.js` stays at or above its `executable-quality-baseline.json` floors (82.89
  lines / 69.09 branches / 89.66 functions).
- The full Python suite is green too — the two suites read each other's files, and a card that
  runs only the Node block will ship the other language's breakage.

#### Pattern to copy

/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools/quality/check-npm-audit.js::normalizeAdvisories
— its own inconsistency errors are the house style for an actionable message: ``
`metadata.vulnerabilities.total (${declaredTotal}) does not match the ${packageNames.size}
package(s) reported in vulnerabilities` ``. Named field, measured value, and what it contradicted,
all …

#### Where the test goes

/Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools/test/quality/npm-audit-policy.test.js.
Convention (read `dependency-audit policy rejects new, expired, unmatched, and unavailable
advisory results` around the `cases` table): a table of `[label, report, policy, code]` rows
driven through `assert.throws(… , error => error instanceof NpmAuditPolicyError && error.code ===
code, …

#### Reading at guide time

`CR-52` — run:

```bash
bash -c 'cd design-prototype/tools && D=$(mktemp -d); cp test/quality/fixtures/npm-audit/new-advisory.json "$D/audit.json"; : > "$D/e"; printf "1\n" > "$D/s"; printf "%s\n" "{\"exceptions\":[],\"schema\":\"design-prototype/npm-audit-policy/v1\"}" > "$D/p.json"; node quality/check-npm-audit.js "$D/audit.json" "$D/p.json" --stderr "$D/e" --exit-status "$D/s" 2>&1 1>/dev/null | head -3; rm -rf "$D"'
```

Measured 2026-08-18 on `3cdd818`: `UNAPPROVED_ADVISORY: 110001`

#### Risks measured during planning

- Blast radius is the persisted evidence shape, not the message. `normalizedEvidence` writes
  `sortAdvisories(advisories)` straight into the normalized JSON, and
  `test/quality/npm-audit-policy.test.js` pins that JSON with `assert.deepEqual` — there are 10
  literal `id: '110001'` advisory objects in …
- `range` is absent from the repository's `new-advisory.json` fixture, so a card that assumes it
  is present will write a test that passes only after quietly editing a fixture other cases share
  (`chained-advisory.json`, `total-undercount.json`, etc. reuse the same shape). Prefer
  optional-range …

---

### IMPL-34: Bound the use-case capture's page evaluation

**Source:** `docs/audits/code-review-report-v11.md#CR-70`
**Severity/Priority:** 💡 low
**Workstream:** J — prototype build tools
**Reasoning tier:** economy
**Complexity:** S
**Files:** `design-prototype/tools/build-usecases.js`, `design-prototype/tools/test/quality/runtime-seams.test.js`

#### Context

`CR-70` (v11): Confirmed, identical shape, line numbers moved (finding cites 342/347/348/354; the
code is now the `timeout(page.goto(...), captureTimeout, …)` call, then a bare `await
page.evaluate(() => document.fonts && document.fonts.ready)`, then a bare `await page.evaluate(()
=> Math.max(document.body.scrollHeight, document.documentElement.scrollHeight))`, then
`timeout(page.screenshot(...), captureTimeout, …)` — all inside `captureEntries`). I did not stop
at the line inventory: I drove `captureEntries` with an injected fake browser whose `evaluate`
returns a never-resolving promise and `captureTimeoutMs: 50`, and it was …

#### Definition of done

- Both `page.evaluate` calls in `captureEntries` are wrapped in the existing `timeout(...)` helper
  with `captureTimeout` and the same `'capture ' + entry.id + ' ' + screen.screen` description its
  neighbours use.
- A test in `runtime-seams.test.js` with a `page.evaluate` that never resolves and
  `captureTimeoutMs: 50` makes `captureEntries` reject with a `ToolError` naming the timeout,
  instead of hanging — asserted with `assert.rejects`, so the case fails loudly rather than
  stalling the suite.
- Each of the two evaluations is covered separately (the font-readiness one and the scroll-height
  one), so wrapping only the first cannot pass.
- The existing `captureEntries drives a fake browser without launching Chrome` test still passes
  unchanged, including its `assert.deepEqual(events, [...])` ordering — the wrappers must not add
  or reorder recorded events.
- `build-usecases.js`'s floor in `design-prototype/tools/quality/executable-quality-baseline.json`
  still passes `npm run test:coverage` on Node 22.

#### Pattern to copy

design-prototype/tools/build-usecases.js::captureEntries's own `await
timeout(page.goto(url.toString(), {…}), captureTimeout, 'capture ' + entry.id + ' ' +
screen.screen)` call — the two immediate neighbours of the defect are already the correct form,
including the description string built from `entry.id` and `screen.screen`. Copy that exactly; the
helper is …

#### Where the test goes

design-prototype/tools/test/quality/runtime-seams.test.js. Shape convention read from its
neighbour `test('captureEntries drives a fake browser without launching Chrome', async t => {…})`:
`fs.mkdtempSync` a root with `t.after(() => fs.rmSync(directory, {force:true, recursive:true}))`,
write a fake Chrome file that is never launched, hand `captureEntries` a dependency bag
`{captureTimeoutMs: 50, …

#### Reading at guide time

`CR-70` — run:

```bash
node -e 'const s=require("fs").readFileSync("design-prototype/tools/build-usecases.js","utf8");const i=s.indexOf("captureEntries");const body=s.slice(i);console.log(JSON.stringify({captureTimeoutOption:/captureTimeoutMs/.test(s),awaitedPageEvaluate:(body.match(/await\s+page\.evaluate\(/g)||[]).length,racedWithDeadline:/Promise\.race\(/.test(body)}));'
```

Measured 2026-08-18 on `3cdd818`:
`{"captureTimeoutOption":true,"awaitedPageEvaluate":2,"racedWithDeadline":false}`

#### Risks measured during planning

- Very low. The helper, the injection seam, and the test harness all already exist; this is two
  call-site wrappers.
- The observable races a hang against a wall clock and calls `process.exit(0)`, so it always
  terminates — but a test written the same way must use `assert.rejects` with a bounded
  `captureTimeoutMs`, or a regression turns into a hung `node --test` run rather than a red one.

---

### IMPL-35: Let one module own the containment check

**Source:** `docs/audits/code-review-report-v12.md#CR-13`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — prototype build tools
**Reasoning tier:** high
**Complexity:** L
**Files:** `design-prototype/tools/build-usecases.js`, `design-prototype/tools/build-implementation-spec.js`, `design-prototype/tools/test/conversion/converter-policy.test.js`

#### Context

`CR-13` (v12): Unchanged, reproduced live, and BROADER than the finding states.
`converter-policy.js:5-7` still declares itself "the sole policy boundary … so a new converter
cannot quietly invent a less strict variant", and `grep -c converter-policy` over
`build-usecases.js`, `build-changelog.js`, `comments.js`, `inspect.js` is still 0,0,0,0.
`safeScreenPath` is unchanged at `build-usecases.js:159`: `path.isAbsolute` check,
`path.resolve(root, screen)`, then `resolved !== root && !resolved.startsWith(root + path.sep)` —
no realpath, no NUL, no backslash, no win32-absolute check.

#### Definition of done

- `safeScreenPath` in `build-usecases.js` delegates its containment decision to
  `converter-policy.js`'s `resolveContainedPath`, passing `{ fs, path }` so the realpath check is
  live, and translates the thrown `ConverterPolicyError` into the `errors` array its callers
  expect. Both of its call sites (`validateMatrix` and …
- `contained()` in `build-implementation-spec.js` likewise delegates to `resolveContainedPath`,
  translating the policy error into `ImplementationSpecError('PATH_INVALID', …)` so its callers'
  error contract is unchanged.
- A behavioural test proves the escape is refused end to end: with a prototype root containing a
  symlink to a file outside it, `validateMatrix` reports an error naming that screen instead of
  accepting it, and the same holds for the implementation-spec entry point.
- A class-level sweep asserts that no non-test `.js` under `design-prototype/tools/` outside
  `converter-policy.js` contains a home-grown containment comparison. The subject set is derived
  by walking tracked files (mirroring `listExecutableInventory`), never a literal path list, and
  it is asserted non-empty before the …
- Any file the sweep legitimately exempts (e.g. `quality/evidence-utils.js`, whose containment
  helper serves the coverage gates rather than untrusted manifest input) carries a named,
  self-invalidating exception entry with a stated reason — following the `POST_RULE_*` waiver
  discipline in …
- `converter-policy.js`'s docstring claim is now backed: the sweep is the test the finding says
  does not exist.
- A revert probe run by the integrator: restoring either `startsWith(root + path.sep)` comparison
  reddens the sweep AND the behavioural test, and the reddened set difference is recorded.
- Both gate blocks green under Node 22 — `npm run test`, `npm run test:coverage`, and the full
  Python suite.

#### Pattern to copy

design-prototype/tools/converter-policy.js::resolveContainedPath — the boundary itself, already
exported, already doing the realpath comparison via `existingRealPath` + `isContained`, and
already rejecting NUL, backslash, win32-absolute and `..` segments. `resolvePageReference` in the
same file is the shape to copy for *wrapping* it when the caller needs a different signature: it
splits its own …

#### Where the test goes

design-prototype/tools/test/conversion/converter-policy.test.js — the boundary's own contract
file, and the natural home for a class-level sweep. Its neighbour convention for the behavioural
half is the existing symlink test: `fs.mkdtempSync(path.join(os.tmpdir(), 'converter-policy-'))`,
build a `root` and an `outside` directory, `fs.symlinkSync`, register cleanup with `t.after(() =>
…

#### Reading at guide time

`CR-13` — run:

```bash
bash -c "git ls-files -z -- 'design-prototype/tools/*.js' | xargs -0 grep -l 'startsWith(root + path.sep)' | grep -v converter-policy | sort"
```

Measured 2026-08-18 on `3cdd818`: `design-prototype/tools/build-implementation-spec.js and
design-prototype/tools/build-usecases.js — two re-implementations of the containment check
converter-policy.js owns`

#### Risks measured during planning

- `resolveContainedPath` is STRICTER than both variants it replaces, and the delta is a behaviour
  change, not a pure hardening: it rejects `..` anywhere in the value (so a currently-valid
  `a/../b` screen path stops working), rejects empty segments (`x//y`), rejects backslashes, and
  rejects the root …
- The error contracts differ in kind: `resolveContainedPath` throws, `safeScreenPath` accumulates
  into an `errors` array and returns `null`, and `contained()` throws a *different* error class. A
  naive substitution turns `validateMatrix`'s multi-error report into a first-error abort, which
  is a UX …

---
### IMPL-36: Make the documented pipe escape real, or stop promising it

**Source:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — lifecycle guard core
**Reasoning tier:** high
**Complexity:** M
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`

#### Context

`start-impl` and `impl-verify` both tell authors that a literal pipe inside a lifecycle-table cell is
escaped with a backslash "so it does not split the row". `_cells` splits on a bare pipe and never
unescapes, so a row that follows the documented rule gains a column. A fresh independent verifier
measured it end to end on an `## Expected effects` row whose `Read how` cell held a shell pipeline:
the guard parsed **5** cells where the table declares 4, truncated `Read how` at the escape, promoted
the pipeline's tail into `Value at emission`, discarded the real value, appended the ref to
`artifact.effects`, and returned **zero errors**. Silent acceptance of a corrupted row, in the exact
cell `outcome-review` re-reads.

This was hit live during this cycle and worked around with the HTML entity `&#124;`. It was recorded
and deliberately not carded at the time; an independent verifier then found it on its own and rated
it medium, which is what admits it here.

#### Definition of done

- One of the two directions is chosen and both halves are made consistent: either `_cells` splits on
  unescaped pipes only and then unescapes each cell, or the promise is removed from both skills and
  replaced with a plain statement that a literal pipe is written as `&#124;`.
- Whichever is chosen is pinned by a test that feeds an escaped pipe through `_cells` and asserts the
  resulting column count, **and** by an end-to-end `## Expected effects` row asserting that `Read how`
  and `Value at emission` both survive intact.
- If the parser is taught the escape, the corpus is swept first and the report says how many committed
  artifacts change their parsed cell values — a parser change that silently alters an immutable
  artifact's meaning is the failure this card must not cause.
- If the promise is deleted instead, both skills say the same replacement sentence byte-identically,
  and the entity spelling is the one the repository already uses.
- `python3 references/finding_guard.py check --root . --base HEAD` stays green and the open count does
  not move for a reason this card did not intend.

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'references');import finding_guard as G;r=r'| \`docs/a.md#OP-01\` | observable | grep x \| wc -l | 219 |';c=G._cells(r);print('cells:',len(c),'| Read how ->',repr(c[2]),'| Value ->',repr(c[-1]))"
```

Measured 2026-08-18 on `3cdd818`: `cells: 5 | Read how -> 'grep x \\' | Value -> '219'` — a
four-column row parses as five, `Read how` is truncated at the escape, and the real value is
discarded into a column the table does not declare.

---

### IMPL-37: Make a probe row name a test, not any backticked span

**Source:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** K — probe-row contract
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_runtime_execution_contract.py`

#### Context

`rows_recording_a_count` accepts a `Reddened (set difference)` cell that names **no** member of the
set, because `NAMED_MEMBER` matches *any* backticked span. This round's own probe row passed the
predicate on a backticked **refusal code** rather than a test name, while the measured set was two
tests and the cell named neither. The docstring says the failure mode it exists to catch is "a cell
naming none of them" — so the predicate is defeated by exactly the shape it was written for, as long
as an unrelated backtick is present anywhere in the cell.

#### Definition of done

- The member test requires a backticked token shaped like a test identifier — `test_[A-Za-z0-9_]+`,
  optionally dotted or parenthesised — rather than any backticked span. Reuse the runner's own
  `method_name` vocabulary from `tools/probe_runner.py` so the two cannot drift apart.
- The existing weaker direction is kept: one named member is still enough for a legitimately
  formatted row.
- The measured cell — "the provenance test for the `mutation-failed:` path" — is added as a fixture
  in the rejecting direction, and a correctly formatted row as a fixture in the accepting direction.
- The bare-count control (`14 reddened, 9 predicted`) still flags, so the repair cannot narrow the
  rule it is widening.
- `python3 -m unittest tests.test_runtime_execution_contract` is green, and the full documented gate
  block passes with the round's own artifacts staged.

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as T;print('a cell naming only a refusal code is accepted:', bool(T.NAMED_MEMBER.search('the provenance test for the \`mutation-failed:\` path')))"
```

Measured 2026-08-18 on `3cdd818`: `a cell naming only a refusal code is accepted: True`

---


## Execution plan

Eleven workstreams, each **one sequential agent**, all eleven dispatched in a single guide execution
wave, plus one agent that belongs to the previous cycle and is dispatched alongside them because it
writes nothing any of the eleven touch.
The partition is by file ownership, derived rather than guessed: every file any card writes was
mapped, and no two workstreams share one — with a single stated exception below. A workstream's cards
run in the order listed because they share files with each other.

### Guide execution wave 1 — eleven parallel agents, plus one carried repair

| Agent | Workstream | Cards | Reasoning tier | Why sequential inside |
|---|---|---|---|---|
| A | lifecycle guard core | IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-36 | high | all five write `references/finding_guard.py` and `tests/test_finding_guard.py` |
| B | standing-approval allowlist and output profile | IMPL-05, IMPL-06, IMPL-07 | standard | IMPL-05 and IMPL-06 both write `tests/test_lightweight_contract.py` |
| C | skill contracts and byte budgets | IMPL-08, IMPL-09, IMPL-10, IMPL-11, IMPL-12 | standard | four write `tests/test_skill_behaviour.py`; two write `review-cycle/SKILL.md` and the context-budget fixture |
| D | brain-memory setup and doctor | IMPL-13, IMPL-14, IMPL-15, IMPL-16 | standard | three write `brain-memory/setup/doctor.sh` |
| E | CI and repository documentation | IMPL-17, IMPL-18, IMPL-19 | standard | two write `.github/workflows/tests.yml` |
| F | `generate-fig` export pipeline | IMPL-20, IMPL-21, IMPL-22 | standard | all three write `design-prototype/tools/generate-fig.js` |
| G | `comments.js` dump and CLI | IMPL-23, IMPL-24 | high | both write `design-prototype/tools/comments.js` |
| H | prototype templates and lint scope | IMPL-25, IMPL-26, IMPL-27, IMPL-28 | high | three write `design-prototype/templates/proto-comments.js`; two write `lint-scope.test.js` |
| I | prototype quality gates and converters | IMPL-29, IMPL-30, IMPL-31, IMPL-32, IMPL-33 | standard | three write `executable-quality-baseline.json` |
| J | prototype build tools | IMPL-34, IMPL-35 | high | both write `design-prototype/tools/build-usecases.js` |
| K | probe-row contract | IMPL-37 | standard | single card; writes only `tests/test_runtime_execution_contract.py` |

**The carried repair.** `IMPL-01` of
`docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
came back `partial` a second time on one criterion: its `PROBE-R2a` row is not executable as written
(`payload_old` occurs twice in `tools/probe_runner.py`, so the runner refuses it `payload-ambiguous`)
and the row's `Reddened (set difference)` cell names no test. The code that card added is verified;
only the round's own probe row is defective, and that row sits in a committed, immutable
implementation report. The repair is therefore a **new** implementation report on that guide with a
re-measured, unambiguous probe row — one agent, writing one new file, colliding with nothing here.
It is a delivery round of the previous cycle, not of this one, and its fresh verification is separate.

**The one shared file.** `design-prototype/tools/quality/executable-quality-baseline.json` is written
by workstream **I** (three cards) and by **H** (IMPL-28). Both may edit it, each restricted to the
entries for files its own cards changed, and each must say in its report exactly which keys it
touched. The integrator merges the two edits — the keys are disjoint by construction — and proves the
merge by re-running the Node coverage checker, not by reading the JSON.

**Ordering inside C is load-bearing.** IMPL-08 (`v11#CR-33`) adds a citation to five skills and may
move the recorded family maxima; IMPL-09 (`v12#CR-16`) has 27 bytes of `delivery` headroom and 46
bytes of payload headroom to work with. Run IMPL-08 first, re-measure, then size IMPL-09 against what
is actually left. Trimming and re-flooring are not interchangeable — the fixture's `on_failure` ranks
"move detail off the mandatory path" ahead of "record a new ceiling", and IMPL-09's added text is a
conditional citation, which is the trimmable kind.

### Guide execution wave 2 — integration, by the orchestrator

Cherry-pick each workstream's `impl-save/{LETTER}` tag onto one head, then run **both** documented
gate blocks whole over the combined tree. This is not optional and it is not per-workstream: the two
language suites read each other's files, and a round boundary is exactly where an agent that ran only
its own language's block commits the other language's breakage. Node 22 must be first on `PATH` for
both blocks. Wrap the Node suite as `timeout 900 npm run test`.

### After the wave — the re-measurement that closes three more refs

`v11#CR-17`, `#CR-29` and `#CR-65` are held open by `IMPL-9`, `IMPL-10` and `IMPL-4` of
`docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md`, all `partial` in
`…-verify-report-20260805-1024.md`. `v11#CR-28` is held by the same `IMPL-10`.

IMPL-05 of this guide is what `IV-01` of that report asked for. Once it lands, run `/impl-verify` on
that **original** guide a second time, re-measuring those three cards' own DoD against the current
tree. It writes a new minute-stamped report — never an edit of the 1024 one, and never a decision row,
which `discharged` would not authorize for cards that can still converge. This is the documented
`partial` → `verified` path, measured on the `…-1108` guide, and it is not a delivery round of this
cycle: it is a second verification of a different guide, whose newer implementation evidence is this
round's own commit.

## Gates this guide raises

| # | Gate | Card | Question for the operator |
|---|---|---|---|
| 1 | scope | IMPL-06 | `v12#CR-39` and `v11#CR-54` each ask for an allowlist entry a committed test forbids. The card delivers the admissible half and records the other as decided against. Confirm that is the closure, or the two refs need a decision row instead. |
| 2 | scope | IMPL-05 | `v11#CR-28`'s own body is already done; the card carries only `IV-01`'s derived denylist. Its closure runs through a re-measurement of another guide, not through this one. |
| 3 | scope | IMPL-36, IMPL-37 | Two refs entering this guide are not from the v11/v12 backlog. They are the two `IV-01` findings the previous cycle's closing verifications emitted while this guide was being written, both `holistic`, both medium. Admitting them here is a scope decision, recorded as one. |
| 4 | decision | IMPL-09 | If `review-cycle`'s 27-byte `delivery` headroom cannot absorb a conditional citation after IMPL-08, the choice is a trim of `review-cycle/SKILL.md` or a re-floor of the `delivery` family. The fixture ranks trimming first; a re-floor is an operator call. |

## Handoff
- Source: `docs/audits/code-review-report-v11.md`, `docs/audits/code-review-report-v12.md`
- Scope: `docs/audits/code-review-report-v12.md#CR-08`, `docs/audits/code-review-report-v12.md#CR-07`, `docs/audits/code-review-report-v11.md#CR-55`, `docs/audits/code-review-report-v11.md#CR-39`, `docs/audits/code-review-report-v12.md#CR-26`, `docs/audits/code-review-report-v11.md#CR-28`, `docs/audits/code-review-report-v12.md#CR-39`, `docs/audits/code-review-report-v11.md#CR-54`, `docs/audits/code-review-report-v11.md#CR-61`, `docs/audits/code-review-report-v11.md#CR-33`, `docs/audits/code-review-report-v12.md#CR-16`, `docs/audits/code-review-report-v12.md#CR-19`, `docs/audits/code-review-report-v11.md#CR-32`, `docs/audits/code-review-report-v11.md#CR-57`, `docs/audits/code-review-report-v12.md#CR-25`, `docs/audits/code-review-report-v11.md#CR-45`, `docs/audits/code-review-report-v11.md#CR-46`, `docs/audits/code-review-report-v11.md#CR-47`, `docs/audits/code-review-report-v11.md#CR-23`, `docs/audits/code-review-report-v11.md#CR-49`, `docs/audits/code-review-report-v12.md#CR-37`, `docs/audits/code-review-report-v11.md#CR-11`, `docs/audits/code-review-report-v11.md#CR-43`, `docs/audits/code-review-report-v11.md#CR-44`, `docs/audits/code-review-report-v12.md#CR-12`, `docs/audits/code-review-report-v11.md#CR-71`, `docs/audits/code-review-report-v11.md#CR-14`, `docs/audits/code-review-report-v12.md#CR-11`, `docs/audits/code-review-report-v11.md#CR-75`, `docs/audits/code-review-report-v11.md#CR-78`, `docs/audits/code-review-report-v11.md#CR-66`, `docs/audits/code-review-report-v11.md#CR-74`, `docs/audits/code-review-report-v12.md#CR-33`, `docs/audits/code-review-report-v11.md#CR-67`, `docs/audits/code-review-report-v11.md#CR-52`, `docs/audits/code-review-report-v11.md#CR-70`, `docs/audits/code-review-report-v12.md#CR-13`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md#IV-01`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01`
- State: `planned`
- Evidence: `3cdd818`; all 39 readings executed as written on 2026-08-18 and reproducing their recorded values; six findings re-grounded as changed in shape
- Next: `/start-impl docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
