# Implementation Guide — the live delivery-chain backlog, gate economy, and the observable rules

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-decisions-20260819-0940-delivery-chain-backlog.md`
**Source:** `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md`
**Source:** `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md`
**Generated:** 2026-08-19 11:09:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope

Twenty-four cards in nine workstreams. Nineteen carry the refs the delivery-chain triage measured as
**live** at HEAD; three carry the gate-economy and Node-pin findings the operator asked for by name;
two carry the observable rules the operator asked to be moved out of dispatch prompts and into the
toolkit.

Every one of the nineteen was re-confirmed live by a second, independent pass before it was carded —
the triage verdicts were hours old, and a verdict is a measurement with a timestamp, not a fact. All
twenty-three came back `still_live: true`.

The partition is derived, not drawn by eye: connected components of the card↔file graph. **No two
workstreams share a file.**

### The twenty-fourth ref is a decision, not a card

`docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01`
was researched and came back as something no agent should implement. Its own recommendation says to
write a `discharged` row — and `_discharge_errors` **refuses** a finding no active guide plans, which
this one is; while `CR-03`, the finding whose cards the recommendation names, is already closed by
the optimistic union, so there is no discharge left to record. The correct closure is a `rejected`
row, which is an operator act. It is listed under the gates below and is not in any workstream.

### A correction this guide carries, because the report that needs it is immutable

`IMPL-23`'s source report states that `review` is the tightest family reaching
`references/review-lifecycle.md`, at 3,337 B. **That is wrong, and it was wrong because a recorded
rationale was trusted instead of re-measured** — the same failure the gotcha it was taken from exists
to warn about. Measured empirically by appending 102 B to that file and re-running
`invocation_bytes()` on every family maximum, the binding family is **`delivery`, with 34 B of
headroom**. The full table is in `IMPL-23`'s own Context and is what that card must size against.

---

### IMPL-01: Reproduces

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-07`
**Workstream:** A
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tests/test_lightweight_contract.py`

#### Context

Reproduces.
`DocumentedReportTemplateTests.test_every_findings_and_effects_table_has_a_separator_row` iterates
`self.report_skills()` = TEMPLATE_SKILLS minus DELIVERY_TEMPLATE_SKILLS, so `impl-verify` is
excluded — measured: `'impl-verify' in report_skills()` is `False`. Meanwhile the delivery chain's
`verification-report` template DOES carry both obligated tables with correct GFM separators, and
it is the template every IV-nn verification report in this repository is written from. Measured
across all four delivery-chain roles: only `verification-report` carries `## Findings` or `##
Expected effects` at all — `card`, `execution-plan` and `implementation-report` carry neither
heading and neither header row, and the two readings agree exactly, so the skip predicate can be
derived from heading presence with no ambiguity and no literal list. TWO CORRECTIONS to the
finding at HEAD: (1) its line pins are stale — the template's `## Findings (sorted by severity)`
is now impl-verify/SKILL.md:416 and `## Expected effects` :427, not :278/:286; anchor on the
headings, not the lines. (2) its recommendation says to 'lift
header_row_and_separator/is_gfm_separator_row into a helper that both classes call' — they are
ALREADY module-level functions in tests/test_lightweight_contract.py, so no lift is needed and the
whole change is one new test method plus its non-vacuity probe. This card touches NO SKILL.md, so
impl-verify's 72 B of payload headroom is not a constraint.

#### Definition of done

- A new test method on `DocumentedTemplateTests` runs `header_row_and_separator` +
  `is_gfm_separator_row` over every block `collect_templates()` returns, skipping a (block,
  heading) pair only when the heading itself is absent from the filled block — derived by scanning
  for the heading, never by naming `card`/`execution-plan`/`implementation-report` in a literal
  skip list.
- The new method carries a vacuity guard asserting that at least one delivery-chain block was
  actually swept for at least one heading, so an emptied subject set cannot pass silently — copy
  the shape of `ReviewAreaFamilyFileTests.test_a_family_is_actually_derived` /
  `test_template_skills_unions_the_emitters_with_the_delivery_chain`.
