# Implementation Guide — the probe row must be re-runnable, and the waiver must name a finding

**Toolkit version:** 9.0.0
**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
**Generated:** 2026-08-19 05:28:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope

Two cards, both from the round-2 verification. Both name `holistic`, so neither is a target IV and
neither blocks the same-guide repair of `IMPL-01` and `IMPL-04` that runs beside this guide.

The short name is deliberate: the previous chain had reached 118 characters and the repository's own
gotcha warns that long chained report names exhaust filesystem component limits.

`IV-02` is 💡 low, below this cycle's `medium` floor. It is carded anyway, for one reason: it is the
**third** instance of a class this repository has already paid for twice — a waiver field left
unconstrained so that an empty value satisfies the check. The first was `"row": ""` satisfying
`startswith` for every row. Closing the class once in a shared helper costs less than meeting it a
fourth time.

---

### IMPL-01: Make the probe row's Command and Reddened cells re-runnable by a third party

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — probe-row contract
**Reasoning tier:** high
**Complexity:** M
**Files:** `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

The first `## Probe results` table the previous round made mandatory carries, at its first use, a row
a third party re-running contradicts. `PROBE-A3` records two reddened tests and the verdict `match`.
Re-executed under the mandated `run-probes` CLI with that exact payload the measured set is **three** —
`test_the_node_vocabulary_reaches_only_a_node_test_row` also reddens, necessarily, because its first
sub-case expects zero offenders and a raised `NODE_TITLE_MIN_WORDS` makes the Node row an offender —
and the runner returns `mismatch`.

The orchestrator then re-executed it a third time and measured **four**, because two verification
reports were staged and became subjects of
`test_a_probe_table_written_since_head_carries_the_documented_columns`. Three parties, three
different sets, one payload.

Two distinct defects sit under that, and the card must close both:

1. **Every `Command` cell in that table names the inner test command** (`python3 -m unittest …`)
   rather than the mandated `run-probes` invocation the template's own worked row shows. That is how a
   hand-derived set got into a table whose whole purpose is that a third party can re-run it.
2. **A probe whose command reads staged artifacts has a reddened set that moves with the index.**
   `test_a_probe_table_written_since_head_carries_the_documented_columns` reads reports added since
   HEAD or untracked, so the same payload reddens a different set depending on what else is staged.
   A row that does not state the tree state it was measured in cannot reproduce anywhere.

#### Definition of done

- `start-impl/SKILL.md`'s `## Probe results` section states, in the shape `impl-verify/SKILL.md`
  already uses for its own probe section ("Use the sole command above, never a hand-written driver"),
  that the `Command` cell is the mandated `run-probes` invocation and the
  `Reddened (set difference)` cell is that runner's own measured output — never the spec's
  `predicted_reddened_tests`.
- The same section states that a probe whose command's result depends on the index must record the
  tree state it was measured in, and says why in one clause. Derive the wording from the measured
  case above rather than inventing a general rule.
- Both are pinned by new assertions in `ProbeResultsReportTests`
  (`tests/test_runtime_execution_contract.py:2881`), which already owns the templates' probe
  vocabulary. Assert the invariant over a derived subject set, never a literal count.
- The two skills' probe sections stay consistent with each other; if `impl-verify/SKILL.md` needs the
  matching sentence, it is **not** in this card's file list — report it rather than editing it.
- A revert probe. Its own `Command` cell must be the mandated `run-probes` invocation, and its
  `Reddened` cell the runner's measured output — this card is the one that cannot afford to break its
  own rule.
- `python3 -m unittest tests.test_runtime_execution_contract` green, and
  `python3 tools/skill_payload_budget.py` rc 0 with the `start-impl` addition measured.

#### Byte budget, measured before the card was written

`start-impl/SKILL.md` is 29,859 B against the 30,000 B payload target — **141 B of headroom** — and
its invocation weighs 92,392 B against the `delivery` family ceiling of 96,000 B, which
`review-cycle` holds at 95,973 B. So the family is not the constraint; the per-file target is. If the
addition does not fit in 141 B, the fixture's `on_failure` ranks "move detail off the mandatory path"
above "record a new ceiling" — trim before asking.

#### Reading at guide time

```bash
python3 -c "$(printf '%s\n' 'import pathlib' 't=pathlib.Path("start-impl/SKILL.md").read_text(encoding="utf-8")' 'sec=t.rsplit(chr(10)+"## Probe results",1)[1].split(chr(10)+"## ",1)[0]' 'print("names run-probes as the Command:", "run-probes" in sec)' 'print("forbids a predicted set in the Reddened cell:", "predicted" in sec.lower())' 'print("mentions the index or tree state:", any(w in sec.lower() for w in ("staged","index","tree state")))')"
```

