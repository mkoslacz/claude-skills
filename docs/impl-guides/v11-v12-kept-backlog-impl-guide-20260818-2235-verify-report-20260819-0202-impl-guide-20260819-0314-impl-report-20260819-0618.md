# Implementation Report — repair of IMPL-01 and IMPL-04

## Summary
- **Source guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
- **Source report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`, `docs/audits/code-review-report-v11.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- **Previous verification-chain head:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- **Newest prior implementation evidence:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md`
- **Attempted card subset:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-04}`
- **Result commit:** `952bd61`
- **Base:** `71898ab`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code; `Workflow` chosen over `Agent` because only it carries a per-agent `effort`; one isolated worktree for workstream A, orchestrator integration in the primary tree. IMPL-04's repair needed no agent and was performed by the orchestrator.
- **Reasoning tier applied:** A `high` → Opus 5 at `xhigh`, effort carried per-agent on the launch call rather than inherited from the orchestrating session. No degradations, no off-table cards.
- **Agent bases:** workstream A reported `71898ab6ef6a4275305c12ebd8be0c92abb1d268` as its first HEAD — the expected base exactly. No fast-forward.
- **Baseline tests:** Python 1122, Node 357.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-01` | implemented | `ea80f0d`; the corpus derivation is replaced and cross-validated against the runner's own figure: 39 files, 353 sites, 352 literal titles, 1 dynamic subtest site, **0 dynamic root sites** — 352 + 1 further template instance + 4 from the dynamic site = **357**, byte-for-byte the count the 0450 verification measured from `npm run test`. The rule itself is unchanged: `NAMED_MEMBER`'s Python block measured **360 vs 360 bytes, identical** against `HEAD~2`. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-04` | implemented | `fff8422` (the docstring, unchanged and independently confirmed by a fifth party) plus this report, which supplies the DoD's missing half: the derivation command, below. |

## What the repair concluded, and why that is the result

`IMPL-01`'s repair was asked to make the Node vocabulary admit every title the runner prints,
including the four one-word subtest titles the 0450 verification found. **It concluded that no sound
cell-level rule exists for a one-word title, and said so rather than shipping something shaped like
one.** Inside a single quoted span nothing separates `asset` from a count word (`two`) or a bare
refusal token, so any rule admitting the first admits the other two and hands back the exact defect
the vocabulary exists to catch. Length is the only axis a cell offers, and it is the axis that fails.

The narrowest honest alternative was then found by measurement rather than argument: **`node --test`
never prints a failing subtest alone.** Measured on Node v22.22.3 — a forced failure inside
`t.test('asset', …)` produced `not ok 2 - asset` **and** `not ok 5 - a parent test with a loop of
dynamically titled subtests` with `failureType: 'subtestsFailed'`; a failing `it` inside a suite
behaved the same way. So a probe that reddens `asset` also reddens its ten-word root, and an honest
cell always carries an admitted member.

The anchor test now asserts **that** property — every reddened set the runner can print has a legal
cell — instead of the false one it was named for, and it fails closed if a dynamic title ever appears
at root level. The test that over-claimed
(`test_node_title_members_admits_every_title_the_node_suite_declares`) was removed rather than
renamed, because a guard whose name promises more than it checks is the defect being repaired.

Two corpus errors were also fixed. Discovery now uses node's own default pathspec set — the previous
`*.test.js` glob never read three `test/comments/*.emulator.js` files that print four titles — and a
call site whose title argument is a bare identifier is recorded rather than dropped.

## IMPL-04's missing half — the derivation command

The card required the escaped-pipe figure to be re-derived and **the command recorded**. The docstring
was already correct; the command was the omission, and it is the same unfalsifiable shape `IV-02`
named one round earlier. Run from the repository root:

```bash
python3 -c "$(printf '%s\n' 'import subprocess,pathlib,sys' 'sys.path.insert(0,"references")' 'import finding_guard as G' 'files=subprocess.run(["git","ls-files","*.md"],capture_output=True,text=True).stdout.split()' 'raw_rows=raw_files=occ=0' 'for f in files:' '    t=pathlib.Path(f).read_text(encoding="utf-8",errors="replace")' '    rows=[l for l in t.splitlines() if l.strip().startswith("|") and chr(92)+"|" in l]' '    if rows: raw_rows+=len(rows); raw_files+=1; occ+=sum(l.count(chr(92)+"|") for l in rows)' 'print(f"raw: {raw_rows} rows / {raw_files} files / {occ} occurrences")')"
```