- The assertion asserts the invariant over a computed subject set; it contains no literal count of
  templates and no plural the set can outgrow (CLAUDE.md: 'A number in an assertion over computed
  subjects is a regression smell').
- Non-vacuity probe run through `python3 tools/probe_runner.py` with a Python predicted test name
  under `tests/`: delete the GFM separator row directly under the `## Findings (sorted by
  severity)` header row inside impl-verify/SKILL.md's verification-report template, confirm the
  new test reddens, restore, and `cmp` the restore. Record the reddened set difference, not a raw
  count.
- `python3 -m unittest tests.test_lightweight_contract` is green before and after, and `python3 -m
  unittest tests.test_skill_behaviour` is green too (the two suites read each other's files).
- `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the round's own
  report staged (`git add`) before commit.

#### Pattern to copy

`DocumentedReportTemplateTests.test_every_findings_and_effects_table_has_a_separator_row`
(tests/test_lightweight_contract.py:1635-1663) for the loop and assertion text, with
`DocumentedTemplateTests.collect_templates()` (:1338) as the subject source and `fill()` as the
materializer — exactly the two pieces the finding's recommendation names.
`header_row_and_separator` (:355) and `is_gfm_separator_row` (:378) are already module-level and
need no extraction.

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'.');from tests.test_lightweight_contract import DocumentedTemplateTests as D, DocumentedReportTemplateTests as R, REPORT_TABLE_HEADINGS as H, header_row_and_separator as F, fill;T=D('test_documented_templates_pass_the_lossless_check').collect_templates();print('delivery templates carrying an obligated table:',sorted(r for r,b in T.items() if any(F(fill(b),h) for h in H)),'/ of those, swept by the separator predicate:',sorted(r for r in T if r=='verification-report' and 'impl-verify' in R('test_every_findings_and_effects_table_has_a_separator_row').report_skills()))"
```

Measured 2026-08-19 on `0b746e5`: `delivery templates carrying an obligated table:
['verification-report'] / of those, swept by the separator predicate: []`

#### Risks measured during planning

- MEASURED: a naive skip written as `if header_row_and_separator(...) is None: continue` would
  silently pass a template that HAS the heading but no pipe row under it — the exact silent-skip
  shape this finding is about. Today the two readings agree for all four roles (heading present
  <=> header row present), so the bug would be latent and …
- MEASURED: the probe target is inside `impl-verify/SKILL.md`, which sits on the `delivery`
  family's mandatory path — but that family's recorded maximum is `review-cycle` (95,966 B against
  a 96,000 ceiling, 34 B of headroom), and `impl-verify` measures 95,175 B. Deleting a line from
  impl-verify therefore does NOT move the recorded maximum, …
- MEASURED: the fix is test-only. No file on any skill's mandatory invocation path changes, so no
  context-budget family moves and neither `impl-verify`'s 72 B nor `start-impl`'s 5 B of payload
  headroom is touched. Adding explanatory prose to impl-verify/SKILL.md instead of to the test
  would breach.

---

### IMPL-02: The reader still answers its own question: the longest tracked path component is 237 …

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01`
**Workstream:** A
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tests/test_lightweight_contract.py`, `tests/contract_support.py`

#### Context

The reader still answers its own question: the longest tracked path component is 237 bytes (this
report's own filename), with 235 and 209 behind it, against a 255-byte NAME_MAX and a measured
26-byte `.tmp.<pid>.<hash>` editor sibling. Half the Recommendation landed as practice —
CLAUDE.md's Gotchas carry `Long chained report names exhaust filesystem component limits; … guard
the longest component`, and current rounds use short `operator-findings-*` stems — but the half
asked for as a test did not: `NAME_MAX`, the literal `255`, `ENAMETOOLONG` and `path component`
appear nowhere in `tests/`, `tools/` or `references/`. Nothing turns the limit into a red suite;
it is still only a failed write. The card is the guard, not a rename — the offending artifacts are
immutable and 11 tracked Markdown files reference the 237-byte name.

#### Definition of done

- A guard in the Python suite fails when any tracked path component exceeds a ceiling recorded as
  a named module constant, with the constant's derivation stated in a comment (255 NAME_MAX minus
  the measured 26-byte `.tmp.<pid>.<hash>` editor sibling the write path actually creates).
- The subject is every tracked path, enumerated as `git ls-files -z` NUL records with
  `None`/`skipTest` when there is no work tree — a `*.md` narrowing of the pathspec is a defect,
  not a simplification.
- The components already over the ceiling (2 at >229 bytes: 237 and 235) are exempted by a set
  derived from Git ancestry against a recorded boundary commit, in the `paths_added_before` shape
  — never a hand-typed path list, and the exempt set is asserted as a floor with the reason
  recorded.
- A non-vacuity assertion proves the guard fires: a synthetic over-ceiling component (temp Git
  repo or an injected record through the same predicate) reddens it, so the guard is not vacuous
  on a tree that currently passes.
- No committed artifact is renamed, no `Source:` ref is rewritten, and
  `docs/impl-guides/`/`docs/audits/` are untouched.
- The failure message names the offending path, its byte length, the ceiling, and the remedy
  CLAUDE.md already records (start from a short `operator-findings` stem).
- With the change staged: `python3 -m unittest tests.test_lightweight_contract` green, `python3
  references/finding_guard.py check --root . --base HEAD` green, `python3 -m ruff check .` and
  `python3 -m mypy` green.

#### Pattern to copy

`tests/contract_support.py::tracked_markdown_records()` (NUL `-z` records, `None` on no work tree)
as the enumeration shape for a `*.md`-free sibling;
`tests/test_lightweight_contract.py::RepeatableArtifactTests` as the home (it already owns
repeatable-artifact naming, already calls `self.skipTest` when `tracked_markdown_records()`
returns `None`, and already builds a temp Git repo in `second_run_errors` for non-vacuity); …

#### Reading at guide time

```bash
python3 -c "import pathlib;t=''.join(p.read_text() for d in ('tests','tools','references') for p in pathlib.Path(d).rglob('*.py'));print([s for s in ('NAME_MAX','255','ENAMETOOLONG','path component') if s in t])"
```

Measured 2026-08-19 on `0b746e5`: `[]`

#### Risks measured during planning

- Renaming is unavailable: the offending artifacts are immutable under `finding_guard.py`, and 11
  tracked Markdown files reference the 237-byte name (measured with `grep -rl
  'verify-report-20260805-1800' --include='*.md'`). The card must be the guard only.
- Measured tension in choosing the ceiling: a ceiling that actually protects the write path (255 −
  26 = 229) is breached by 2 tracked components today, so it needs the ancestry exemption; a
  ceiling set at today's high-water mark of 237 needs no exemption but still admits a name whose
  `.tmp.<pid>.<hash>` sibling cannot be written — which is …
- The chain is still growing: the newest chained components are 182 bytes (2026-08-15) and 171
  bytes (2026-08-17), and one `-verify-report-YYYYMMDD-HHMM` hop costs 28 bytes. A ceiling near
  201 would go red on ordinary work within a round or two; 3 components already exceed 201.

---

### IMPL-03: Both halves reproduce

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-09`
**Workstream:** A
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tests/test_lightweight_contract.py`

#### Context

Both halves reproduce. (1) `test_every_materialized_report_template_is_an_active_artifact`
(tests/test_lightweight_contract.py, `DocumentedReportTemplateTests`) still iterates
`self.report_skills()` = `TEMPLATE_SKILLS` minus `DELIVERY_TEMPLATE_SKILLS`. Measured live:
`report_template_skills()` returns 11 emitters including `impl-verify`; `report_skills()` returns
the same 10 minus it. So the active-artifact property is asserted for every emitter except the one
the guide's own revert probe singled out. (2) The only assertion reaching `impl-verify` is the
text predicate `handoff_fields()`, which is still strictly weaker than the parser it stands in
for: it does `HANDOFF_ITEM.match(line.strip())` over every visible line with no `## Handoff`
heading anchor, while `_parse_handoff` (references/finding_guard.py, `def _parse_handoff`)
requires exact `line == "## Handoff"`, scans only the block after the last one, breaks at the next
`## `, and matches on the RAW line. Behavioural proof: mutating impl-verify's template heading to
`**Handoff**` in memory leaves the sweep GREEN, while the byte-identical mutation on `ux-review`
reddens it (control run: `control_ux_review_reddens_sweep= True`). Note the finding says "all ten
emitters"; it is eleven today (`review-cycle` and `outcome-review` joined), so the card must not
carry a literal count.

#### Definition of done

- `test_every_materialized_report_template_is_an_active_artifact` iterates the derived emitter set
  `report_template_skills()` (not `report_skills()`), so `impl-verify` is a subject; no new
  literal count appears — the existing `assertGreaterEqual(len(emitters), 10)` floors stay floors.
- `impl-verify`'s template materializes at `docs/impl-guides/verify-report.md` via a per-skill
  fixture-path helper; the other ten emitters keep `docs/audits/report.md`. Only the
  active-artifact assertion takes `impl-verify` — `report_skills()` itself is unchanged (see
  risks).
- `handoff_fields` derives its field set through the guard's own heading-anchored, raw-line
  `_parse_handoff` rather than a re-implemented strip-then-match, so a template carrying
  `**Handoff**` instead of `## Handoff`, or five bullets indented two columns, reports fewer than
  five fields.
- `test_the_handoff_gate_reads_what_the_graph_reads` is left with an assertion that can still
  fail: if `handoff_fields` now calls `_parse_handoff`, its `handoff_fields(doc) ==
  set(artifact.handoff)` claim becomes tautological and must be replaced (e.g. by the
  per-separator `artifact.active` verdict), and the replacement is named in the implementation
  report.
- Recorded revert probe, executed by the integrator, not the author: with the fix in place,
  replacing `## Handoff` with `**Handoff**` inside `impl-verify/SKILL.md`'s fenced template
  reddens `test_every_materialized_report_template_is_an_active_artifact`; the same mutation on
  `ux-review/SKILL.md` still reddens (control); restore verified with `cmp`. Record the reddened
  set difference, not a count.
- `python3 -m unittest tests.test_lightweight_contract` green (10 tests in the two targeted
  selections are green today), and `python3 tools/skill_payload_budget.py` output unchanged — this
  card writes no `SKILL.md`.

#### Pattern to copy

`DocumentedTemplateTests.materialize` in the same file already writes impl-verify's template to
`docs/impl-guides/verify-report.md` (the path its own `## Expected effects` rows name) — copy that
per-skill fixture path rather than inventing a second one;
`FIXTURE_REPORT_PATH`/`FIXTURE_GUIDE_PATH` are the existing constant shape. For the
parser-agreement half, `handoff_fields`' own docstring already records that the parser must own
the split — extend it to let the parser own …

#### Reading at guide time

```bash
python3 -c 'import sys,unittest;sys.path.insert(0,".");import tests.test_lightweight_contract as T;C=T.DocumentedReportTemplateTests;o=C.report_template;C.report_template=lambda s,k:(o(s,k).replace("## Handoff","**Handoff**",1) if k=="impl-verify" else o(s,k));r=unittest.TextTestRunner(stream=open("/dev/null","w")).run(unittest.TestLoader().loadTestsFromName("test_every_materialized_report_template_is_an_active_artifact",C));print("broken_impl_verify_handoff_reddens_sweep=",not r.wasSuccessful(),"gate_accepts_headingless_handoff=",T.handoff_fields("x"+chr(10)+"**Handoff**"+chr(10)+chr(10).join("- "+f+": v" for f in sorted(T.GUARD.HANDOFF_FIELDS)))==T.GUARD.HANDOFF_FIELDS)'
```

Measured 2026-08-19 on `0b746e5`: `broken_impl_verify_handoff_reddens_sweep= False
gate_accepts_headingless_handoff= True`

#### Risks measured during planning

- Adding `impl-verify` to `report_skills()` wholesale reddens three sibling tests. Measured by
  materializing its template alone: at `docs/audits/report.md` `analyze` returns 5 errors (two are
  `## Expected effects: an expected effect belongs to the report that emits the finding` / `every
  emitted finding needs one row`, because its rows name …
- Delegating `handoff_fields` to `_parse_handoff` makes
  `test_the_handoff_gate_reads_what_the_graph_reads`'s central assertion tautologically true,
  retiring the independent second reader that caught v12 `IV-01` (the U+2028 case). Replacing that
  assertion is part of the card, not collateral.
- `impl-verify`'s template is an ACTIVE artifact today — measured `active=True
  handoff=['Evidence','Next','Scope','Source','State']` at both candidate paths — so the widened
  sweep passes the moment it lands and proves nothing on its own. Without the recorded revert
  probe this card is inert.

---

### IMPL-04: The fence-stripped, template-scoped Handoff assertion in `DocumentedReportTemplateTests` …

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-17`
**Workstream:** A
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_lightweight_contract.py`

#### Context

The fence-stripped, template-scoped Handoff assertion in `DocumentedReportTemplateTests` sweeps
`report_template_skills()`, which keys on the `## Findings` heading a skill's template documents.
Measured at HEAD: 15 skills carry exactly one fenced block containing a `## Handoff` line, but
`TEMPLATE_SKILLS` covers only 13 — `merge-reviews` and `open-threads` document `## Finding
projection` instead of `## Findings`, emit a real active report template with the complete
five-field Handoff, and fall through every template-scoped assertion. Their only cover is
`tests/test_skill_behaviour.py::…test_each_family_carries_the_five_field_handoff_in_its_own_file`,
which deliberately does not strip fences and does not check where in the file the block sits — the
precise weakness v12 CR-15 was written against. The fix is a second derived subject set (route B
of the Recommendation), not a widening of `report_template_skills()`: I measured that widening in
place breaks three existing green assertions.

#### Definition of done

- `tests/test_lightweight_contract.py` exposes one derived subject set whose members are exactly
  the skills whose `SKILL.md` carries a fenced block containing a `## Handoff` line (15 today,
  `merge-reviews` and `open-threads` among them), derived from the artifact via `ANY_FENCED_BLOCK`
  — never a literal tuple and never a hand-added pair.
- That set is swept by an assertion that extracts the one Handoff-bearing fenced block per skill
  and asserts `handoff_fields(template) == GUARD.HANDOFF_FIELDS`, i.e. the same
  `_visible_lines`-stripped reader the existing gate uses, so a Handoff that only appears in a
  nested example still fails.
- The extractor keys the block on the `## Handoff` line (not on `findings_emitters()[skill]`,
  which raises KeyError for the two skills) and keeps an `assertEqual(len(blocks), 1, …)` so a
  skill growing a second Handoff-bearing fence fails loudly rather than silently picking one.
- The new set carries a floor (`assertGreaterEqual(len(...), 15, …)`) with the same recorded
  rationale as the two existing `assertGreaterEqual(..., 10)` floors — a shrinking derived set is
  a parser that stopped matching, not a corpus that got smaller.
- `report_template_skills()`, `TEMPLATE_SKILLS`, `DELIVERY_TEMPLATE_SKILLS` and
  `DocumentedReportTemplateTests.report_skills()` are byte-unchanged, so the lossless-check,
  active-artifact and findings/expected-effects sweeps keep their current subject set.
- Non-vacuity probe, executed by the integrator (not the author) in a scratch copy of the tree:
  delete one Handoff field line (e.g. `- Source:`) from `open-threads/SKILL.md`'s fenced template,
  run `python3 -m unittest tests.test_lightweight_contract tests.test_skill_behaviour`, record the
  reddened set (it must include the new assertion by name), restore, and `cmp` the restore. The
  report states the reddened set …
- With the change staged: `python3 -m unittest tests.test_lightweight_contract
  tests.test_skill_behaviour` green and `python3 tools/skill_payload_budget.py` green.

#### Pattern to copy

`report_template_skills()` (tests/test_lightweight_contract.py:303) as the derived-predicate
shape, and `DocumentedReportTemplateTests.report_template()` +
`test_every_documented_report_template_carries_its_own_handoff` (same file, ~1443 and ~1493) as
the extractor + `handoff_fields`/`GUARD.HANDOFF_FIELDS` assertion shape. `handoff_fields()` (same
file, ~582) is the `_visible_lines` reader that must stay the input path — it takes the document,
not a line list.

#### Reading at guide time

```bash
python3 -c "import sys,inspect;sys.path.insert(0,'.');import tests.test_lightweight_contract as m;from tests.contract_support import ANY_FENCED_BLOCK;from tests.test_skill_behaviour import skill_texts;h={s for s,t in skill_texts().items() if any(any(l.strip()=='## Handoff' for l in b.splitlines()) for b in ANY_FENCED_BLOCK.findall(t))};g=lambda v:(v if isinstance(v,(tuple,list,set,frozenset)) else (v() if callable(v) and not isinstance(v,type) and getattr(v,'__module__','')==m.__name__ and not inspect.signature(v).parameters else None));print(len(h),sum(1 for v in list(vars(m).values()) if isinstance(g(v),(tuple,list,set,frozenset,dict)) and set(g(v))==h))"
```

Measured 2026-08-19 on `0b746e5`: `15 0`

#### Risks measured during planning

- Measured: widening `report_template_skills()` in place reddens
  `test_template_skills_unions_the_emitters_with_the_delivery_chain`, which asserts
  `assertNotIn('impl-guide', emitters)` — `impl-guide/SKILL.md` is one of the 15 skills carrying a
  fenced `## Handoff` block.
- Measured: adding the two skills to `TEMPLATE_SKILLS` (hence to `report_skills()`) reddens
  `test_every_documented_report_template_passes_the_lossless_check` — materializing
  `merge-reviews`' template alone yields 4 guard errors and `open-threads`' yields 2 ('missing
  projected finding …', 'Handoff Scope exact refs differ'), because their …
- `DocumentedReportTemplateTests.report_template()` selects the block via
  `findings_emitters(skill_texts())[skill]`; both skills are absent from that dict, so reusing it
  unchanged raises KeyError rather than failing with a message.

---

### IMPL-05: Reproduces, and is still latent rather than live

**Source:** `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-02`
**Workstream:** A
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_lightweight_contract.py`

#### Context

Reproduces, and is still latent rather than live. `cited_reference_names`
(tests/test_lightweight_contract.py) unions `REFERENCE_PATTERN.findall()` over every path
`active_instruction_markdown` returns, and that list still includes `references/*.md` themselves —
measured `sweep_reads_reference_files= True` — so a reference naming its own path satisfies
`test_every_reference_is_cited_by_an_active_instruction`, as does a mutually-citing pair. Measured
on synthetic fixtures: `self_cited_counts= True`, `mutual_pair_counts= True`. The corpus is bigger
than when the finding was written — 39 references on disk, 65 active instruction files — and
nothing exploits the hole today: the uncited set is empty both with and without the proposed
self-exclusion, and all 39 are transitively reachable from the 26 non-reference roots. So the card
is a guard plus its own fixture evidence, not a repair.

#### Definition of done

- `cited_reference_names` drops a reference's own filename from its own citation set when the
  citing path is under `references/` — the one-line exclusion the recommendation gives.
- Reachability is computed transitively: the seed set is the citations made by the
  non-`references/` files `active_instruction_markdown` returns (`*/SKILL.md`, `CLAUDE.md`,
  `README.md`, `AGENTS.md`, and the rest), then followed through references until closure, so a
  cluster of dead references citing each other cannot keep itself alive.
- Two fixture assertions the present test cannot fail on: a single self-citing reference, and a
  mutually-citing pair with no root entry point, are both reported uncited. These are the cases
  the finding measured green.
- `REFERENCE_CITATION_EXEMPTIONS` stays `{}` — no reference gains an entry to make the new sweep
  pass, and the existing per-entry `assertIn(name, all_references)` / non-blank-reason checks are
  preserved.
- The sweep is still derived, never listed: no literal count of references or of active
  instruction files enters an assertion (the existing `assertGreater(len(active_paths), 20)` floor
  is the correct shape and stays a floor).
- `python3 -m unittest tests.test_lightweight_contract` green; all 39 references on disk remain
  reported as cited.

#### Pattern to copy

`REFERENCE_CITATION_EXEMPTIONS` in the same file (the named-entry-with-stated-reason escape hatch,
borrowed from `tools/skill_payload_budget.py`'s `TARGET_EXEMPTIONS`) is the shape any deliberate
exception must keep. `test_every_reference_citation_inside_a_reference_resolves`, immediately
below the sweep, is the sibling that already walks each reference's own citations one hop — the
transitive worklist belongs beside it, reading the same `REFERENCE_PATTERN` and the same …

#### Reading at guide time

```bash
python3 -c 'import sys,tempfile,pathlib;sys.path.insert(0,".");import tests.test_lightweight_contract as T;d=pathlib.Path(tempfile.mkdtemp())/"references";d.mkdir();a=d/"zz-a.md";b=d/"zz-b.md";a.write_text("cites references/zz-b.md"+chr(10),encoding="utf-8");b.write_text("cites references/zz-a.md and references/zz-b.md"+chr(10),encoding="utf-8");print("self_cited_counts=","zz-b.md" in T.cited_reference_names([b]),"mutual_pair_counts=",{"zz-a.md","zz-b.md"}<=T.cited_reference_names([a,b]),"sweep_reads_reference_files=",any(p.parent.name=="references" for p in T.active_instruction_markdown(T.tracked_markdown_records())))'
```

Measured 2026-08-19 on `0b746e5`: `self_cited_counts= True mutual_pair_counts= True
sweep_reads_reference_files= True`

#### Risks measured during planning

- A roots-only (one-hop) reachability implementation reddens the suite on a file that is correct
  today. Measured: of the 39 references, 38 are cited directly by a non-`references/` root, and
  `references/committed-artifact-repair.md` is cited by none of them — it is reachable only
  through `references/review-lifecycle.md`. Transitive closure …
- The self-exclusion alone reddens nothing: the uncited set is `[]` both before and after. Without
  the two synthetic fixture assertions there is no evidence the change did anything, which is
  precisely the shape the finding says the current test has.
- Making the new sweep pass by adding a `REFERENCE_CITATION_EXEMPTIONS` entry (for
  `committed-artifact-repair.md`, say) would defeat the finding rather than close it — the dict's
  emptiness is the stated reason the escape hatch is honest.

---

### IMPL-06: Reproduces end to end

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-03`
**Workstream:** B
**Reasoning tier:** high
**Complexity:** L
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Context

Reproduces end to end. `_swallowed_lifecycle` (references/finding_guard.py, `def
_swallowed_lifecycle`) still returns "" the moment ONE live lifecycle heading is found (`if index
not in quoted: return ""`). Measured against a control: a report with a live `## Findings` row +
live `## Handoff`, and only `## Expected effects` inside an unclosed ```text fence, gives
`analyze` errors `[]` — byte-identical to the healthy control — while `artifact.effects` goes from
one row to `[]`. The entire falsifiable half of the report is deleted with a green run and no
message, because `_parse_effects` returns early on a missing heading and `effects` is deliberately
outside `_validate_scope`'s role precedence. The documentation half also survives verbatim: the
docstring still says "A code block that swallows *some* headings and leaves others live is out of
scope on purpose… Such a document stays active, so its Scope validation and its Handoff guard both
still run" — a claim that is false for the Handoff-swallowed shape and reads to the next operator
as a safe case. `IV-04` of the same report is the same code site, still open and critical.

#### Definition of done

- `_swallowed_lifecycle` refuses the partial swallow: when the set of lifecycle headings in the
  raw text is a strict superset of the set surviving the fence, it returns a message naming the
  missing headings, the surviving one(s), and the opener's line number, in the same shape the
  whole-swallow case already uses.
- The refusal travels on the same unconditional channel as the whole-swallow case and reaches the
  exit code — asserted through the CLI, not only through `analyze`, because `analyze` suppresses
  `artifact.errors` for an artifact that is neither active nor carrying a Handoff.
- Three fixtures added beside `test_a_report_a_fence_swallowed_is_refused_by_name`: (a) only `##
  Expected effects` swallowed with live `## Findings`/`## Handoff` — refused (today `errors=[]`,
  effects go from one row to zero); (b) `## Handoff` swallowed with a live `## Findings` — refused
  and named; (c) negative control — a fence-quoted template whose quoted heading set is a subset
  of the live set stays silent.
- `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` stays green: over the 713
  tracked `*.md` the refused set is still exactly the `SKILL.md` set (15 files today, all
  `SKILL.md`). `references/review-lifecycle.md` must NOT enter it — see risks.
- `references/review-lifecycle.md` is not edited by this card. The `review` family has 3,337 B of
  live headroom (`invocation_bytes('extended-code-review')` against the recorded ceiling) and this
  card spends none of it; the correction belongs in the Python docstring.
- Every sentence of the `_swallowed_lifecycle` docstring that claims a mitigation the code does
  not provide is deleted or rewritten: the "out of scope on purpose" paragraph and "Such a
  document stays active, so its Scope validation and its Handoff guard both still run". No
  surviving sentence states a deferral with a false reason.
- The card cites `…-verify-report-20260805-1301.md#IV-04` as an additional `**Source:**` (same
  code site, still open, critical) and implements its content-keyed variant, so the two close
  together rather than leaving the code half open.
- Gates: `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91`
  still passes with the new branches covered, and `python3 references/finding_guard.py check
  --root . --base HEAD` is clean.

#### Pattern to copy

`test_a_report_a_fence_swallowed_is_refused_by_name` and
`test_the_swallowed_report_refusal_fails_the_run` in
`tests/test_finding_guard.py::FindingGuardTests` — the subTest-over-fixtures shape that asserts
the file, the swallowed heading, and `opened on line N`, plus the CLI assertion that proves the
refusal reached the exit code rather than the suppressed `artifact.errors` channel.
`test_a_deliberately_quoted_example_beside_live_content_is_not_refused` is the paired …

#### Reading at guide time

```bash
python3 -c 'import sys;sys.path.insert(0,".");from tests.support import load_guard;G=load_guard("p");nl=chr(10);f=chr(96)*3;doc="## Findings"+nl+nl+"prose"+nl+nl+"## Handoff"+nl+nl+f+"text"+nl+"## Expected effects"+nl;raw,vis,q=G._reader_visible(doc);print("quoted_lifecycle=",[l for i,l in enumerate(raw) if G._is_lifecycle_heading(l) and i in q],"refusal=",repr(G._swallowed_lifecycle(raw,q)),"docstring_defers_as_safe=","Such a document stays active" in (G._swallowed_lifecycle.__doc__ or ""))'
```

Measured 2026-08-19 on `0b746e5`: `quoted_lifecycle= ['## Expected effects'] refusal= ''
docstring_defers_as_safe= True`

#### Risks measured during planning

- The strict-superset widening the recommendation names newly refuses exactly one tracked file,
  and it is not a report: `references/review-lifecycle.md`, whose quoted `## Card results` and `##
  Card verification` sit beside live lifecycle headings. Measured over all 713 tracked `*.md`: 0
  of the 618 discoverable artifacts under …
- `IV-04` (same report, open, critical) is the same function with the stronger recommendation.
  Shipping only IV-03's docstring half leaves the code defect live and forces a second card later;
  shipping the code half without the docstring rewrite leaves the false mitigation in place, which
  is IV-03's own delta.
- Both the `_swallowed_lifecycle` docstring and
  `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`'s docstring say "14
  `SKILL.md` files would be [refused]"; the measured number is 15 today. Correcting the code while
  leaving that prose stale re-creates the exact defect class this finding is about, one paragraph
  down.

---

### IMPL-07: Reproduces and has grown

**Source:** `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-02`
**Workstream:** B
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tests/test_finding_guard.py`

#### Context

Reproduces and has grown. `python3 -m unittest --durations 30 tests.test_finding_guard` ran 225
tests in 198.326 s at HEAD (158.810 s at emission two days ago). The profile the finding says does
not exist now does, and it answers the open question decisively: the cost is neither fixture
construction nor subprocess launches but **five whole-corpus sweeps** totalling 114.98 s — 58% of
the module — `test_no_quoted_range_overlaps_or_runs_past_the_document` 30.16 s,
`test_no_line_a_reader_is_shown_is_quoted` 28.17 s,
`test_every_tracked_artifact_agrees_with_the_rendered_document` 23.68 s,
`test_both_parsers_read_every_tracked_document_identically` 20.86 s,
`test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` 12.11 s. Each independently
runs `git ls-files -z -- '*.md'`, re-reads all 714 tracked files, and re-parses them.
Micro-benchmarked on this tree: one `MarkdownIt(GUARD.PRESET).parse` pass over the corpus is 10.66
s and one `GUARD._read_markdown` pass is 7.79 s, while reading all 714 files is 0.13 s — so the
redundancy is parsing, and deriving the corpus once per process rather than once per sweep is
where the ~85 s is.

#### Definition of done

- The implementation report records a profile produced by `python3 -m unittest --durations 30
  tests.test_finding_guard`, before and after, naming per-test costs rather than an impression —
  this is the finding's stated gap and closing it is part of the card, not preamble.
- The tracked-corpus listing, file reads and per-file parse results are derived once per process
  behind a cached module-level helper and reused by every sweep; no test method lists and
  re-parses the corpus on its own (the card's observable count goes to 0).
- `test_both_parsers_read_every_tracked_document_identically` still compares two different
  parsers: its `patch.object(GUARD, "_BLOCK_ONLY", GUARD._COMMONMARK)` half is computed fresh and
  never served from the shared cache, and its `_BLOCK_ONLY`-swap self-check still raises
  `AttributeError` when the constant stops being read.
- Every existing floor and pin in the five sweeps is unchanged: >400 paths, >50_000 shown lines,
  >1_000 quoted lines, the >400-path corpus anchor, and the pinned count of refused `SKILL.md`
  files.
- `python3 -m unittest tests.test_finding_guard` is green with a test count no lower than 225, and
  the module's wall time is recorded before and after in the report.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` still
  passes — the sweeps are a real source of coverage of `_read_markdown` and `_reader_visible`.
- A revert probe on the shared helper (or on one sweep's use of it) is specified through
  `tools/probe_runner.py` and its reddened set recorded.

#### Pattern to copy

The `@functools.cache` module-level derivation helpers in tests/test_report_content_contract.py
(`probe_results_template_section`, `mandated_probe_columns`, `probe_identifier_pattern`,
`revert_probe_terms`) — derived once, docstring saying what is derived, raising rather than
returning a default when the derivation stops resolving. `tracked_markdown_records()` in
tests/contract_support.py is the shape for the `-z` corpus listing itself, including the reason it
is NUL-record …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import ast,pathlib' 'src=pathlib.Path("tests/test_finding_guard.py").read_text(encoding="utf-8")' 'tree=ast.parse(src)' 'names=[]' 'for node in ast.walk(tree):' '    if isinstance(node,ast.FunctionDef) and node.name.startswith("test_"):' '        body=ast.get_source_segment(src,node) or ""' '        if "ls-files" in body and "*.md" in body:' '            names.append(node.name)' 'print("test methods listing the whole tracked corpus themselves:",len(names))' 'print(sorted(names))')"
```

Measured 2026-08-19 on `0b746e5`: `test methods listing the whole tracked corpus themselves: 5
['test_both_parsers_read_every_tracked_document_identically',
'test_every_tracked_artifact_agrees_with_the_rendered_document',
'test_no_line_a_reader_is_shown_is_quoted', …`

#### Risks measured during planning

- Measured, and the one that would ship a silent defect:
  `test_both_parsers_read_every_tracked_document_identically` calls `GUARD._read_markdown(text)`
  twice per file, the second inside `patch.object(GUARD, "_BLOCK_ONLY", GUARD._COMMONMARK)`. Any
  text-keyed cache serving both halves returns the unpatched result for the patched call, …
- Measured: the module took 158.810 s at emission and 198.326 s here, on 714 tracked `.md` files.
  A DoD or observable stated as an absolute second count will already be wrong at verification
  time; the structural count is what is stable.
- Measured: `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` and
  `test_both_parsers_read_every_tracked_document_identically` do different work per file (full
  guard discovery/parse; a double read under a patched constant) than the three `_read_markdown` +
  renderer sweeps. Only the listing, the file reads and the unpatched …

---

### IMPL-08: Reproduced at HEAD, in-process

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-04`
**Workstream:** B
**Reasoning tier:** high
**Complexity:** M
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Context

Reproduced at HEAD, in-process. A report under `docs/audits/` whose `## Findings` heading is live
but whose very next non-blank line is a bare ``` fence produces: `analysis.errors == []`,
`analysis.findings == set()`, `artifact.active is False`. The identical document without the fence
line emits ``CR-10` of `docs/audits/r.md`` and is active. So a report emitting critical findings
contributes zero of them to the graph and nothing says so. `_swallowed_lifecycle` returns "" at
its first live lifecycle heading regardless of whether any section CONTENT survived, and its
docstring's justification for that ("Such a document stays active, so its Scope validation and its
Handoff guard both still run") is false here — the artifact is INACTIVE, so `analyze` suppresses
`artifact.errors`, `_validate_scope` never runs, and `guard_changes`'s Handoff guard needs a
surviving row that the fence removed. I measured a candidate widening (refuse when a LIVE
lifecycle heading's entire section body is quoted): it fires on the fixture, stays silent on the
legitimate-quotation control, and refuses 0 of the 714 tracked `*.md` — so the corpus-sweep guard
stays green.

#### Definition of done

- `_swallowed_lifecycle` refuses the measured shape: a document whose raw text carries `##
  Findings` live, whose next non-blank lines are all inside a fence opened immediately below it,
  and whose parsed form carries no Handoff and no rows. The error travels on the same
  unconditional channel the existing refusal uses (the `errors.append(f"{relative}: {swallowed}")`
  site), not on `artifact.errors`.
- The refusal message names the file, the swallowed heading, and the 1-based line number of the
  fence opener, exactly as the existing message does.
- The paired negative stays silent: a report quoting a lifecycle template inside a fence beside
  live content still produces `errors == []` and `active is True`.
- `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` is still green — 0
  discoverable artifacts refused, and the refused set is still exactly the `SKILL.md` files (15 at
  HEAD; the test asserts a floor of >10).
- The docstring paragraph beginning "A code block that swallows *some* headings and leaves others
  live is out of scope on purpose" is corrected — its sentence "Such a document stays active, so
  its Scope validation and its Handoff guard both still run" is false for this shape and must not
  survive as a recorded mitigation.
- `python3 -m unittest tests.test_finding_guard` is green, and `python3
  references/finding_guard.py check --root . --base HEAD` still passes over this repository's own
  714 tracked markdown files.

#### Pattern to copy

`test_a_report_a_fence_swallowed_is_refused_by_name` in `tests/test_finding_guard.py` — a
module-level fixture constant beside `WRAPPED_PROSE_BACKTICK` / `CONTAINER_BOUND_FENCE`,
`self.write(root, 'docs/audits/prose.md', fixture)`, then `GUARD.analyze(root)` asserting
`findings == set()`, `not active`, `len(errors) == 1`, and the message naming the file, the
heading and the opener line number. Its paired negative is …

#### Reading at guide time

```bash
python3 -c 'import sys,tempfile,pathlib;sys.path.insert(0,".");from tests.support import load_guard;G=load_guard("probe");P=chr(124);B=chr(96)*3;T=P+" ID "+P+" Area "+P+" Severity "+P+" Location "+P+" Problem "+P+" Recommendation "+P+"\n"+(P+"---")*6+P+"\n"+P+" CR-10 "+P+" S "+P+" crit. "+P+" a.py "+P+" boom "+P+" fix "+P;H="\n## Handoff\n- Source: op\n- Scope: CR-10\n- State: reviewed\n- Evidence: deadbee\n- Next: none\n";f=lambda t:(lambda d:[d.joinpath("docs/audits").mkdir(parents=True),d.joinpath("docs/audits/r.md").write_text(t),G.analyze(d)][2])(pathlib.Path(tempfile.mkdtemp()));print([(n,a.errors,sorted(a.findings),a.artifacts[0].active) for n,a in (("fenced",f("# R\n\n## Findings\n\n"+B+"\n"+T+H)),("control",f("# R\n\n## Findings\n\n"+T+H)))])'
```

Measured 2026-08-19 on `0b746e5`: `[('fenced', [], [], False), ('control', [],
['docs/audits/r.md#CR-10'], True)]`

#### Risks measured during planning

- The dominant risk is a false positive stopping the toolkit on its own corpus. I measured it: the
  candidate widening (a live lifecycle heading whose entire section body is quoted) refuses 0 of
  714 tracked `*.md`, and 0 under `docs/audits/`+`docs/impl-guides/`. A DIFFERENT widening — e.g.
  keying on "raw text has more lifecycle headings …
- Measured: `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` asserts three
  things at once — no discoverable artifact refused, >10 SKILL.md refused, and `sorted(all
  refused) == skills`. The shipped predicate refuses 15 SKILL.md today. A widening that adds even
  one non-SKILL.md file reddens the third assertion, which is the …
- The refusal must NOT move to `artifact.errors`: `analyze` reports that list only for an artifact
  that is active or carries a Handoff, and this artifact is provably neither — the call-site
  comment at the `_swallowed_lifecycle` invocation records exactly this and is the trap to avoid.

---

### IMPL-09: Both halves reproduce at HEAD

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-12`
**Workstream:** B
**Reasoning tier:** standard
**Complexity:** M
**Files:** `references/finding_guard.py`, `tests/test_finding_guard.py`, `tests/test_foreign_repo_gate.py`

#### Context

Both halves reproduce at HEAD. `references/finding_guard.py`'s `guard_changes` still computes one
number — `reachable = set(current) & (changed | tracked)` — and both the non-vacuity rule
(`_reach_error`) and the success line read it. Because `tracked` is full on any healthy tree, the
number measures Git visibility, not what the base comparison visited. Half two, measured live:
`python3 references/finding_guard.py check --root . --base HEAD` prints `compared 618 of 618
artifacts against the base` while `git diff HEAD --stat -- docs/` is empty — the comparison loop
visited zero paths. Half one, measured in-process with `_under_root` neutralised to the identity
(the v12 CR-03 namespace mismatch reintroduced) and a **tracked, modified** artifact carrying a
downgrade of a verified card: `guard_changes` returns `[]` and `analysis.compared` is `(3, 3)` — a
full-looking count, exit 0, with both the silent-downgrade and immutability guards comparing
nothing. Note the partial mitigation since emission: with a *new* (untracked) downgrading file the
partial-reach refusal now fires (`compared 3 of 4`, refusal names the file), so a card reproducing
this with a fresh report will wrongly conclude the finding is dead. The finding's location cells
(`:1345`, `:1385-1386`, `:1569`) are stale; the live sites are `_reach_error`, the
`reachable`/`analysis.compared` assignment in `guard_changes`, and the reach clause in `main()`.

#### Definition of done

- `guard_changes` records two distinct quantities — what the comparison visited (`changed &
  current`) and what was in scope and Git-visible (`tracked & current`) — instead of one
  `reachable` set feeding both the rule and the line.
- On a clean tree the success line cannot claim a comparison it did not perform: running `check
  --base HEAD` on this repository prints a visited count of 0 alongside the in-scope count, and
  the words `compared N of N artifacts against the base` no longer appear for a run that visited
  zero paths.
- The card's observable moves: with `_under_root` neutralised and a tracked artifact modified to
  downgrade a verified card, `guard_changes` no longer returns `[]` with a full count — it reports
  the downgrade or refuses, and the visited number is 0.
- The ignored-artifacts refusal is kept, not traded away: `_reach_error`'s reached-none and
  partial-reach messages and the `PARTIAL_REACH_CAUSES` cross-check are unchanged, and
  `test_a_base_comparison_that_reached_no_artifact_is_refused`,
  `test_a_partially_reached_corpus_is_refused_and_names_the_gap`, the precompose pair and
  `test_a_repository_with_no_artifacts_compares_zero_and_stays_ok` all stay green.
- All five committed assertions on the old wording are updated in the same commit — four in
  tests/test_finding_guard.py, one in tests/test_foreign_repo_gate.py — and `grep -rn "artifacts
  against the base" tests/ references/` names no site the round did not touch.
- `Analysis.compared`'s annotation and its `main()` consumer change together, and `python3 -m
  mypy` is clean.
- The subdirectory-root and work-tree-root runs still produce byte-identical stdout (the existing
  equality assertion is re-derived, not deleted).
- A new test asserts the namespace-mismatch state is not reportable as success, and a revert probe
  on it records the reddened set through `tools/probe_runner.py`.
- `python3 -m unittest tests.test_finding_guard tests.test_foreign_repo_gate` green, and `python3
  -m coverage report --include='references/finding_guard.py' --fail-under=91` still passes.

#### Pattern to copy

`FindingGuardTests.test_a_clean_subdirectory_root_passes_and_reaches_every_artifact` in
tests/test_finding_guard.py — it asserts the mechanism (prefix, tracked set, `_under_root` result)
rather than only the printed count, and uses the work-tree-root run as a byte-identical control
against the subdirectory run. Its `verified_round` / `nested_verified_round` / `run_guard` helpers
are the fixture shape. `test_check_names_what_the_base_comparison_reached` is the shape for the …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys,tempfile,pathlib' 'sys.path.insert(0,".")' 'import tests.test_finding_guard as T' 'class R(T.FindingGuardTests):' '    def runTest(self): pass' 'r=R()' 'root=r.nested_verified_round(pathlib.Path(tempfile.mkdtemp()),T.VERIFIED)' 'r.write(root,"docs/impl-guides/verify.md",T.REVERIFIED)' 'a=T.GUARD.analyze(root)' 'T.GUARD._under_root=lambda p,x: set(p)' 'print("errors:",T.GUARD.guard_changes(root,"HEAD",a),"compared:",a.compared)')"
```

Measured 2026-08-19 on `0b746e5`: `errors: [] compared: (3, 3)`

#### Risks measured during planning

- Measured: five committed assertions pin the exact clause. tests/test_finding_guard.py asserts
  `compared 3 of 3 artifacts against the base`, `compared 3 of 3 artifacts`, `compared 0 of 0
  artifacts`, and the whole line `finding guard: ok (2 findings, 2 cards, 0 open); compared 3 of 3
  artifacts against the base`; …
- Measured: `test_a_clean_subdirectory_root_passes_and_reaches_every_artifact` asserts
  `from_below.stdout == from_the_top.stdout` byte-for-byte. Any per-namespace number added to the
  line must be identical from a work-tree root and a subdirectory root, or that control fails for
  a reason unrelated to the fix.
- Measured: the obvious fix — reporting `changed & current` as the headline number — would make
  the empty-repository case and the ordinary clean-tree case print 0, which four existing tests
  read as legitimate. The visited number must be reported *beside* the in-scope number, never as a
  replacement, or …

---

### IMPL-10: vault-review/SKILL

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-15`
**Workstream:** C
**Reasoning tier:** high
**Complexity:** L
**Files:** `vault-review/SKILL.md`, `references/vault-review-areas-01-06.md`, `references/vault-review-areas-07-10.md`, `references/vault-review-areas-11-13.md`, `references/vault-review-areas-14-16.md`, `references/vault-review-areas-17-20.md`, `tools/skill_payload_budget.py`, `tests/test_skill_payload_budget.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `AGENTS.md`

#### Context

vault-review/SKILL.md is 30,264 B and 12,023 B of that (39.7%) is the inline 20-area checklist
`### A. Structure` … `## EXECUTION STRATEGY`, sitting on every invocation; `references/` holds 15
area files for conversion/legal/ux and none for vault-review. The TARGET_EXEMPTIONS reason still
literally claims 'no equivalent restatement left to cut'. All three halves reproduce. TWO
CORRECTIONS the finding's own text gets wrong at HEAD, both measured: (1) the finding says 'NO
test pins vault-review's area block to SKILL.md' — FALSE. `tests/test_skill_behaviour.py`
`ReviewAreaInlineFamilyExclusionTests` (green today) asserts BOTH that
`REFERENCES.glob('vault-review-areas-*.md')` is empty AND that area 1's numbered heading appears
at >=2 depths in vault-review/SKILL.md. Its own failure message names the fix ('wire it into
review_area_families() instead of excluding it here'), so it is a signpost rather than a blocker,
but the card must delete/replace that class, not merely add files. (2) the finding says 'moving it
cannot breach the memory family (ceiling 66,000 B, live max 59,601 B)' — STALE. Live max is now
vault-review at 65,372 B, i.e. 628 B of headroom, and each of the four other families' area files
carries a 407–500 B preamble; a 5-file split copying that shape adds ~2,050–2,500 B to the
mandatory path (the checklist bytes themselves move 1:1 because those area files ARE mandatory —
measured: `mandatory_references()` returns all 4/5/6 of them for ux/conversion/legal). So the …

#### Definition of done

- `references/vault-review-areas-01-06.md`, `-07-10.md`, `-11-13.md`, `-14-16.md`, `-17-20.md`
  exist, each opening with the same three-part preamble `references/ux-review-areas-01-04.md` uses
  (title naming the family and range, one paragraph saying the procedure stays in SKILL.md, one
  paragraph saying the content is verbatim-moved), and the checklist text is moved verbatim, not
  rewritten.
- `python3 -c "import re,pathlib;print(re.search(r'^### A\\.
  Structure',pathlib.Path('vault-review/SKILL.md').read_text(),re.M))"` prints `None` — the inline
  block is gone from SKILL.md; the observable's `inline area bytes` reads `0` and `area files`
  reads `5`.
- `wc -c vault-review/SKILL.md` is under 30,000, and the `vault-review` key is deleted from
  `TARGET_EXEMPTIONS` in `tools/skill_payload_budget.py`, leaving exactly one entry
  (`design-prototype`). `python3 tools/skill_payload_budget.py` exits 0 and prints exactly one
  `exempt over target:` line.
- `tests/test_skill_behaviour.py`'s `ReviewAreaInlineFamilyExclusionTests` is deleted (both
  methods), because vault-review is now a derived family; `python3 -m unittest
  tests.test_skill_behaviour.ReviewAreaFamilyFileTests` is green and its per-family subTests now
  include `family='vault'` — assert that by deriving the family set, never by a literal count.
- `tests/test_skill_payload_budget.py` `TargetExemptionTests` no longer references
  `"vault-review"` at any of its nine current sites (lines 68, 116, 118, 127, 130, 132, 141, 145,
  150, 153); the per-entry-vs-all-or-nothing pairing that
  `test_a_shrunk_or_absent_exempted_skill_is_stale` proves is preserved using a second synthetic
  entry via `mock.patch.dict(TARGET_EXEMPTIONS, ...)` rather than by dropping the assertion.
- `tests/fixtures/skill-behaviour/context-budget.json`'s `memory` family records a fresh
  `measured_max_bytes` equal to a live `invocation_bytes('vault-review')` and, if that figure
  exceeds 66,000, a new `ceiling_bytes` computed by the fixture's own `headroom_rule` (max x 1.10,
  rounded up to the next 1,000 B) with the reason written into `latest_remeasurement_rationale`.
  The fixture's `on_failure` ranks trimming ahead …
- `python3 -m unittest tests.test_skill_behaviour.ContextBudgetTests` (the class carrying
  `test_no_invocation_exceeds_its_family_ceiling` and
  `test_the_recorded_family_maximum_matches_a_live_remeasure`) is green.
- `AGENTS.md`'s claim of "one exemption (`design-prototype`)" is re-checked: it becomes TRUE with
  this change, so either leave it and note the interaction, or align it with CLAUDE.md:258 and
  README.md:178 which defer to `TARGET_EXEMPTIONS` as source of truth. Do not leave the three doc
  copies disagreeing.
- Both language gate blocks run, not just Python: `tests/test_skill_behaviour.py` and the Node
  contract suites read each other's files (CLAUDE.md records this as measured twice in one round).

#### Pattern to copy

`ux-review/SKILL.md`'s `## Review areas` index block (a lead-in sentence plus one `-
{start}–{end}: \`references/{family}-review-areas-{NN}-{NN}.md\`` bullet per file) together with
`references/ux-review-areas-01-04.md`'s 436 B three-part preamble. On the test side, the
subject-set derivation to inherit is `review_area_families()` / `file_heading_numbers()` /
`declared_area_ranges()` in `tests/test_skill_behaviour.py` — vault-review is wired in by the
files existing, with no …

#### Reading at guide time

```bash
python3 -c "import pathlib,re,sys;sys.path.insert(0,'.');import tools.skill_payload_budget as B;t=pathlib.Path('vault-review/SKILL.md').read_text();m=re.search(r'^### A\. Structure.*?(?=^## EXECUTION STRATEGY)',t,re.S+re.M);print('inline area bytes:',len(m.group(0).encode()) if m else 0,'/ area files:',len(list(pathlib.Path('references').glob('vault-review-areas-*.md'))),'/ nothing-left-to-cut claim:','no equivalent restatement left to cut' in B.TARGET_EXEMPTIONS.get('vault-review',''))"
```

Measured 2026-08-19 on `0b746e5`: `inline area bytes: 12023 / area files: 0 / nothing-left-to-cut
claim: True`

#### Risks measured during planning

- MEASURED: creating any `references/vault-review-areas-*.md` reddens
  `tests.test_skill_behaviour.ReviewAreaInlineFamilyExclusionTests.test_vault_review_is_not_a_derived_family`,
  which asserts that glob is empty. Both its methods are green today (verified by running the
  class). Its sibling `test_the_stated_exclusion_reason_is_true` also …
- MEASURED: the memory family has 628 B of headroom (`invocation_bytes('vault-review')` = 65,372
  against `ceiling_bytes` 66,000). Area files are ON the mandatory path for all three comparable
  skills (`mandatory_references()` returns 4 for ux, 5 for conversion, 6 for legal), so the 12,023
  B move nets to zero and the split's own overhead is …
- MEASURED: dropping the `vault-review` key from `TARGET_EXEMPTIONS` reddens four
  `TargetExemptionTests` methods; three of them
  (`test_a_shrunk_or_absent_exempted_skill_is_stale`,
  `test_a_drifted_figure_is_stale_even_while_still_over_target`,
  `test_a_figure_matching_the_live_measurement_is_not_stale`) raise `KeyError` on …

---

### IMPL-11: Reproduces unchanged

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-03`
**Workstream:** C
**Reasoning tier:** standard
**Complexity:** M
**Files:** `design-prototype/templates/prototype-refresh.yml`, `design-prototype/SKILL.md`, `tests/test_design_prototype_stakeholder_loop.py`, `tools/skill_payload_budget.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Context

Reproduces unchanged. The shipped `Regenerate derived artifacts` step in
`design-prototype/templates/prototype-refresh.yml` runs `node tools/refresh.js` with only
`CHROME_PATH` in its `env:`, and `design-prototype/SKILL.md` names the opt-in nowhere (0 hits for
`REFRESH_ALLOW_PACKAGE_SCRIPTS` or `--allow-package-scripts` across `design-prototype/templates`
and `SKILL.md`). Confirmed the blast radius: both project-supplied preview routes set
`requiresOptIn: true` (refresh.js:289 for `package.json`'s `refresh:previews`, :360 for
`prototype.json`'s `refresh.previews.command`), and the shipped
`design-prototype/tools/package.json` declares no `refresh:previews` — so the default prototype
legitimately reports `no preview command configured`, while a customer prototype that declares
either one silently stops regenerating hub previews: refresh.js:471 returns `skip(...)`, the job
exits 0.

#### Definition of done

- The `Regenerate derived artifacts` step in `design-prototype/templates/prototype-refresh.yml`
  carries `REFRESH_ALLOW_PACKAGE_SCRIPTS: '1'` in its `env:` alongside `CHROME_PATH`, with a
  one-line comment naming the prototype's own CI as the operator granting the opt-in.
- `design-prototype/SKILL.md` PHASE 9 states the opt-in where it describes the publishing
  workflow, without altering any string the three `phase_nine` assertions pin (`The workflow
  publishes; it never pushes.`, `There are two valid changelog orders.`, `set the Pages source to
  GitHub Actions`, `Before the first public push that invites reviewers`, `configured third-party
  backend stores their threads`, `dump contains …
- A fourth paired fact is added to
  `test_refresh_workflow_and_skill_documentation_describe_the_same_architecture`: the env key read
  off the parsed template's steps, and the opt-in named in `normalized(self.phase_nine)`.
- `TARGET_EXEMPTIONS["design-prototype"]`'s leading byte figure in `tools/skill_payload_budget.py`
  is re-measured to the new `wc -c design-prototype/SKILL.md`, so `python3
  tools/skill_payload_budget.py` exits 0 (`stale_exemptions` fails on any mismatch, not just on
  dropping under target).
- `tests/fixtures/skill-behaviour/context-budget.json`'s `design` family records the re-measured
  `measured_max_bytes` byte-exactly. The `design` family's live headroom is 7 B (ceiling 51,000;
  `invocation_bytes('design-prototype')` 50,993), so the card either trims at least as many bytes
  from PHASE 9 as it adds, or moves the ceiling per the fixture's `headroom_rule` and writes the
  reason into the family rationale as …
- `python3 -m unittest tests.test_design_prototype_stakeholder_loop
  tests.test_prototype_refresh_workflow_contract tests.test_skill_behaviour
  tests.test_skill_payload_budget` is green.
- The observable prints `REFRESH_ALLOW_PACKAGE_SCRIPTS` in the step's env list and `SKILL.md names
  the opt-in: True`.

#### Pattern to copy

`tests/test_design_prototype_stakeholder_loop.py::PrototypeStakeholderLoopContractTests::test_refresh_workflow_and_skill_documentation_describe_the_same_architecture`
— three numbered paired facts, each read structurally off `yaml.safe_load(self.workflow)` and
textually off `normalized(self.phase_nine)`. Add a fourth pair in the same shape. Do not start a
new module: `tests/test_prototype_refresh_workflow_contract.py` is explicitly scoped to structure
(permissions, jobs, …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import yaml,pathlib' 'w=yaml.safe_load(pathlib.Path("design-prototype/templates/prototype-refresh.yml").read_text(encoding="utf-8"))' 'steps=[s for j in w["jobs"].values() for s in j.get("steps",[]) if "refresh.js" in str(s.get("run",""))]' 'print("refresh.js steps:", [(s["name"], sorted(s.get("env",{}))) for s in steps])' 'print("SKILL.md names the opt-in:", "ALLOW_PACKAGE_SCRIPTS" in pathlib.Path("design-prototype/SKILL.md").read_text(encoding="utf-8"))')"
```

Measured 2026-08-19 on `0b746e5`: `refresh.js steps: [('Regenerate derived artifacts',
['CHROME_PATH'])] SKILL.md names the opt-in: False`

#### Risks measured during planning

- Measured, and the reason this is M not S: the `design` context family has 7 B of headroom
  (`invocation_bytes('design-prototype')` = 50,993 against a 51,000 ceiling). Any sentence added
  to `design-prototype/SKILL.md` breaches it unless offset by a trim.
  `test_the_recorded_family_maximum_matches_a_live_remeasure` compares …
- Any byte change to `design-prototype/SKILL.md` also makes
  `TARGET_EXEMPTIONS["design-prototype"]`'s recorded `43,714 B` stale — `stale_exemptions` fails
  independently on a figure mismatch, so `python3 tools/skill_payload_budget.py` goes red even
  though the file is still legally over target. Both budget artifacts must move together.
- PHASE 9 is one of five phase sections sliced by two contract suites; a trim inside it must avoid
  seven exact strings asserted by `test_publishing_instructions_disclose_comment_privacy`,
  `test_refresh_workflow_publishes_once_from_one_process_and_keeps_full_history`, and …

---

### IMPL-12: IV-11's two load-bearing halves have landed (`main()` now returns 1 for an unexempt …

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-11`
**Workstream:** C
**Reasoning tier:** economy
**Complexity:** S
**Files:** `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`

#### Context

IV-11's two load-bearing halves have landed (`main()` now returns 1 for an unexempt `over-target`
skill; CLAUDE.md/README.md no longer inline the byte figures — CR-06/IMPL-17, commits f2ee32e and
8fd689f). What survives is the third artifact the finding named: the stale paragraph inside
`tests/fixtures/skill-behaviour/context-budget.json`, `families.memory.rationale`. It is now wrong
on both facts it asserts. It says "vault-review/SKILL.md is now 29,947 B against the 30,000 B
per-file target — 53 B … and it holds no TARGET_EXEMPTIONS entry" and repeats it later ("still
sits 53 B under the 30,000 B target"); the live file is 30,264 B and
`tools.skill_payload_budget.TARGET_EXEMPTIONS` holds a reviewed `vault-review` entry recording
exactly 30,264 B. A `grep` across the tree confirms this JSON string is the ONLY non-`docs/`
survivor of the claim — CLAUDE.md, README.md and AGENTS.md are all clean. The fix is the one
CLAUDE.md's own context-budget gotcha already resolved to: stop restating a per-file byte figure
where nothing measures it, and add the guard that makes a restatement fail.

#### Definition of done

- `families.memory.rationale` in `tests/fixtures/skill-behaviour/context-budget.json` carries no
  present-tense per-file claim about any skill's SKILL.md size or its TARGET_EXEMPTIONS membership
  — both the `**Separate and unresolved: … 29,947 B … holds no TARGET_EXEMPTIONS entry.**`
  sentence and the later `The separate per-file note above is unchanged and still live: … still
  sits 53 B under the 30,000 B target.` …
- The rationale's family-ceiling history is untouched: every historical family-maximum figure it
  already recorded (55,046 / 57,531 / 57,541 / 57,865 / 59,382 / 60,214 / 60,292 B) is still
  present, and `spec['rationale'].strip()` stays non-empty so
  `test_every_family_has_a_recorded_ceiling` still passes.
- A new test in `tests/test_skill_behaviour.py` derives its subject from the fixture itself (every
  `families.*.rationale` string, not a hardcoded `memory`) and fails if any of them asserts
  TARGET_EXEMPTIONS membership or a per-file 30,000 B target figure for a named skill; it is
  proved non-vacuous by re-inserting the deleted sentence into the live string and showing the
  assertion reddens.
- `python3 -m unittest tests.test_skill_behaviour tests.test_skill_payload_budget` is green.
- `python3 tools/skill_payload_budget.py; echo EXIT=$?` still prints `vault-review 30264 B
  exempt-over-target` and `EXIT=0` — the card changes no exemption, only the prose that
  misdescribes it.

#### Pattern to copy

`ContextBudgetGotchaTests` + `ByteLiteralCaseTests` in `tests/test_skill_behaviour.py` (region
extractor `context_budget_gotcha()` at module scope, `assertNotRegex(region, BYTE_LITERAL)` for
the invariant, and a companion test that appends each measured spelling to the REAL region and
proves the assertion would redden — non-vacuity, not a synthetic fixture). `BYTE_LITERAL` at
`tests/test_skill_behaviour.py` is reusable as-is. The alternative home, if the guard is framed as
…

#### Reading at guide time

```bash
python3 -c 'import json,sys,pathlib;sys.path.insert(0,".");import tools.skill_payload_budget as b;r=json.loads(pathlib.Path("tests/fixtures/skill-behaviour/context-budget.json").read_text())["families"]["memory"]["rationale"];print("rationale claims no exemption entry:","holds no TARGET_EXEMPTIONS entry" in r,"/ live entry exists:","vault-review" in b.TARGET_EXEMPTIONS);print("rationale states 29,947 B:","29,947 B" in r,"/ live bytes:",len(open("vault-review/SKILL.md","rb").read()))'
```

Measured 2026-08-19 on `0b746e5`: `rationale claims no exemption entry: True / live entry exists:
True rationale states 29,947 B: True / live bytes: 30264`

#### Risks measured during planning

- Measured: `test_every_family_has_a_recorded_ceiling` asserts `spec['rationale'].strip()` is
  truthy. Deleting the whole rationale (rather than the two stale sentences) reddens it.
- Measured: the rationale legitimately contains ~15 historical byte figures for the FAMILY
  maximum. A guard modelled naively on `test_the_gotcha_carries_no_inlined_headroom_byte_literal`
  (blanket `assertNotRegex(BYTE_LITERAL)`) would fail on correct history — the subject must be
  narrowed to per-file/exemption claims.
- Measured: `tests/test_goal_loop_contract.py` names
  `tests/fixtures/skill-behaviour/context-budget.json` only inside a documented workstream
  file-list fixture; it reads no content of the JSON, so a rationale edit does not reach it.

---

### IMPL-13: Two of the three gate docs were repaired; AGENTS

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-14`
**Workstream:** C
**Reasoning tier:** economy
**Complexity:** S
**Files:** `AGENTS.md`, `tests/test_version_consistency.py`

#### Context

Two of the three gate docs were repaired; AGENTS.md was not, and nothing pins any of them.
CLAUDE.md:258-259 and README.md:178-181 now defer to `TARGET_EXEMPTIONS` as the source of truth
and state no count. AGENTS.md's `## Quality gates` region still reads "The target's one reviewed
exemption (`design-prototype`) is recorded in `tools/skill_payload_budget.py`" while the live dict
holds two entries (`design-prototype`, `vault-review`). The finding's second claim also still
holds: `GATE_DOCS` in tests/test_version_consistency.py pins only the bash fence,
`tests/test_skill_payload_budget.py` never opens a gate doc, and the suite is green with AGENTS.md
stale. The card is a doc repair plus the derived guard that makes the next drift a red suite.

#### Definition of done

- `AGENTS.md`'s `## Quality gates` region states no count of exemptions and names
  `TARGET_EXEMPTIONS` as the source of truth, matching the wording CLAUDE.md and README.md already
  carry.
- A new test in `tests/test_version_consistency.py` derives its subject set from
  `tools.skill_payload_budget.TARGET_EXEMPTIONS` (never a literal count or list) and asserts, per
  gate doc, that the doc's budget region either names every live entry or names
  `TARGET_EXEMPTIONS`.
- The region is read with `section_body`, not with a whole-file search — measured: a whole-file
  check reports `AGENTS.md names: ['design-prototype', 'vault-review']` because `vault-review`
  also appears in its `## Skills` table, so a whole-file guard passes on today's defect.
- A paired non-vacuity companion builds a temp tree where one document's budget region drops one
  live entry and asserts exactly that omission is reported, in the shape of
  `test_a_skill_missing_from_one_documents_region_is_detected`.
- A second companion proves the region scoping is load-bearing: a temp document naming a live
  entry only outside its budget region does not satisfy the check.
- `python3 -m unittest tests.test_version_consistency tests.test_skill_payload_budget` is green
  and `python3 tools/skill_payload_budget.py` exits 0.
- The observable prints `defers: True` for all three documents and `pinned by a test: True`.

#### Pattern to copy

`tests/test_version_consistency.py`'s `SKILL_INVENTORY_REGIONS` family —
`test_every_discovered_skill_is_named_in_each_documents_inventory_region` (derived subject set,
per-document `subTest`, region read with `section_body` and never the whole file) with its two
paired non-vacuity companions `test_a_name_only_outside_the_inventory_region_is_not_credited` and
`test_a_skill_missing_from_one_documents_region_is_detected`. Add a `BUDGET_REGIONS =
{"CLAUDE.md": "## Quality …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys,pathlib' 'sys.path.insert(0,".")' 'from tests.contract_support import section_body' 'from tools.skill_payload_budget import TARGET_EXEMPTIONS as E' 'R={"CLAUDE.md":"## Quality gates","AGENTS.md":"## Quality gates","README.md":"## Development"}' 'for n,h in R.items():' '    b=section_body(pathlib.Path(n).read_text(encoding="utf-8"), h)' '    print(n, "names:", sorted(s for s in E if s in b), "defers:", "TARGET_EXEMPTIONS" in b)' 'print("pinned by a test:", any(all(k in pathlib.Path(p).read_text(encoding="utf-8") for k in ("AGENTS.md","TARGET_EXEMPTIONS")) for p in ("tests/test_skill_payload_budget.py","tests/test_version_consistency.py")))')"
```

Measured 2026-08-19 on `0b746e5`: `CLAUDE.md names: ['design-prototype'] defers: True AGENTS.md
names: ['design-prototype'] defers: False README.md names: ['design-prototype'] defers: True
pinned by a test: False`

#### Risks measured during planning

- Measured false negative: a whole-file check on AGENTS.md returns both live entries because
  `vault-review` sits in its `## Skills` table. A guard written without `section_body` passes on
  the exact defect this card exists to close — this is CR-37's failure repeating.
-
  `tests/test_version_consistency.py::VersionConsistencyTests::test_agents_md_names_no_literal_toolkit_semver`
  asserts AGENTS.md matches no `\b\d+\.\d+\.\d+\b`. The new wording must not introduce one;
  `30,000 bytes` and `43,714 B` are safe (commas, not dots).
- `test_every_documented_test_name_resolves_to_a_defined_test` sweeps `test_*` identifiers in code
  spans across CLAUDE.md/AGENTS.md/README.md. Naming the new test in any of those docs before it
  exists reddens that sweep.

---

### IMPL-14: `

**Source:** `docs/audits/code-review-report-v13.md#CR-05`
**Workstream:** D
**Reasoning tier:** standard
**Complexity:** M
**Files:** `CLAUDE.md`

#### Context

`.github/workflows/tests.yml` has still never executed. At HEAD (62976cb) the newest run
32234634378 is `conclusion: failure` with `createdAt == updatedAt` (0 s), jobs `total_count: 0`,
and the run's check suite reports `latest_check_runs_count: 0`; check-runs for the HEAD commit is
0. Workflow-scoped, 0 of the newest 40 `tests.yml` runs concluded success. The finding's own Read
how is contaminated and cannot be repaired in place (the report is immutable): `gh run list
--limit 40 --json conclusion` now spans all workflows and returns 6 successes that are all
GitHub's own `Dependabot Updates` runs. The account-level half of the Recommendation is not
agent-doable — `gh api /users/mkoslacz/settings/billing/actions` returns 404 with `needs the
"user" scope` and the active token carries only `gist, read:org, repo, workflow`. The writable
half is the second: re-derive the root cause in CLAUDE.md from evidence the current token does
reach, rather than inheriting the billing explanation.

#### Definition of done

- CLAUDE.md's CI bullet no longer asserts Actions billing as the cause; billing is named as the
  still-unconfirmed hypothesis and the measured facts are stated separately from it.
- It records the discriminators reachable with the current token: Actions `enabled: true` /
  `allowed_actions: all` and the workflow `state: active` (so neither Actions nor the workflow is
  disabled), and `Dependabot Updates` concluding `success` on the same private repo while every
  `.github/workflows/tests.yml` run concludes `failure` with jobs `total_count: 0` and
  `latest_check_runs_count: 0`.
- It records that the `tests.yml` workflow record's `name` is its own path while the file declares
  `name: tests`, and that `Dependabot Updates`' record shows a real name — evidence GitHub has
  never parsed the file's `name:` for this workflow.
- It names the exact blocked confirmation verbatim: `gh api
  /users/mkoslacz/settings/billing/actions` → 404 with `needs the "user" scope`, unblocked only by
  an operator running `gh auth refresh -h github.com -s user`; the card does not attempt it.
- It carries a workflow-scoped re-read command and states why the whole-account form is wrong: `gh
  run list --limit 40 --json conclusion` counts `Dependabot Updates` successes and reads 6 while
  `tests.yml` has 0.
- The operational instruction survives: green local gates do not imply green CI, run the
  documented block locally before trusting a merge.
- No committed report under `docs/audits/` or `docs/impl-guides/` is edited, and
  `.github/workflows/tests.yml` is unchanged.
- With the change staged: `python3 -m unittest tests.test_binding_behaviour_claim_contract
  tests.test_lightweight_contract tests.test_report_content_contract` green, and `python3
  references/finding_guard.py check --root . --base HEAD` green.

#### Pattern to copy

The existing `- **CI is red on every push and has been since at least 2026-08-07**` bullet in
CLAUDE.md's `## Current state` (a measured claim + the blocked confirmation step + the operational
consequence), and the `git merge-base origin/main HEAD` gotcha bullet as the shape for 'here is
what was measured, here is why the obvious reading is wrong, here is the correct reader'.
`tests/test_binding_behaviour_claim_contract.py` is the precedent for a CLAUDE.md claim that a
guard …

#### Reading at guide time

```bash
gh api "repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=40" --jq 'reduce .workflow_runs[] as $r ([0,0]; [.[0] + (if $r.conclusion == "success" then 1 else 0 end), .[1] + 1])'
```

Measured 2026-08-19 on `0b746e5`: `[0,40]`

#### Risks measured during planning

- Measured: the CI bullet sits inside the region `claimed_dispositions()` parses —
  `_section_body('## Current state')` then `_subsection_body('### Checkout estimator
  dispositions')`, whose body runs to the end of the section (line 384), past the CI bullet at
  line 376. The parser returns exactly the 8 claims today; a rewritten bullet must …
- Measured:
  `tests/test_binding_behaviour_claim_contract.py::test_no_instruction_file_still_claims_a_refusal`
  asserts CLAUDE.md/AGENTS.md/README.md never match `refuse[sd]? by name` — new prose must avoid
  that phrase.
- The account-level half of the Recommendation cannot be closed by the card: `gh api
  /users/mkoslacz/settings/billing/actions` → `404` plus `This API operation needs the "user"
  scope`; `gh auth status` shows scopes `gist, read:org, repo, workflow`. The card must hand this
  off explicitly rather than claim resolution.

---

### IMPL-15: Reproduced at HEAD

**Source:** `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-01`
**Workstream:** D
**Reasoning tier:** standard
**Complexity:** S
**Files:** `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`, `CLAUDE.md`

#### Context

Reproduced at HEAD. Both `start-impl/SKILL.md` and `impl-verify/SKILL.md` carry the identical
sentence `Stage this report (\`git add\`) and run the full test suite once, with it staged`, and
neither names the derived subject set. The delta between that run and the integration run
preceding it is one file under `docs/`, visible only to the modules that read
`tracked_markdown_records()`. I re-derived the set with the Boundary's own command, `grep -l
tracked_markdown_records tests/*.py`: it returns five paths, one of which
(`tests/contract_support.py`) defines the helper and is deliberately not named `test_*`, so
`unittest discover` never collects it. The four runnable modules are `test_goal_loop_contract`,
`test_lightweight_contract`, `test_report_content_contract`, `test_runtime_execution_contract`. I
ran them at HEAD: `Ran 202 tests in 135.552s / OK`. NOTE the report's own figure does not
reproduce — it claims `597 tests in 291 s`; the derivation it names yields 202. Re-derive rather
than copying 597 into the card.

#### Definition of done

- Both `start-impl/SKILL.md` and `impl-verify/SKILL.md` replace the full-suite mandate with a
  derived one that names `grep -l tracked_markdown_records tests/*.py` as the source of the
  modules to re-run, and states that a path the grep returns which `unittest discover` cannot
  collect (`tests/contract_support.py`) is excluded.
- The staged-state rule itself is unchanged: the staged state remains the measurement state, and
  the unstage-and-re-run-on-red path survives in both files.
- `wc -c start-impl/SKILL.md` is <= 29,995 and `wc -c impl-verify/SKILL.md` is <= 29,928 —
  net-neutral or shrinking in each. The named trim available in BOTH files is the non-normative
  clause ` — that cost is paid on failure, not on every\nsuccess.` (56 B, measured, and outside
  both pinned sentences); `start-impl/SKILL.md` additionally carries ` A failed check is a
  document\ndefect to fix, not a warning to waive.` (68 …
- `python3 tools/skill_payload_budget.py; echo EXIT=$?` prints `EXIT=0` with neither skill in
  `over-target` status.
- The two pinning tests in `tests/test_runtime_execution_contract.py` are updated to the new
  wording and still pin two sentences per skill separately.
- `CLAUDE.md`'s convention bullet (the one reading `stage the report (\`git add\`) and re-run the
  full test suite with it staged before it is committed`) is updated to the same rule, so the
  injected instruction file does not contradict the skills. `AGENTS.md` and `README.md` carry no
  copy of this sentence — confirmed by grep — so neither needs an edit.
- `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour
  tests.test_skill_payload_budget` is green.

#### Pattern to copy

`test_start_impl_stages_its_own_report_before_re_running_gates` and
`test_impl_verify_stages_its_own_report_before_re_running_gates` in
`tests/test_runtime_execution_contract.py` — each reads the SKILL.md whitespace-normalized (`"
".join(text.split())`) and pins TWO sentences separately (the ordering rule and its
generalization), with the comment above them recording why one probe covering both is
insufficient. These two tests pin the exact wording this card changes, so they …

#### Reading at guide time

```bash
python3 -c 'import pathlib;[print(s,"full-suite mandate:","run the full test suite once, with it staged" in t,"/ names the derived subject set:","tracked_markdown_records" in t) for s,t in ((s,pathlib.Path(s+"/SKILL.md").read_text(encoding="utf-8")) for s in ("start-impl","impl-verify"))]'
```

Measured 2026-08-19 on `0b746e5`: `start-impl full-suite mandate: True / names the derived subject
set: False impl-verify full-suite mandate: True / names the derived subject set: False`

#### Risks measured during planning

- MEASURED, byte-tight: `start-impl/SKILL.md` is 29,995 B (5 B of headroom) and
  `impl-verify/SKILL.md` is 29,928 B (72 B). Since the gate now returns 1 for an unexempt
  `over-target` skill, any net growth fails `python3 tools/skill_payload_budget.py` outright
  rather than warning. The replacement sentence naming a grep command is LONGER than …
- MEASURED: the report's `597 tests / 291 s` does not reproduce. The four collectible modules the
  Boundary's own grep derives hold 202 tests and ran in 135.552 s green at HEAD. Adding the two
  other `contract_support` consumers (`test_review_cycle_change_brief_contract`,
  `test_version_consistency`) reaches 243. Do not restate 597 in the …
- MEASURED: `grep -l tracked_markdown_records tests/*.py` returns `tests/contract_support.py`,
  which is deliberately not `test_*` so `unittest discover` never collects it. A card that pipes
  the grep straight into `python3 -m unittest` produces a module name unittest can load but that
  contains no tests — the skill text must say what to do …

---

### IMPL-16: Reproduces exactly, confirmed against the files on disk rather than the injected copy as …

**Source:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md#IV-01`
**Workstream:** D
**Reasoning tier:** standard
**Complexity:** S
**Files:** `CLAUDE.md`, `tests/test_runtime_execution_contract.py`

#### Context

Reproduces exactly, confirmed against the files on disk rather than the injected copy as
`references/untrusted-content.md` requires. `CLAUDE.md`'s report-staging bullet under `##
Conventions` still ends "stage the report (`git add`) and re-run the full test suite with it
staged before it is committed" and still attributes that to `start-impl/SKILL.md` and
`impl-verify/SKILL.md`. Neither says it: both now carry the shipped rule "Stage this report (`git
add`) and run the full test suite once, with it staged … On a red staged run, unstage the report
and re-run the suite to separate a defect in the report from a defect in the tree", and the two
paragraphs are whitespace-identical to each other for 330 characters (measured). `CLAUDE.md` is
injected into every session here, so an agent following it runs the documented gate block twice —
the duplicate `IMPL-07` existed to remove. The bullet is also the only surviving home of the
class-level generalization. Only `CLAUDE.md` carries the stale text: `AGENTS.md` and `README.md`
have no staging bullet (measured).

#### Definition of done

- `CLAUDE.md`'s report-staging bullet states the shipped rule — one full-suite run with the
  round's artifacts staged, and unstage-and-re-run only on a red staged run — and the string
  `re-run the full test suite with it staged` no longer appears anywhere in `CLAUDE.md`.
- The bullet no longer attributes to `start-impl/SKILL.md` and `impl-verify/SKILL.md` a sentence
  neither file carries; if it names them, it names what they actually say.
- The class-level generalization is kept, not dropped with the stale sentence:
  `tracked_markdown_records()` reads `git ls-files`, so an unstaged report is invisible to a
  content-level gate, and `REPORT_ROLE_NAME` matches `-impl-report-` and `-verify-report-` alike.
- A derived agreement test pins the three copies: the claim is read out of one `SKILL.md` by a
  named marker constant and required verbatim (whitespace-collapsed) in the other skill and in
  `CLAUDE.md`, with a non-degeneracy guard on the claim so a short fragment cannot hold for almost
  any wording. No literal copy of the sentence is written into the test.
- Non-inert revert probe, run by the integrator: reverting the bullet in `CLAUDE.md`, and
  separately drifting the paragraph in each `SKILL.md`, each reddens the new test; the reddened
  set difference is recorded per probe and each restore is verified with `cmp`.
- Gates: `python3 -m unittest tests.test_runtime_execution_contract` green (76 tests today), and
  `python3 tools/skill_payload_budget.py` output unchanged — `CLAUDE.md` is on no skill's
  invocation path (measured via `invocation_files`), so no family headroom is spent.

#### Pattern to copy

`test_the_executor_and_verifier_agree_the_verifier_measures_the_whole_tree`
(tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests) with its helper
`verifier_whole_tree_claim` and the `WHOLE_TREE_MARKER` constant — the claim is selected by a
stable marker, read out of one file, required verbatim in the other, and guarded for
non-degeneracy (`claim.count(",") > 1`) so a collapsed fragment cannot satisfy the agreement.
`EXECUTOR_SKILL` and `VERIFIER_SKILL` …

#### Reading at guide time

```bash
python3 -c "import pathlib; n=lambda p: ' '.join(pathlib.Path(p).read_text(encoding='utf-8').split()); print('claude_mandates_rerun=', 're-run the full test suite with it staged' in n('CLAUDE.md'), 'skills_mandate_rerun=', ('re-run the full test suite' in n('start-impl/SKILL.md'), 're-run the full test suite' in n('impl-verify/SKILL.md')))"
```

Measured 2026-08-19 on `0b746e5`: `claude_mandates_rerun= True skills_mandate_rerun= (False,
False)`

#### Risks measured during planning

- The bullet is the only surviving home of the class-level rule about gates whose input includes
  the round's own artifacts. A rewrite that deletes the stale sentence and the generalization with
  it loses a rule with no other home — CLAUDE.md's own trimming-vs-re-flooring gotcha ranks 'move
  the detail' above 'delete it'.
- `test_every_documented_gate_block_copy_is_identical` (tests/test_version_consistency.py)
  requires the quality-gate block byte-identical across `CLAUDE.md`, `AGENTS.md` and `README.md`,
  with `.github/workflows/tests.yml` as a fourth copy. The bullet sits under `## Conventions`,
  outside that block, and neither `AGENTS.md` nor `README.md` …
- A derived agreement couples `CLAUDE.md`'s prose to `impl-verify/SKILL.md`, which has 72 B of
  payload headroom (29,928 B against the 30,000 B target; `start-impl` has 5 B at 29,995 B). That
  coupling is intended, but the claim must be selected by a stable marker rather than by an offset
  or a byte length, or a future one-word skill edit …

---

### IMPL-17: Reproduces exactly as written

**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06`
**Workstream:** E
**Reasoning tier:** high
**Complexity:** M
**Files:** `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Context

Reproduces exactly as written. `tools/probe_runner.py`'s `_run` starts the spec's `command` with
`subprocess.Popen(command, shell=True, cwd=str(root), start_new_session=True)`; `load_spec` only
checks the field is present and non-blank (`NON_EMPTY_FIELDS`), and neither `validate` nor
`validate_probe_content` inspects it. `containment_refusal` constrains `target_path` only.
Measured live: `_run("echo owned > <tmp>/escaped.txt ; echo ran", Path("."))` returned no refusal
and wrote a file outside the root. The snapshot/restore covers the single target path, so anything
the command does elsewhere is unrecoverable. Line cells in the finding (`:830`, `:355-386`,
`:388-440`) are stale; the live symbols are `_run`, `containment_refusal`, `validate`,
`validate_probe_content`, `NON_EMPTY_FIELDS`, and the module docstring's enumerated refusal list.

#### Definition of done

- The spec's `command` no longer reaches a shell: the child is started from an argv list, and a
  command carrying shell metacharacters cannot write outside `--root`.
- A named refusal code (e.g. `command-refused:`) is both emitted by the module and enumerated in
  its module docstring's refusal list, so
  `RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted` stays green with
  its set equality and its `declared > 5` anchor unchanged.
- The refusal is reachable from the validation path, not only from execution: a spec whose command
  is not admissible is reported by `--validate-only` as refused, before any mutation is written or
  any snapshot taken.
- Every command the existing suite drives is either admissible under the new rule or updated in
  the same commit — no test is deleted and `python3 -m unittest tests.test_probe_runner` reports a
  count no lower than today's.
- The process-group kill path is preserved for a non-shell child: `start_new_session=True` is
  retained with its rationale restated (the docstring currently justifies it by `shell=True`), and
  `MutationWindowTests`, `SignalledRunTests`, `SignalDuringCloseTests` and `AbandonedRunTests` are
  green.
- If shell pipelines are kept for any command, that is a named reviewed exception with its
  measurement in the docstring, not the default.
- A revert probe on the new refusal is specified and run through `tools/probe_runner.py
  --validate-only` plus a real run, and its reddened set is recorded.
- `python3 -m coverage report --include='tools/*' --fail-under=83`, `python3 -m ruff check .` and
  `python3 -m mypy` all pass.

#### Pattern to copy

`containment_refusal` in tools/probe_runner.py — returns `""` or a `target-outside-root: …` reason
string, with a docstring explaining what is resolved and why; and `ContainmentTests` in
tests/test_probe_runner.py, which proves the refusal happens before anything is written. The
vocabulary gate to satisfy is
`RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted`, which AST-derives
declared codes from the module docstring and emitted codes from …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys,pathlib,tempfile' 'sys.path.insert(0,"tools")' 'import probe_runner as P' 'out=pathlib.Path(tempfile.mkdtemp())/"escaped.txt"' 'r=P._run("echo owned > " + str(out) + " ; echo ran", pathlib.Path("."), timeout=30)' 'print("refusal:", repr(r.error), "escaped write:", out.exists(), repr(out.read_text().strip() if out.exists() else ""))')"
```

Measured 2026-08-19 on `0b746e5`: `refusal: '' escaped write: True 'owned'`

#### Risks measured during planning

- Measured: 11 test methods in tests/test_probe_runner.py drive commands the recommended
  `shlex.split` + interpreter allowlist would refuse — `sh destroy.sh`, `sh quiet.sh`,
  `HANGING_COMMAND = "sh fake_suite.sh"`, `ALWAYS_HANGING_COMMAND = "sleep 10"`, `"true"`, `"cat
  other.txt > second-ran"`, `COPY_OUT_OF_THE_WINDOW = "cat {path} > …
- Measured: `_run`'s own docstring grounds `start_new_session=True` in the child being a shell
  ("with `shell=True` the direct child is a shell, and killing only that leaves whatever it
  spawned running"). Removing the shell without restating and re-testing the group-kill rationale
  leaves `_terminate`'s `os.killpg` path documented against a …
- Measured: `RefusalVocabularyTests` asserts declared == emitted in both directions with an anchor
  on `target-outside-root` and `len(declared) > 5`. A new code added to the code but not the
  docstring (or vice versa) reddens the suite; adding one to the docstring alone reddens it too.

---

### IMPL-18: Reproduced at HEAD

**Source:** `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04`
**Workstream:** E
**Reasoning tier:** standard
**Complexity:** M
**Files:** `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Context

Reproduced at HEAD. `measure()` opens `_MutationWindow` before the baseline run, but the read-back
that compares the target to the snapshot sits AFTER the `with` block. Five returns now exit
through `__exit__` without ever reaching it — `baseline_run.error`, `baseline-uncollected:`,
`payload-inert:`, `mutation-failed:`, and the containment-clean baseline path — and
`_MutationWindow.restore()` swallows OSError by design. Measured with a two-probe spec whose first
probe's command prints `Ran 1 test` and then `rm -rf sub`: P1 returns `refused / mutation-failed`,
the target file is gone, no `tree-left-mutated:` reason is emitted, and P2 is measured against the
corrupted tree and printed as `green-control`. The sibling the finding did not name reproduces
too: with the command `rm -rf sub` alone, P1 returns `baseline-uncollected:` whose message
literally asserts `sub/target.txt carries no probe mutation` while the file is deleted. Exit stays
1, so no run reports silently green; the harm is a corrupted-tree measurement printed as valid
evidence beside a `green-control` row, in the repository's own evidence pipeline.

#### Definition of done

- Every exit from `measure()` that leaves the mutation window passes through the same snapshot
  read-back; when the bytes or mode differ, the result is `_left_mutated`'s `restore-failed` with
  the `tree-left-mutated:` reason naming the resolved path, and the in-window refusal reason is
  carried alongside rather than replacing it.
- A new fixture constant beside `DESTROYS_ITS_DIRECTORY` destroys the target's directory during
  the BASELINE run; a test in `AbandonedRunTests` asserts P1 is `restore-failed`, the stdout row
  names `working tree left mutated at <resolved path>`, P2 is `abandoned`, and P2's command never
  ran.
- The false assertion is gone: no refusal message claims `carries no probe mutation` or `was
  restored byte-for-byte` on a run where the read-back did not confirm it.
- `restore_verified` stays `False` for `payload-inert:` and `mutation-failed:` even when the
  read-back finds the tree clean —
  `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal` asserts
  `assertFalse(result2.restore_verified)` and `_carry_forward(probe2, result2) is None`.
- `python3 -m unittest tests.test_probe_runner` is green, and `python3 -m coverage report
  --include='tools/*' --fail-under=83` still passes.
- Any new reason code is added to the module docstring — `RefusalVocabularyTests` derives the
  vocabulary from the docstring and from the emitted literals by AST and requires the two sets to
  be equal.

#### Pattern to copy

`_left_mutated(probe, target, detail)` already exists at `tools/probe_runner.py` and already emits
the `tree-left-mutated:` reason with verdict `restore-failed`, which `execute()` reads to abandon
the rest of the batch — reuse it rather than minting a new reason code. Structurally, copy the
shape the post-window path already has: one read-back (`target.read_bytes()` + `stat.S_IMODE`) in
ONE place after the window, applied to every outcome, with `_left_mutated` winning over …

#### Reading at guide time

```bash
python3 -c 'import sys,tempfile,pathlib;sys.path.insert(0,".");import tools.probe_runner as PR;d=pathlib.Path(tempfile.mkdtemp());(d/"sub").mkdir();(d/"sub/target.txt").write_text("GUARD\n");(d/"other.txt").write_text("KEEP\n");(d/"boom.sh").write_text("echo \"Ran 1 test\"\nrm -rf sub\n");(d/"quiet.sh").write_text("echo \"Ran 1 test\"\n");r=PR.execute(PR.Spec(probes=[PR.Probe("P1","sub/target.txt","GUARD\n","","sh boom.sh",("t",)),PR.Probe("P2","other.txt","KEEP\n","","sh quiet.sh",(),green_control="none")]),d);print([(x.probe_id,x.verdict,x.reasons[0][:17] if x.reasons else "") for x in r]);print("target gone:",not (d/"sub/target.txt").exists())'
```

Measured 2026-08-19 on `0b746e5`: `[('P1', 'refused', 'mutation-failed: '), ('P2',
'green-control', '')] target gone: True`

#### Risks measured during planning

- MEASURED TRAP: `test_both_uncollected_refusals_fire_under_a_carried_baseline` requires BOTH
  probes to be measured after `baseline-uncollected:` (`counted.call_count == 2`, two `refused`
  rows, no `abandoned`). Routing `baseline-uncollected:` unconditionally through `restore-failed`
  would abandon P2 and redden it. The escalation must be …
- MEASURED TRAP:
  `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal` patches
  `_atomic_write` to raise `OSError`. Because `restore()` short-circuits on `matches_snapshot()`,
  the tree is genuinely clean there — so the read-back must keep the verdict `mutation-failed` AND
  keep `restore_verified=False`. A …
- `RefusalVocabularyTests` equates the docstring-declared and AST-emitted refusal-code sets and
  asserts `len(declared) > 5`. A new code emitted but undocumented (or documented but unemitted)
  fails it in both directions.

---

### IMPL-19: Reproduces exactly

**Source:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-06`
**Workstream:** F
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_report_content_contract.py`

#### Context

Reproduces exactly. `confirmation_claim_scopes` (now at
tests/test_report_content_contract.py:1188, moved from the cited :752-806) still has no notion of
a `## Probe results` section: it scans every line for `CONFIRMATION_CLAIM` and returns the
enclosing table row, so a probe row whose byte-exact `payload_new` reproduces the historical
defect phrasing is read as an unevidenced confirmation claim. Measured across the live corpus: of
6 post-rule claim scopes, 4 are probe rows (`PROBE-CE-01` twice, `VP-04`, `RV-04`). The suite is
green only because each of those rows happens to carry a command result, which is a repair that
would not exist for a row where no command result belongs.

#### Definition of done

- `confirmation_claim_scopes` excludes any line falling inside a `## Probe results` section,
  deriving the section span from `tests/test_runtime_execution_contract.py`'s
  `PROBE_RESULTS_HEADING`/`probe_table` rather than from a second local heading parser.
- The observable returns `scopes: 0` for the `…verify-report-20260806-2350.md` report — the
  `VP-04` probe row no longer enters the claim scope.
- `POST_RULE_CONFIRMATION_FLOOR` (1) and `PRE_RULE_CONFIRMATION_SCOPE_FLOOR` (4) are left
  unchanged, and the implementation report records the re-measurement: post-rule scopes 6 → 2,
  pre-rule would-fail scopes 4 → 4. Lowering either floor is the defanging move this repository
  has already named.
- A non-vacuity assertion in `ConfirmationEvidenceInReportsTests` proves the exclusion is scoped,
  not blanket: a synthetic text whose claim phrasing sits inside a `## Probe results` section
  yields no scope, while the identical row placed under a different `## ` heading still yields one
  that fails `has_checkable_evidence`.
- `python3 -m unittest tests.test_report_content_contract tests.test_runtime_execution_contract`
  is green.
- A revert probe is run by the integrator, not the author: restore the pre-fix
  `confirmation_claim_scopes` and record the reddened set difference for the new non-vacuity test.

#### Pattern to copy

`PROBE_RESULTS_HEADING` and `probe_table` in `tests/test_runtime_execution_contract.py` (:669,
:1134) already derive the section span exactly as needed — scan from
`lines.index(PROBE_RESULTS_HEADING)` to the next `## ` line. Import them rather than writing a
second parser; `tests/test_lightweight_contract.py` already imports from
`tests.test_finding_guard`, `tests.test_skill_behaviour` and `tests.test_version_consistency`, so
cross-test-module import is this repository's …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys,pathlib' 'sys.path.insert(0,".")' 'from tests.test_report_content_contract import confirmation_claim_scopes as f' 'from tests.test_runtime_execution_contract import PROBE_RESULTS_HEADING as H' 't=pathlib.Path("docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md").read_text(encoding="utf-8")' 'L=t.splitlines()' 'i=L.index(H)' 'e=next((j for j in range(i+1,len(L)) if L[j].startswith("## ")),len(L))' 'sec=set(L[i+1:e])' 's=f(t)' 'print("scopes:",len(s),"of which probe rows:",sum(1 for x in s if x.splitlines()[0] in sec))')"
```

Measured 2026-08-19 on `0b746e5`: `scopes: 1 of which probe rows: 1`

#### Risks measured during planning

- Measured and safe, but only just: `test_the_pre_rule_corpus_is_excluded_and_would_have_failed`
  asserts `would_fail_scopes >= 4` and the live value is exactly 4. I measured that 0 of those 4
  failing pre-rule scopes sit inside a `## Probe results` section, so this specific exclusion
  leaves it at 4 — any broader exclusion (e.g. skipping …
- `test_every_post_rule_confirmation_claim_carries_checkable_evidence` also asserts
  `scopes_checked >= 1`. The exclusion drops it 6 → 2, which clears the floor — but a blanket
  exclusion of all table rows would take it to 0 and the guard would be running on air while
  printing OK.
- `len(post)` is computed from a whole-text `CONFIRMATION_CLAIM.search`, not from the scoping
  function, so the exclusion does not move it (stays 4). Do not 'fix' that path too — it is the
  vocabulary sweep, not the scope sweep.

---

### IMPL-20: Reproduces exactly as written — the finding's own in-memory observable returns `fenced …

**Source:** `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md#IV-01`
**Workstream:** F
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_report_content_contract.py`

#### Context

Reproduces exactly as written — the finding's own in-memory observable returns `fenced rows: 1 /
commented rows: 1`. `declared_finding_rows` (tests/test_report_content_contract.py:421-442) reads
`text.splitlines()` raw, so a `## Findings` row inside a fenced code block or an HTML comment
still declares identity, while `references/finding_guard.py` answers the same question through
`_reader_visible` (:392) + `_drop_quoted` (:429), exposed as the one content-taking entry point
`_visible_lines` (:439). Two readers disagree about what a report declares — the exact class
CLAUDE.md names. I measured the blast radius the finding could not: switching
`declared_finding_rows` to consume `GUARD._visible_lines(text)` produces ZERO divergences across
all 620 tracked `docs/` Markdown reports, for every `^| <ID> |` finding id each one declares, and
all four real waiver lookups (the `TIER_ROW_EXCEPTIONS` OP-02 and the three
`TIER_FIELD_EXCEPTIONS` / `CURRENT_IMMUTABLE_FIELD_FINDING` OP-01s) still resolve to exactly one
row each. One correction to the finding's text: it says 'tests/ already imports that module' —
true of `tests/test_lightweight_contract.py` and `tests/test_finding_guard.py`, but
`tests/test_report_content_contract.py` imports only from `tests.contract_support` and does NOT
currently load the guard, so the card must add the import.

#### Definition of done

- `tests/test_report_content_contract.py` gains `from tests.support import load_guard` and a
  module-level `GUARD = load_guard("...")` bound to a name unique to this module, copying
  `tests/test_lightweight_contract.py:41,46`.
- `declared_finding_rows` derives its line list from `GUARD._visible_lines(text)` — the single
  content-taking entry point that already composes `_reader_visible` and `_drop_quoted`. No second
  comment/fence/strikethrough stripper is added at the call site, and no already-split line list
  is passed to the guard (the guard owns the split; `_visible_lines` takes the document).
- The observable's both numbers read `0`: a row line for `OP-01` whose only occurrence is inside a
  fenced block within `## Findings` returns no rows, and so does one inside an HTML comment.
- The two-sided `exactly one` assertion in `assert_finding_identified_uniquely` is unchanged —
  neither the non-blank check nor the exactly-one-row check is relaxed.
- New assertions land on `WaiverFindingReferenceShapeTests` and build their fixtures in memory the
  way the finding's own reader does: one fenced case, one HTML-comment case, and one plain-visible
  control that must still return exactly one row so the change cannot pass by returning zero for
  everything.
- All four real waivers still resolve: `python3 -m unittest tests.test_report_content_contract` is
  green, and specifically `NamedModelInReportsTests` (which reads `TIER_ROW_EXCEPTIONS` and
  `TIER_FIELD_EXCEPTIONS`) does not report an UNMATCHED waiver.
- `python3 -m unittest tests.test_finding_guard tests.test_lightweight_contract
  tests.test_skill_behaviour` is green — the guard module is now imported from a third test module
  and `load_guard` gives each caller its own module instance.

#### Pattern to copy

`references/finding_guard.py:1317-1329` — `raw, lines, quoted = _reader_visible(content)` followed
by `lines = _drop_quoted(lines, quoted)` before every identity parser runs — reached from a test
through the already-provided `GUARD._visible_lines(content)` (references/finding_guard.py:439),
exactly as `tests/test_lightweight_contract.py:594` and `:1505` already do. The import shape is
`tests/test_lightweight_contract.py:41` + `:46`. The new-assertion shape is …

#### Reading at guide time

```bash
python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import declared_finding_rows as D;P=chr(124);F=chr(96)*3;R=P+' OP-01 '+P+' x '+P;N=chr(10);fenced='## Findings'+N+N+F+'markdown'+N+R+N+F+N+N+'## Handoff'+N;O=chr(60)+'!--';Z='--'+chr(62);hidden='## Findings'+N+N+O+N+R+N+Z+N+N+'## Handoff'+N;print('fenced rows:',len(D(fenced,'OP-01')),'/ commented rows:',len(D(hidden,'OP-01')))"
```

Measured 2026-08-19 on `0b746e5`: `fenced rows: 1 / commented rows: 1`

#### Risks measured during planning

- MEASURED-SAFE: I swept all 620 tracked `docs/` Markdown reports, comparing the current raw
  reader against a `_visible_lines`-backed one for every `^| <ID> |` finding id each report
  declares. Divergent (report, id) pairs: 0. The three real waiver findings each resolve to
  exactly one row under both readers. So this change cannot redden …
- MEASURED: `_visible_lines` DROPS quoted lines rather than blanking them, so the returned list is
  shorter than `text.splitlines()`. `declared_finding_rows` is index-safe because it computes its
  `start`/`end` from the same filtered list — but any future edit that mixes an index from the raw
  text with this list would be silently wrong. Keep …
- MEASURED: `tests/test_report_content_contract.py` does not currently import the guard at all —
  it imports `ROOT`, `active_instruction_markdown`, `contains_vendor_model`, `markdown_blocks`,
  `section_body`, `tracked_markdown_records` from `tests.contract_support`. The finding's claim
  that the module is already available here is wrong; …

---

### IMPL-21: Unchanged at HEAD

**Source:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-04`
**Workstream:** G
**Reasoning tier:** economy
**Complexity:** S
**Files:** `tests/test_goal_loop_contract.py`

#### Context

Unchanged at HEAD. `GoalConditionLengthContractTests` in tests/test_goal_loop_contract.py measures
only the published condition-string template from `references/goal-loop.md`, filled with
worst-case substitutions derived from tracked goal-docs. The artifact class that actually overran
— an *emitted* condition string — is measured by nothing: the single `goal-condition` hit in
tests/ is a `<goal-condition>` placeholder substitution in
tests/test_review_cycle_change_brief_contract.py, not a guard. There is exactly one tracked
emitted artifact, `docs/impl-guides/review-cycle-delivery-20260806-1542-goal-condition.txt`, at
3625 characters against `GOAL_CONDITION_CHAR_BOUND = 4000` (91%). Note for the card author: the
recommendation's phrase "derived from `tracked_markdown_records()`'s sibling listing" cannot be
taken literally — that helper lists `*.md` only, so the new subject set needs its own `git
ls-files -z` call in the same shape.

#### Definition of done

- A module-level helper in tests/test_goal_loop_contract.py derives the tracked emitted
  goal-condition artifacts by `git ls-files -z` against a compiled path pattern, returns `None`
  with no Git work tree, and carries a docstring saying why the set is derived and not a filename
  list — the `_tracked_goal_docs` shape.
- A test in `GoalConditionLengthContractTests` asserts every artifact in that derived set is under
  `GOAL_CONDITION_CHAR_BOUND` characters, and its failure message names the offending path and its
  measured character count.
- The subject set is asserted non-empty (or skipped explicitly), so a pattern that quietly stops
  matching fails rather than passing on nothing; the assertion is over the derived set, never a
  hardcoded count of artifacts.
- A control case in the same class proves the new assertion can fail, built entirely in memory
  from a padded copy — no committed artifact under `docs/` is read-modified.
- `test_the_char_bound_has_exactly_one_home` stays green: no second literal for the bound is
  introduced anywhere outside `tests/`, `docs/` and `CHANGELOG.md`.
- `python3 -m unittest tests.test_goal_loop_contract` is green, and the card's observable now
  lists `tests/test_goal_loop_contract.py` under `tests naming the class`.
- A revert probe deleting the new assertion is specified and run, and its reddened set is
  recorded.

#### Pattern to copy

`_tracked_goal_docs()` in tests/test_goal_loop_contract.py — a module-level derived subject set
(`git ls-files` via `tracked_markdown_records()`, filtered by a compiled path pattern) returning
`None` when there is no Git work tree so the caller can `skipTest`, with a docstring stating why
it is derived rather than listed. Its control-case sibling is
`GoalConditionLengthContractTests.test_a_bloated_filled_template_is_caught`, which pads a copy
held in a local variable and …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import pathlib,subprocess' 'r=subprocess.run(["git","ls-files","-z","--","docs/impl-guides/*-goal-condition.txt"],capture_output=True,text=True)' 'ps=[x for x in r.stdout.split(chr(0)) if x]' 'print("emitted artifacts:",len(ps),"longest chars:",max((len(pathlib.Path(p).read_text(encoding="utf-8")) for p in ps),default=0))' 'g=subprocess.run(["grep","-rl","--include=*.py","goal-condition","tests/"],capture_output=True,text=True)' 'print("tests naming the class:",sorted(g.stdout.split()))')"
```

Measured 2026-08-19 on `0b746e5`: `emitted artifacts: 1 longest chars: 3625 tests naming the
class: ['tests/test_review_cycle_change_brief_contract.py']`

#### Risks measured during planning

- Measured: the one committed artifact is 3625 of 4000 characters, so the new sweep is green on
  today's corpus the moment it lands. Without the in-memory control case it is this repository's
  recorded guard-defect shape 2 — a sweep that only ever sees already-clean subjects.
- Measured: `tracked_markdown_records()` runs `git ls-files -z -- '*.md'`, so it cannot supply a
  `.txt` subject set. Bolting the new class onto it either finds nothing (silent pass) or forces
  widening a helper five other modules depend on.
- Measured: the derived set has exactly one member today. A floor written as a literal
  (`assertGreater(len(paths), 0)` is fine; `assertEqual(len(paths), 1)` is not) becomes a
  regression the next emitted condition trips for the wrong reason.

---

### IMPL-22: Reproduces

**Source:** `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-03`
**Workstream:** H
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/node_runtime.py`, `tests/test_node_runtime_contract.py`

#### Context

Reproduces. `resolve_node_22` raises `unittest.SkipTest("NODE_RUNTIME_WRONG_MAJOR: …")` when
`node` is present with the wrong major, and its own docstring still names the mitigation that does
not exist: "The CI pin this card also adds is what keeps the skip from being silent." CI has
created no job since 2026-08-07. Measured on this host (ambient `node` v26.0.0): `python3 -m
unittest tests.test_design_prototype_product_contract` prints `Ran 0 tests … OK (skipped=1)` — a
class-level `setUpClass` skip hides 5 tests, which run and pass under `/usr/local/opt/node@22/bin`
(`Ran 5 tests … OK`). `tests.test_prototype_delivery_handoff_contract` skips 1 of 16 on ambient
Node and runs 21-with-product on Node 22.

#### Definition of done

- `resolve_node_22` raises `AssertionError` naming `NODE_RUNTIME_WRONG_MAJOR` and the resolved
  major when `node` is present with a major other than `REQUIRED_NODE_MAJOR`; the
  `NODE_RUNTIME_ABSENT` branch still raises `unittest.SkipTest`, because an absent `node` is the
  legitimate off-platform case.
- The module and function docstrings no longer name the CI pin as the mitigation, and no longer
  say the resolver "skips — never fails".
- `ResolveNode22Tests.test_skips_off_major_22_naming_the_resolved_major` is rewritten to assert
  the failure (name it for what it now checks) and keeps asserting both the named code and the
  resolved major appear in the message.
- `ResolveNode22Tests.test_a_real_node_on_path_resolves_or_skips_but_never_raises_outright` is
  rewritten to admit the third documented outcome, so the un-injected live-tree path still reaches
  exactly one of the named outcomes and never an unrelated exception.
- `ResolveNode22Tests.test_skips_when_node_is_absent` and `WorkflowNodePinTests` are unchanged and
  green — the absent branch and the workflow pin are not this card's subject.
- `PATH=/usr/local/opt/node@22/bin:$PATH python3 -m unittest tests.test_node_runtime_contract
  tests.test_design_prototype_product_contract tests.test_prototype_delivery_handoff_contract` is
  green with 0 skips in the product module.
- The same command on ambient `node` v26 fails loudly naming `NODE_RUNTIME_WRONG_MAJOR` instead of
  printing `OK (skipped=1)`.
- The implementation report states, as a deliberate consequence, that the documented gate block's
  first command is now host-dependent: `python3 -m coverage run --branch -m unittest discover -s
  tests -t .` fails on any host without Node 22 on PATH.

#### Pattern to copy

Keep the module's own two-named-code shape (`NODE_RUNTIME_ABSENT` / `NODE_RUNTIME_WRONG_MAJOR`)
and change only which exception the second raises. `raise AssertionError(...)` from a module-level
helper is this repository's established precondition-failure shape —
`tests/test_binding_behaviour_claim_contract.py:127,144,197`,
`tests/test_goal_loop_contract.py:238,569,677,705`,
`tests/test_prototype_refresh_workflow_contract.py:152,202` all do exactly that. Do not introduce
a …

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import sys,unittest' 'sys.path.insert(0,".")' 'from tests.node_runtime import resolve_node_22' 'try:' '    resolve_node_22(version_output="v26.0.0", node_path="/usr/bin/node")' '    print("present wrong major -> returned")' 'except unittest.SkipTest as s:' '    print("present wrong major -> SkipTest", str(s).split(":")[0])' 'except AssertionError as e:' '    print("present wrong major -> AssertionError", str(e).split(":")[0])')"
```

Measured 2026-08-19 on `0b746e5`: `present wrong major -> SkipTest NODE_RUNTIME_WRONG_MAJOR`

#### Risks measured during planning

- The intended behaviour change turns this host's currently-green suite red: ambient `node` here
  is v26.0.0, so after the fix `python3 -m unittest discover -s tests -t .` — the first command of
  the documented gate block, mirrored byte-identically in CLAUDE.md, AGENTS.md, README.md and
  `.github/workflows/tests.yml` — fails unless …
- If the card decides to add a Node-22 precondition comment beside the Python discover line, it
  touches the bash fence — and `test_every_documented_gate_block_copy_is_identical` requires the
  three doc copies byte-identical while `test_ci_runs_the_coverage_commands_the_docs_publish` ties
  the workflow to them. That is a four-file edit, not a …
- Two existing tests encode the old semantics by name and by assertion
  (`test_skips_off_major_22_naming_the_resolved_major`,
  `test_a_real_node_on_path_resolves_or_skips_but_never_raises_outright`). Changing the resolver
  without rewriting both leaves the suite red for the right reason but with a misleading test name
  — verified by reading …

---
### IMPL-23: State what an observable may not be, where the thirteen authors read it

**Source:** `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md#OP-01`
**Workstream:** I
**Reasoning tier:** high
**Complexity:** M
**Files:** `references/review-lifecycle.md`, `tests/test_lightweight_contract.py`

#### Context

Four rules about what an observable may not be — an absolute line range, one spelling of a call, a
whole-graph count, a literal `|` — are stated in `CLAUDE.md` gotchas or nowhere at all, while
**thirteen skills author a `## Expected effects` table and none of them states any of the four**.
Each rule exists because a measured failure produced it, and each is currently re-derived per
dispatch by whoever orchestrates. Three of the four were violated in this cycle's own artifacts
before being caught downstream.

`CLAUDE.md` is repository memory, not skill instruction: it reaches a session that reads it, not a
skill that is invoked. `references/review-lifecycle.md` already owns the expected-effect contract and
is read on the mandatory path of fifteen skills, including all thirteen authors.

#### The byte constraint, and a correction to the source report

**The source report names the wrong binding family, and this card must not inherit that error.** It
says `review` is the tightest family the file reaches, at 3,337 B — taken from `CLAUDE.md`'s own
gotcha rather than re-measured. Measured empirically instead, by appending 102 B to
`references/review-lifecycle.md` and re-running `invocation_bytes()` on every family maximum:

| Skill | before | after | delta |
|---|---|---|---|
| `extended-code-review` (`review`, ceiling 70,000) | 66,663 | 66,765 | +102 |
| **`review-cycle` (`delivery`, ceiling 96,000)** | **95,966** | **96,068** | **+102 — over** |
| `vault-review` (`memory`, ceiling 66,000) | 65,372 | 65,474 | +102 |
| `conversion-review` (`experience`, ceiling 130,000) | 118,078 | 118,180 | +102 |
| `design-prototype` (`design`) | 50,993 | 50,993 | 0 |

**The binding family is `delivery`, with 34 B of headroom** — not `review` with 3,337 B. A 102 B
addition already breaches it. `CLAUDE.md`'s gotcha about sizing additions to this file is itself
stale, which is the same failure it exists to warn about, one level up.

#### Definition of done

- `references/review-lifecycle.md` states the four prohibitions, each with the one-clause reason a
  reader needs to apply it: a line range because the round's own edits move the code and the reader
  returns a stale-but-identical value; a spelling because the behaviour is the subject; a whole-graph
  count because it moves with unrelated work; a literal `|` because the parser splits on bare pipes.
- **Paid for by a trim, measured against `delivery`.** Re-run the empirical probe above before and
  after — append nothing, measure `invocation_bytes('review-cycle')`, and require it to stay under
  96,000. Do not record a new ceiling; this cycle has taken the trim over a re-floor four times.
- The addition states what an observable may **not** be. It must not restate the expected-effect
  contract the file already owns, and it must not become a list of accepted shapes — a stale list of
  accepted forms silently downgrades work, which is why `references/runtime-execution.md`
  deliberately carries no list of effort values.
- A contract test asserts that every skill authoring `## Expected effects` reaches the four rules on
  its mandatory path. Derive both sets — the authors and the reachability — never a literal count.
- A revert probe: remove one prohibition and confirm the test names which one is missing.
- `python3 -m unittest tests.test_lightweight_contract tests.test_skill_behaviour` green and
  `python3 tools/skill_payload_budget.py` rc 0.

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import pathlib,sys;sys.path.insert(0,".")' 'from tests.test_skill_behaviour import skill_texts, invocation_bytes' 'a=sorted(s for s,x in skill_texts().items() if "## Expected effects" in x)' 'lc=pathlib.Path("references/review-lifecycle.md").read_text(encoding="utf-8")' 'print("authors:", len(a), "rules stated:", sum(1 for v in ("line range","spelling","open findings:","&#124;") if v in lc), "delivery headroom:", 96000-invocation_bytes("review-cycle"))')"
```

Measured 2026-08-19 on `0b746e5`: `authors: 13 rules stated: 0 delivery headroom: 34`

---

### IMPL-24: Say that a triage verdict is a measurement with a timestamp

**Source:** `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md#OP-02`
**Workstream:** I
**Reasoning tier:** standard
**Complexity:** S
**Files:** `review-cycle/SKILL.md`

#### Context

Nothing in the toolkit states that a triage or verification verdict is a measurement with a
timestamp rather than a durable fact. This cycle measured **66% decay in one backlog over two weeks
and 29% in another**, and the round-6 dispatch had to say so by hand — *"a triage verdict is a
measurement, not a fact, and it is a few hours old"* — because the skill that owns triage says
nothing about re-confirming before carding.

#### Definition of done

- `review-cycle/SKILL.md` states, in one sentence on its triage path, that a verdict carries the
  moment it was measured and must be re-confirmed before a card is written from it, with the two
  measured decay figures as the reason.
- **`review-cycle/SKILL.md` is 29,947 B against a 30,000 B target — 53 B — and is the `delivery`
  family maximum at 95,966 B against 96,000.** Both constraints bind at once, and `IMPL-23` in the
  same workstream also spends `delivery` headroom. Order them: land `IMPL-23`'s trim first, measure,
  then size this sentence against what is left. If neither fits, say so rather than recording a
  ceiling.
- A test asserts the statement is present and reachable, derived rather than pinned to a phrase.
- A revert probe.
- `python3 -m unittest tests.test_skill_behaviour` green, `python3 tools/skill_payload_budget.py` rc 0.

#### Reading at guide time

```bash
python3 -c "import pathlib;t=pathlib.Path('review-cycle/SKILL.md').read_text(encoding='utf-8');print('says a verdict is a timestamped measurement:', any(p in t for p in ('verdict is a measurement','re-confirm','decays','a measurement, not a fact')), 'file bytes:', len(t.encode()))"
```

Measured 2026-08-19 on `0b746e5`: `says a verdict is a timestamped measurement: False file bytes: 29947`

---

## Execution plan

Nine workstreams, one guide execution wave, each workstream one sequential agent.

| Agent | Cards | Tier | Files |
|---|---|---|---|
| A | IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05 | standard | `tests/contract_support.py`, `tests/test_lightweight_contract.py` |
| B | IMPL-06, IMPL-07, IMPL-08, IMPL-09 | high | `references/finding_guard.py`, `tests/test_finding_guard.py`, `tests/test_foreign_repo_gate.py` |
| C | IMPL-10, IMPL-11, IMPL-12, IMPL-13 | high | `AGENTS.md`, `design-prototype/SKILL.md`, `design-prototype/templates/prototype-refresh.yml`, `references/vault-review-areas-01-06.md`, `references/vault-review-areas-07-10.md`, `references/vault-review-areas-11-13.md` … |
| D | IMPL-14, IMPL-15, IMPL-16 | standard | `CLAUDE.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py` |
| E | IMPL-17, IMPL-18 | high | `tests/test_probe_runner.py`, `tools/probe_runner.py` |
| F | IMPL-19, IMPL-20 | standard | `tests/test_report_content_contract.py` |
| G | IMPL-21 | economy | `tests/test_goal_loop_contract.py` |
| H | IMPL-22 | standard | `tests/node_runtime.py`, `tests/test_node_runtime_contract.py` |
| I | IMPL-23, IMPL-24 | high | `references/review-lifecycle.md`, `review-cycle/SKILL.md`, `tests/test_lightweight_contract.py` |

**Workstream I is ordered internally and byte-bound.** `IMPL-23` and `IMPL-24` both spend the same
34 B of `delivery` headroom, and `review-cycle/SKILL.md` additionally has 53 B against its own 30,000 B
target. Land `IMPL-23`'s trim first, re-measure, then size `IMPL-24` against what is left. If neither
fits, report it — this cycle has taken the trim over a re-floor four times and a fifth is preferred to
a ceiling.

Integration runs both documented gate blocks whole over the merged tree, Node 22 first on `PATH` for
both. The staged re-run of the round's report uses the **derived** subject set — the modules that read
`tracked_markdown_records()` — not the whole suite, which is `IMPL-14`'s own subject.

## Gates this guide raises

| # | Gate | Question for the operator |
|---|---|---|
| 1 | decision | `…-verify-report-20260805-0117.md#IV-01` needs a `rejected` row, not the `discharged` its own recommendation names — the guard refuses `discharged` for a finding no active guide plans. Confirm the rejection. |
| 2 | scope | `docs/audits/code-review-report-v13.md#CR-05` (CI creates no job) is carded as `IMPL-16`. Its diagnosis is complete but its fix needs `gh auth refresh -h github.com -s user` and an Actions billing decision, neither of which a card can make. |

## Handoff
- Source: `docs/audits/operator-decisions-20260819-0940-delivery-chain-backlog.md`, `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md`, `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md`
- Scope: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-07`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-09`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-17`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-02`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-03`, `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-02`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-04`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-12`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-15`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-03`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-11`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-14`, `docs/audits/code-review-report-v13.md#CR-05`, `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-01`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md#IV-01`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06`, `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04`, `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-06`, `docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md#IV-01`, `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-04`, `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-03`, `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md#OP-01`, `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md#OP-02`
- State: `planned`
- Evidence: `0b746e5`; all 23 researched refs re-confirmed `still_live: true` against HEAD; the partition derived as connected components of the card↔file graph; the `delivery` headroom of 34 B measured empirically by a 102 B append and restore
- Next: `/start-impl docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md`