Measured 2026-08-19 on `dcc014d`: `names run-probes as the Command: True` /
`forbids a predicted set in the Reddened cell: False` /
`mentions the index or tree state: False`

The `rsplit` is load-bearing and was found by measuring: `start-impl/SKILL.md` names
`## Probe results` twice, once in Step 4's managed-probe prose and once as the template's own
section. A `split` reads the prose and answers a different question — it returned
`names run-probes: False` and `mentions the index or tree state: True`, both wrong for the section
this card edits.

---

### IMPL-02: Make a waiver name a finding, in the one place three guards share

**Source:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** B — waiver shape
**Reasoning tier:** standard
**Complexity:** S
**Files:** `tests/test_report_content_contract.py`

#### Context

`ProbeResultsTableInImplementationReportsTests`, `GoalTupleLabelsInImplementationReportsTests` and
`NamedModelInReportsTests` all end their waiver loop with
`finding_path, _, finding_id = waiver["finding"].partition("#")` followed by
`assertIn(finding_id, source.read_text(...))`. A `finding` value carrying **no `#` at all** yields
`finding_id == ""`, and `"" in text` is `True` for every file. So a waiver may name a report file and
no finding, and pass all three guards.

Measured: with a synthetic post-rule violator and `"finding": "docs/audits/code-review-report-v11.md"`
the waiver test is green, while `"…#CR-999"` is correctly rejected.

This is the recorded "leave a waiver prefix unconstrained" class, one field over from where it was
closed before. It is latent — all three maps are empty — and inherited rather than introduced by the
previous round. It is carded because it is the third instance, not because it is biting.

#### Definition of done

- `finding_id` is asserted non-blank beside the existing `finding_path` existence check.
- The check lives in **one place all three loops call**, not in three copies — extract the waiver
  shape check into a helper. The whole point of the card is that the next copy of this guard inherits
  the fix rather than the gap.
- A test asserts the helper rejects a `finding` with no `#`, and accepts a well-formed one, each
  under its own `subTest`.
- The three existing waiver maps stay empty and stay self-invalidating; this card adds a constraint,
  it does not add an exception.
- A revert probe: drop the non-blank assertion and confirm the new test reddens. Its `Command` cell
  is the mandated `run-probes` invocation.
- `python3 -m unittest tests.test_report_content_contract` green.

#### Reading at guide time

```bash
python3 -c "import pathlib;t=pathlib.Path('tests/test_report_content_contract.py').read_text(encoding='utf-8');print('waiver loops that partition on #:', t.count('partition(\"#\")'), '| a shared waiver-shape helper exists:', 'def assert_waiver_shape' in t or 'def waiver_shape' in t)"
```

Measured 2026-08-19 on `dcc014d`: `waiver loops that partition on #: 4 | a shared waiver-shape helper exists: False`

---

## Execution plan

Two workstreams. **`IMPL-01` shares `tests/test_runtime_execution_contract.py` with the same-guide
repair of `…-0314.md#IMPL-01`, which runs in the same wave**, so both are given to one sequential
agent, repair first. That agent produces evidence for two cards on two different guides, and its
workstream report must keep them separable — the orchestrator writes one implementation report per
guide and cannot invent the split.

| Agent | Workstream | Cards | Tier | Files |
|---|---|---|---|---|
| A | probe-row contract | `…-0314.md#IMPL-01` (repair, first), then this guide's `IMPL-01` | high | `tests/test_runtime_execution_contract.py`, `start-impl/SKILL.md` |
| B | waiver shape | this guide's `IMPL-02` | standard | `tests/test_report_content_contract.py` |

`…-0314.md#IMPL-04`'s repair needs no agent. Its code — the corrected 225/71 docstring — is already
right and was independently confirmed by a fifth party. What its DoD required and its report omitted
is the **derivation command**, which the orchestrator records in the repair report.

Integration runs both documented gate blocks whole, Node 22 first on `PATH` for both. The Python
count at this base is 1122; anything lower means the wrong Node was selected.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md#IV-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md#IV-02`
- State: `planned`
- Evidence: `dcc014d`; both readings executed as written — `names run-probes as the Command: True`, `forbids a predicted set in the Reddened cell: False`, `mentions the index or tree state: False`, `waiver loops that partition on #: 4 | a shared waiver-shape helper exists: False`; the first reading was repaired before commit when a `split` on a heading that occurs twice measured the wrong section
- Next: `/start-impl docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md`