Measured on `dcc014d`: `raw: 225 rows / 71 files / 532 occurrences`. Five independent parties have
now measured this figure and four agree; the outlier is the 216/70 the original agent recorded, which
the docstring no longer carries.

## Probe results

Every `Command` cell below is the mandated `run-probes` invocation, and every `Reddened` cell is that
runner's own measured output rather than the spec's `predicted_reddened_tests` — the rule that landed
in this same wave and that this table is the first to have to obey.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A1` | `…-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the run-time-title branch of `node_title_sites` | `elif NODE_TITLE_IDENTIFIER.match(argument): sites.append(NodeTitleSite(path, line, receiver, None))` → deleted | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 22acc622dd9c36de3044da544179f02605b0077e --owner worker:workstream-a-card1-final --spec .probe-specs/wsa-card1.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell` (ran=73/73, baseline measured) |
| `PROBE-A2` | `…-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — `NODE_DISCOVERY_PATHSPECS` | the two-pathspec tuple → `("design-prototype/tools/test/*.test.js",)` | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 22acc622dd9c36de3044da544179f02605b0077e --owner worker:workstream-a-card1-final --spec .probe-specs/wsa-card1.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_one_word_title_is_refused_and_prints_under_an_admitted_root`, `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell` (ran=73/73, baseline inherited) |
| `PROBE-A3` | `…-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — `NODE_TITLE_MIN_WORDS` | `NODE_TITLE_MIN_WORDS = 5` → `NODE_TITLE_MIN_WORDS = 50` | `python3 references/scratch_workspace.py run-probes --repo <worktree> --ref 22acc622dd9c36de3044da544179f02605b0077e --owner worker:workstream-a-card1-final --spec .probe-specs/wsa-card1.json --max-live-owners 2 --max-managed-bytes 6000000000 --min-free-bytes 6000000000 --json` | match | `test_a_node_test_row_may_name_its_reddened_titles`, `test_a_one_word_title_is_refused_and_prints_under_an_admitted_root`, `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell`, `test_the_node_vocabulary_reaches_only_a_node_test_row` (ran=73/73, baseline inherited) |

**Tree state when these were measured:** the agent's isolated worktree at `22acc622dd9c36de3044da544179f02605b0077e`,
nothing staged, the probe spec written outside the tracked tree. That statement is not decoration —
`PROBE-A3` is the row the 0450 verification contradicted, and the reason three parties measured two,
three and four reddened tests for one payload is that the earlier measurements did not say what was
staged. Recorded here so a fourth party gets the same set.

Note the direct consequence: `PROBE-A3`'s reddened set is **four** tests here against the two the
superseded report recorded, which is what `IV-01` said it would be once the row was measured under the
mandated CLI.

## Quality gates — both blocks, whole, on the merged tree

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | **`Ran 1126 tests`, `OK`** (base 1122) |
| four coverage floors | rc 0 / rc 0 / rc 0 / rc 0 |
| `finding_guard.py check --root . --base HEAD` | `ok (613 findings, 397 cards, 134 open); compared 609 of 609` |
| `tools/skill_payload_budget.py` | rc 0 |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 |
| `timeout 900 npm run test` | **357 tests / 353 pass / 0 fail / 4 skipped** |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

## Deviations from plan

1. **IMPL-04 needed no agent.** Its code was already correct; what its DoD required and its previous
   report omitted was the derivation command, which is a report obligation. The orchestrator supplied
   it above and re-ran the derivation rather than copying the figure.
2. **A test was removed, not renamed.**
   `test_node_title_members_admits_every_title_the_node_suite_declares` promised more than it checked;
   the module still grew, 70 → 71 on this card.

## Failed / skipped cards

None.

## Follow-up

`impl-verify/SKILL.md`'s own probe section carries neither of the two clauses this wave added to
`start-impl/SKILL.md`, so the two skills now disagree about what a `Command` cell holds. The agent
reported it rather than editing a file outside its list, and measured the constraint: that file is
**29,985 B against a 30,000 B target — 15 B of headroom** — so carrying the same text needs a trim
first. Not carded here; it belongs to whoever plans the next round.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-04}`
- State: `implemented`
- Evidence: `952bd61`; both documented gate blocks whole on the merged tree — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1126 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (613 findings, 397 cards, 134 open); compared 609 of 609 artifacts against the base`; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`; three revert probes, all `match`, each measured under the mandated CLI with its tree state recorded
- Next: `/impl-verify docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0618.md`
