# Implementation guide — v15.4.0 judgment-routing repairs

**Toolkit version:** 15.4.0
**Source:** `docs/audits/latest-changes-review-20261004-0902.md`
**Generated:** 2026-10-04T09:53:28
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

All 25 source findings clear the `low` filter and each becomes a card source; none is proposed for rejection, `landed` or discharge. Every subject was introduced by the ten 15.4.0 commits under review (`c80cca54^..80acfe96`), so no earlier cycle carded or attempted any of them: attempted-cycle count 0 and paperwork-cycle count 0 for every subject, and neither convergence gate fires.

## Operator decisions (2026-10-04, this conversation)

| Decision | Choice | Consequence for the cards |
|---|---|---|
| Byte budgets | On-demand moves plus measured re-floor | SKILL.md files stay at or under the 48,000 B target by moving existing detail to on-demand references (no `TARGET_EXEMPTIONS`); a family ceiling breached by restored mandatory text is re-floored to the measured need by the integration writer, in its own commit before the growth (headroom-rule derivation (a)). Meaning is never trimmed to fit. |
| Version | 15.4.1 | IMPL-14 bumps version.txt, the newest CHANGELOG entry and CLAUDE.md `Current state` together. |
| Top-rung seeded-defect miss (LCR-11) | Operator gate | IMPL-7: a miss at the runtime's top rung stops at an operator gate with the miss evidence. |
| Competing card interpretations (LCR-05) | Restore the operator gate | IMPL-1: every competing interpretation reaches the operator, as before 15.4.0. |

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | LCR-05, LCR-10, LCR-20 | start-impl orchestrator rules, judgment-routing relay, runtime-execution delegation baseline; Agent 1 | LCR-05/10/20 readings flip; operator-gate reader rejects a conditioned gate | Orchestrator |
| IMPL-2 | LCR-04 | nine skill declarations + review-areas floor text read by every review/delivery invocation; Agent 1 | LCR-04 reading prints two empty lists | Orchestrator |
| IMPL-3 | LCR-17 | impl-guide/start-impl/review-cycle `invocation_files()`; Agent 1 | LCR-17 reading prints True for all three skills | Orchestrator (context re-record and re-floor) |
| IMPL-4 | LCR-06 | review-cycle change entry → operator-brief declaration; Agent 1 | LCR-06 reading prints True for the paragraph and operator-brief | Orchestrator |
| IMPL-5 | LCR-25 | hooks/pre-commit and lifecycle_gate_dispatch --commit-index on a staged version bump; Agent 2 | disagreeing copies refused at both entry points | Orchestrator |
| IMPL-6 | LCR-18, LCR-19, LCR-21 | coordination row, whole-tree gate clause, rung command in runtime-execution/judgment-routing; Agent 3 | LCR-18/19/21 readings flip; IndependentJudgmentRouteTests unchanged | Orchestrator |
| IMPL-7 | LCR-11 | semantic review task-class row, redo-code-review seeded-defect paragraph; Agent 3 | LCR-11 reading names the top-rung operator gate | Orchestrator |
| IMPL-8 | LCR-01, LCR-09 | preflight_launch → _admit_judgment_pair → resolve_judgment_route; protected_codex.protected_pair; Agent 3 | LCR-01 and LCR-09 readings flip; Codex Astra unchanged | Orchestrator |
| IMPL-9 | LCR-02 | protected_runtime_record.py --preflight CLI → preflight_launch; Agent 3 | LCR-02 reading has no Traceback; blocked JSON exit 0 | Orchestrator |
| IMPL-10 | LCR-03 | produce_record for new admissions; CLAUDE.md conventions bullet; Agent 3 | LCR-03 reading prints refused | Orchestrator |
| IMPL-11 | LCR-16, LCR-23, LCR-24, LCR-08 | shared judgment-pair helper used by preflight, terminal_owner collect and protected_codex; Agent 3 | LCR-16/23/24/08 readings flip | Orchestrator |
| IMPL-12 | LCR-07, LCR-12, LCR-13, LCR-14 | test modules for the new admission branches and documented inventory; Agent 3 | LCR-07/12/14 mutations redden; LCR-13 reading prints mutant killed | Orchestrator |
| IMPL-13 | LCR-15 | tests/test_runtime_execution_contract.py reader over judgment-routing.md and the three citations; Agent 3 | stub and single-obligation probes redden the reader | Orchestrator |
| IMPL-14 | LCR-22 | CHANGELOG/version.txt/CLAUDE.md Current state; Agent 3 | LCR-22 reading prints [True, True]; version copies agree | Orchestrator |

## Cards

### IMPL-1: Restore the operator gate, verifiable launch criteria and trimmed facts

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-05`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-10`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-20`
**Severity/Priority:** medium (LCR-05), low (LCR-10, LCR-20)
**Workstream:** A — Judgment routing contract prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

Commit `c80cca54` rewrote three start-impl sentences and `df132e84` compressed two runtime-execution paragraphs to fit byte budgets, and each rewrite changed meaning without a decision: competing card interpretations no longer all reach the operator (`start-impl/SKILL.md:188`), the launch rule lost its verifiability condition (`:192`), the writer-evidence warning became a satisfiable-sounding obligation (`:46`), and the delegation sample now reads as three runs. **Operator decision (2026-10-04, this conversation):** restore the operator gate exactly as before 15.4.0 — the planning owner identifies and returns every competing interpretation and the coordinator raises each at the operator gate. `references/worker-execution-protocol.md` already says the orchestrator raises ambiguity at an operator gate; it stays unchanged and becomes consistent again. `start-impl/SKILL.md` has 28 B of headroom to the 48,000 B target, which cannot be re-derived (the formula exceeds the 50,000 B hard cap): per the operator's budget decision, restored meaning is paid for by moving existing start-impl detail to an on-demand reference, never by trimming meaning elsewhere.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-05` — `python3 -c "import sys; from pathlib import Path; t=' '.join(Path(sys.argv[1]).read_text(encoding='utf-8').split()); s=t.index('**Think Before Coding — the orchestrator.**'); p=t[s:t.index('**Goal-Driven Execution — the orchestrator.**', s)]; print('unresolved choices reach an operator gate' in p)" start-impl/SKILL.md` — proxy: exact substring 'unresolved choices reach an operator gate' inside the whitespace-collapsed orchestrator Think Before Coding paragraph; negative control: start-impl/SKILL.md at a6da29e5 (git show a6da29e5:start-impl/SKILL.md saved to a scratch file, passed as argv[1]) → False

Value at emission: True

`docs/audits/latest-changes-review-20261004-0902.md#LCR-10` — `python3 -c "import sys; from pathlib import Path; t=' '.join(Path(sys.argv[1]).read_text(encoding='utf-8').split()); s=t.index('**Goal-Driven Execution — the orchestrator.**'); p=t[s:t.index('bias toward caution', s)]; print('verif' in p.lower())" start-impl/SKILL.md` — proxy: case-insensitive substring 'verif' inside the whitespace-collapsed orchestrator Goal-Driven Execution paragraph; negative control: start-impl/SKILL.md at a6da29e5 (git show a6da29e5:start-impl/SKILL.md saved to a scratch file, passed as argv[1]) → True

Value at emission: False

`docs/audits/latest-changes-review-20261004-0902.md#LCR-20` — `python3 -c "import sys; from pathlib import Path; s=' '.join(Path(sys.argv[1]).read_text(encoding='utf-8').split()); r=' '.join(Path(sys.argv[2]).read_text(encoding='utf-8').split()); print('Orchestrator writes need writer evidence.' in s, 'Three '+chr(96)+'codex exec'+chr(96)+' questions' in r)" start-impl/SKILL.md references/runtime-execution.md` — proxy: two exact substrings in the whitespace-collapsed files; negative control: both files at a6da29e5 (git show a6da29e5:<path> saved to scratch files, passed as argv[1] and argv[2]) → False False

Value at emission: True True

#### What to do

1. In `start-impl/SKILL.md` `**Think Before Coding — the orchestrator.**`, state that the planning owner identifies competing card interpretations and returns all of them, and that every one reaches the operator at an operator gate before the wave launches.
2. In `**Goal-Driven Execution — the orchestrator.**`, keep the planning-owner approval and restore the condition that the orchestrator can verify each criterion (DoD, exact test command, recorded reading); define who the planning owner is when none was launched (the committed guide's cards are the approved criteria; a planning owner is launched only for an unresolved interpretation, whose answer still goes to the operator).
3. Restore the writer-evidence consequence in `## Delegated execution`: orchestrator implementation is not delegation and costs protected admission its writer evidence.
4. Add one sentence to `references/judgment-routing.md`: an owner's operator-gate question returns verbatim to the coordinator, which stops and asks the operator.
5. In `references/runtime-execution.md` `### Delegation cost baseline`, restore the two A/B arms (orchestrating runtime versus delegated execution runtime) and the single-probe wording of the sample (one read-only `codex exec` probe answered three one-line questions; the detour came after the answer).
6. Keep the phrases other readers pin in that paragraph (`**Single sample, not an A/B.**`, 'it satisfies no reading that names a delta').
7. Keep `start-impl/SKILL.md` at or under 48,000 B by moving existing detail (not the restored sentences) into `references/start-impl-on-demand.md`, cited from start-impl under a condition that is true exactly when that detail is needed.
8. Make `test_orchestrator_half_carries_the_operator_gate` (`tests/test_skill_behaviour.py`) refuse a paragraph that conditions or negates the operator gate (e.g. 'unresolved choices reach', 'skip any operator gate').

Follow the pattern in: the pre-15.4.0 wording at `a6da29e5` (`git show a6da29e5:start-impl/SKILL.md`) and the existing on-demand split in `references/impl-guide-areas-01-09.md`.

#### Scope
- Files: `start-impl/SKILL.md`, `references/start-impl-on-demand.md`, `references/judgment-routing.md`, `references/runtime-execution.md`, `tests/test_skill_behaviour.py`
- New files: `references/start-impl-on-demand.md` — the on-demand home for existing start-impl detail moved out to pay for the restored sentences, cited conditionally from start-impl
- Dependencies: none

#### Definition of Done
- [ ] Each source reading, re-executed verbatim from the repository root, moves to its after-fix value: `docs/audits/latest-changes-review-20261004-0902.md#LCR-05` prints `False`, `#LCR-10` prints `True`, `#LCR-20` prints `False False`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and reports `start-impl` at or under 48,000 B; no `TARGET_EXEMPTIONS` entry is added.
- [ ] The tightened operator-gate reader fails on `a6da29e5`'s successor wording ('unresolved choices reach an operator gate') and passes on the restored wording.
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A planning owner that finds a single interpretation launches no operator gate; two or more always reach it — the reader fails on wording that lets an owner pick one of several.
- Moved start-impl detail stays reachable: its new home is cited from start-impl under a condition that is true exactly when that detail is needed (the dangling-citation guard in `tests.test_lightweight_contract` passes).

#### Test scenarios
- **Unit:** `test_orchestrator_half_carries_the_operator_gate` fails when the gate sentence is conditioned ('unresolved choices reach an operator gate') or negated ('skip any operator gate').
- **Integration:** `python3 tools/skill_payload_budget.py` exit 0 with start-impl ≤ 48,000 B while all three LCR readings read their after-fix values.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6, IMPL-8, IMPL-12, IMPL-13, IMPL-14

### IMPL-2: Make every judgment consumer name the independent judgment floor

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-04`
**Severity/Priority:** medium
**Workstream:** A — Judgment routing contract prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

Nine skill declarations still route `final` work only through `## Task-class routing policy`, and six files state the review floor as '`standard/promoted` or stronger', which is Sol on Codex, below the new Astra judgment floor; a Codex session following its skill text may review inline at Sol. The declaration readers in `tests/test_skill_behaviour.py` (`RUNTIME_ACTION_CONSUMERS` and the canonical-citation checks) pin the current wording and move with it. Byte budgets: review family has 4,762 B of floor room, delivery 242 B, and start-impl/review-cycle SKILL.md 28 B / 26 B under the target — per the operator's budget decision, SKILL.md files stay under target (moving detail on demand where needed) and the integration writer re-floors a breached family ceiling.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-04` — `python3 -c 'import glob; B=chr(96); ps=sorted(glob.glob("*/SKILL.md")+glob.glob("references/*.md")); tx={p:open(p,encoding="utf-8").read() for p in ps}; print("declarations without the floor section:", [p for p in ps for para in tx[p].split("\n\n") if para.lstrip().startswith("**Runtime action declaration") and B+"final"+B in para and "Independent judgment routing" not in para]); print("standard/promoted-or-stronger floor text:", [p for p in ps if B+"standard/promoted"+B+" or stronger" in " ".join(tx[p].split())])'` — proxy: a paragraph opening '**Runtime action declaration' that names the backticked word final but lacks the substring 'Independent judgment routing', plus the backticked 'standard/promoted' followed by ' or stronger'; negative control: extended-code-review's declaration paragraph with ' and ## Independent judgment routing.' appended → not matched (False), and 'resolve every semantic agent at the resolved judgment floor through' → not matched (False)

Value at emission: declarations without the floor section: ['extended-code-review/SKILL.md', 'impl-guide/SKILL.md', 'impl-verify/SKILL.md', 'latest-changes-review/SKILL.md', 'learn-project/SKILL.md', 'outcome-review/SKILL.md', 'redo-code-review/SKILL.md', 'start-impl/SKILL.md', 'vault-review/SKILL.md'] ⏎ standard/promoted-or-stronger floor text: ['extended-code-review/SKILL.md', 'latest-changes-review/SKILL.md', 'learn-project/SKILL.md', 'redo-code-review/SKILL.md', 'references/review-areas.md', 'vault-review/SKILL.md']

#### What to do

1. In each declaration the source reading lists (extended-code-review, impl-guide, impl-verify, latest-changes-review, learn-project, outcome-review, redo-code-review, start-impl, vault-review), name `## Independent judgment routing` beside `## Task-class routing policy` for its `final` actions.
2. Replace '`standard/promoted` or stronger' in the six listed files (extended-code-review, latest-changes-review, learn-project, redo-code-review, vault-review SKILL.md and `references/review-areas.md`) with wording that names the resolved judgment floor of `## Independent judgment routing`, and state that an inline or sequential main-session review/synthesis must meet that floor or be delegated.
3. Update the declaration readers in `tests/test_skill_behaviour.py` so they require the judgment section for every consumer declaring a `final` action, rather than only tolerating it.
4. Where a SKILL.md would exceed 48,000 B, move existing detail on demand: impl-guide detail into `references/impl-guide-areas-10-18.md`, start-impl detail into `references/start-impl-on-demand.md`.

Follow the pattern in: the existing canonical policy citation checks around `RUNTIME_ACTION_CONSUMERS` in `tests/test_skill_behaviour.py`.

#### Scope
- Files: `extended-code-review/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `latest-changes-review/SKILL.md`, `learn-project/SKILL.md`, `outcome-review/SKILL.md`, `redo-code-review/SKILL.md`, `start-impl/SKILL.md`, `vault-review/SKILL.md`, `references/review-areas.md`, `tests/test_skill_behaviour.py`, `references/impl-guide-areas-10-18.md`, `references/start-impl-on-demand.md`
- New files: none beyond `references/start-impl-on-demand.md` (IMPL-1)
- Dependencies: none

#### Definition of Done
- [ ] The source reading `docs/audits/latest-changes-review-20261004-0902.md#LCR-04`, re-executed verbatim, prints `declarations without the floor section: []` and `standard/promoted-or-stronger floor text: []`.
- [ ] The declaration reader fails when the judgment-section citation is removed from any one of the nine consumers.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with no SKILL.md over 48,000 B.
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A skill that declares only `advisory`/`evidence-only` actions gains no judgment citation — the reader does not demand one there.
- Replacing the floor phrase changes no route for Claude (Opus 5.5 xhigh before and after); only the Codex floor text moves from Sol to the resolved Astra floor.

#### Test scenarios
- **Unit:** removing `Independent judgment routing` from `impl-verify/SKILL.md`'s declaration makes the declaration reader fail by naming that skill.
- **Integration:** the LCR-04 reading prints two empty lists while the skill payload budget stays green.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7, IMPL-13, IMPL-14

### IMPL-3: Put the judgment handoff contract on the measured path

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-17`
**Severity/Priority:** low
**Workstream:** A — Judgment routing contract prose
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

`references/judgment-routing.md` is cited only from inside runtime-execution.md under a condition that holds on every coordinator and final-action invocation, so `invocation_files()` never measures it for impl-guide, start-impl or review-cycle. The source reading measures exactly that, so this card takes the finding's 'count it' branch: the three skills cite the file unconditionally, and the delivery family's growth (about 3 kB) is re-floored by the integration writer under the operator's 2026-10-04 budget decision. impl-guide, start-impl and review-cycle are 65 B, 28 B and 26 B under the 48,000 B target, so each citation is paid for by an on-demand move, never by trimming meaning.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-17` — `python3 -B -c "import sys; sys.path.insert(0,'.'); from tests.test_skill_behaviour import invocation_files; print([(s, any(p.name == 'judgment-routing.md' for p in invocation_files(s))) for s in ('impl-guide','start-impl','review-cycle')])"`

Value at emission: [('impl-guide', False), ('start-impl', False), ('review-cycle', False)]

#### What to do

1. Cite `references/judgment-routing.md` unconditionally from impl-guide, start-impl and review-cycle SKILL.md, merged into the runtime declaration sentence IMPL-2 edits where possible.
2. Keep each of the three SKILL.md files at or under 48,000 B by moving existing detail on demand (impl-guide → `references/impl-guide-areas-10-18.md`, start-impl → `references/start-impl-on-demand.md`, review-cycle → `references/review-cycle-change-entry.md` where the moved text concerns change entries).
3. Report the delivery family's measured mandatory-path growth in the implementation report for the integration writer's re-floor.

Follow the pattern in: the unconditional `references/runtime-execution.md` citation in each skill's runtime declaration.

#### Scope
- Files: `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `references/impl-guide-areas-10-18.md`, `references/start-impl-on-demand.md`, `references/review-cycle-change-entry.md`, `tests/test_skill_behaviour.py`
- New files: none beyond `references/start-impl-on-demand.md` (IMPL-1)
- Dependencies: none

#### Definition of Done
- [ ] The source reading `docs/audits/latest-changes-review-20261004-0902.md#LCR-17`, re-executed verbatim, prints `[('impl-guide', True), ('start-impl', True), ('review-cycle', True)]`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with impl-guide, start-impl and review-cycle at or under 48,000 B.
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A moved block stays reachable: its new home is cited under a condition that is true exactly when the block is needed (the uncited/dangling reference guards in `tests.test_lightweight_contract` pass).

#### Test scenarios
- **Integration:** `invocation_files()` returns judgment-routing.md for all three skills while the payload budget stays green.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-13, IMPL-14

### IMPL-4: Route change-entry source authoring to a judgment owner

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-06`
**Severity/Priority:** medium
**Workstream:** A — Judgment routing contract prose
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_review_cycle_change_brief_contract.py`
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

For capability/direct-change entries the coordinator authors the source report through `operator-brief`: OP rows, severity and Expected effects — scope/DoD interpretation that judgment-routing assigns to a judgment owner. `operator-brief/SKILL.md` declares no runtime action and nothing routes the step. `review-cycle/SKILL.md` is 26 B under the 48,000 B target, so its edit must be byte-neutral or offset by an on-demand move.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-06` — `python3 -B -c "from pathlib import Path; import re; t=lambda s: any(n in s for n in ('Independent judgment routing','judgment-routing.md')); rc=Path('review-cycle/SKILL.md').read_text(); para=[p for p in re.split(r'\n\s*\n', rc) if 'author the source report with' in p]; print({'review-cycle source-authoring paragraph': [t(p) for p in para], 'operator-brief/SKILL.md': t(Path('operator-brief/SKILL.md').read_text()), 'references/review-cycle-change-entry.md': t(Path('references/review-cycle-change-entry.md').read_text())})"` — proxy: substring presence of 'Independent judgment routing' or 'judgment-routing.md' in the paragraph containing 'author the source report with' and in the two authoring files; negative control: the routing-only sentence 'When resolving execution, consume references/runtime-execution.md → ## Task-class routing policy' → False

Value at emission: {'review-cycle source-authoring paragraph': [False], 'operator-brief/SKILL.md': False, 'references/review-cycle-change-entry.md': False}

#### What to do

1. Give `operator-brief/SKILL.md` a runtime action declaration that makes source-report authoring and promotion `planning` / `final`, resolved through `## Task-class routing policy` and `## Independent judgment routing`.
2. In review-cycle's source-authoring paragraph (and `references/review-cycle-change-entry.md` where it describes minting OP rows and Expected effects), state that the coordinator dispatches that authoring to the resolved judgment owner with the operator's original request, keeping intake transport and operator gates with the coordinator.
3. Register operator-brief in the runtime-action declaration readers of `tests/test_skill_behaviour.py`, and keep `tests/test_review_cycle_change_brief_contract.py` green.

Follow the pattern in: the declaration line of `impl-guide/SKILL.md` (`planning` / `final`).

#### Scope
- Files: `operator-brief/SKILL.md`, `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`, `tests/test_skill_behaviour.py`, `tests/test_review_cycle_change_brief_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The source reading `docs/audits/latest-changes-review-20261004-0902.md#LCR-06`, re-executed verbatim, prints at least `'review-cycle source-authoring paragraph': [True]` and `'operator-brief/SKILL.md': True`.
- [ ] `review-cycle/SKILL.md` stays at or under 48,000 B (`python3 tools/skill_payload_budget.py` exit 0).
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- Editing the operator's specification draft remains ordinary coordination; only finding emission and promotion are judgment — the declaration names promotion, not every edit.

#### Test scenarios
- **Unit:** the runtime-action declaration reader fails when operator-brief's new declaration is removed.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

### IMPL-5: Refuse disagreeing version copies at commit time

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-25`
**Severity/Priority:** low
**Workstream:** B — Commit-time version agreement
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

Five consecutive 15.4.0 commits fail `tests.test_version_consistency` because CLAUDE.md `Current state` lagged version.txt and CHANGELOG. `hooks/pre-commit` admits such a staged bump, and the dispatcher's admitted routes (`--execute --then-commit`, `--commit-index`) override `core.hooksPath`, so a hook check alone never sees a dispatcher commit: the `--commit-index` route — the checked verbatim route writers and integrators take, with no gate — must check too. IMPL-14's release commit is the first commit the new check guards.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-25` — in a scratch worktree at HEAD (git worktree add --detach <wt> HEAD): write 15.4.1 to version.txt, insert a '## [15.4.1] - 2026-10-04' heading plus one bullet above the '## [15.4.0' entry of CHANGELOG.md, run git add version.txt CHANGELOG.md, then from the worktree root run bash hooks/pre-commit and print its exit status; confirm it refuses

Value at emission: no such guard (mutation admitted: 'hook rc=0', while python3 -m unittest tests.test_version_consistency on the same staged tree prints 'Ran 32 tests in 0.524s' / 'FAILED (failures=1)' with version copies disagree: {'version.txt': '15.4.1', 'CHANGELOG.md (newest entry)': '15.4.1', 'CLAUDE.md (Current state)': '15.4.0'})

#### What to do

1. Add one version-copy agreement check (version.txt, newest CHANGELOG entry, CLAUDE.md `Current state`) that reads the staged index when any of the three is staged, reusing the logic `tests/test_version_consistency.py` already applies rather than a second parser.
2. Run it from `hooks/pre-commit` and from the dispatcher's `--commit-index` route, refusing with the disagreeing copies named.
3. Test both entry points in temporary repositories (never the live checkout).

Follow the pattern in: the hook's existing dispatcher consultation in `hooks/pre-commit` and the hook test at `tests/test_lifecycle_gate_dispatch.py` (the block that copies `hooks/pre-commit` into a temporary repository).

#### Scope
- Files: `hooks/pre-commit`, `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Revert probe for `docs/audits/latest-changes-review-20261004-0902.md#LCR-25`: in a scratch worktree with version.txt and CHANGELOG staged at 15.4.1 and CLAUDE.md at 15.4.0, `bash hooks/pre-commit` exits non-zero naming the disagreeing copies, and `--commit-index` refuses the same staged set.
- [ ] A staged set where all three agree, or where none of the three is staged, commits as before.
- [ ] `shellcheck --severity=error hooks/pre-commit` and `python3 -m unittest tests.test_lifecycle_gate_dispatch` pass.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A commit staging only CHANGELOG prose below the newest entry (no version heading change) is not refused — the check compares versions, not bytes.
- The hook keeps refusing by name when its interpreter cannot import the toolkit, as it does today.

#### Test scenarios
- **Unit:** disagreeing staged copies make the hook exit non-zero with all three values in its message.
- **Integration:** `lifecycle_gate_dispatch.py --commit-index` refuses the disagreeing staged set and admits the agreeing one.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

### IMPL-6: State the coordinator exemption, the gate-verdict owner and the full rung command

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-18`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-19`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-21`
**Severity/Priority:** low
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

The new `coordination` row's `standard/default` minimum contradicts 'the coordinator may remain on the operator-selected model' (LCR-18); the operator's original intent (`DEC-2026-10-03-independent-judgment-routing`) keeps the main-session coordinator on the operator-selected model, so the row binds a delegated coordination child only. The unchanged mandatory sentence 'the orchestrator ... owns its verdict' (runtime-execution.md:639) contradicts gate interpretation belonging to a judgment owner (LCR-19; `DELEGATED_GATE_CLAUSES` in `tests/test_runtime_execution_contract.py` pins it). The documented planner command lacks `--runtime` and `--selectors` (LCR-21). `tools/launch_preconditions.py`'s `_JUDGMENT_ROUTING_SECTION` parser reads every markdown table row inside `## Independent judgment routing`: add prose there, never a second table. This card shares an agent with the code cards because `tests/test_runtime_execution_contract.py` imports `tools/protected_runtime_record.py`, which the same agent changes.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-18` — `python3 -c 't=open("references/runtime-execution.md",encoding="utf-8").read().split("## Task-class routing policy")[1].split("\n## ")[0]; j=open("references/judgment-routing.md",encoding="utf-8").read(); print([l for l in t.splitlines() if l.startswith(chr(124)+" coordination "+chr(124))]); print([" ".join(p.split()) for p in j.split("\n\n") if "operator-selected" in p])'` — proxy: the judgment-routing.md paragraph containing the substring 'operator-selected' (the row is selected structurally by its first cell inside the Task-class section); negative control: the same paragraph selector on references/runtime-execution.md → []

Value at emission: ['&#124; coordination &#124; `standard/default`, `advisory`; scheduling and exact evidence transport, no semantic verdict. &#124;'] ⏎ ["The coordinator may remain on the operator-selected model, including a newer cheaper model. Its model is neither a floor nor a default for children. Resolve every child by task class and pass explicit model and effort when supported. A newer model's availability alone proves no judgment capability; preserve the calibrated floor until it is deliberately updated."]

`docs/audits/latest-changes-review-20261004-0902.md#LCR-19` — `python3 -c 'p=[" ".join(x.split()) for x in open("references/runtime-execution.md",encoding="utf-8").read().split("\n\n") if "whole-tree gate" in x and "delegated sandbox" in x]; print([("owns its verdict" in x, "judgment" in x) for x in p])'` — proxy: the paragraph containing both 'whole-tree gate' and 'delegated sandbox', tested for the substrings 'owns its verdict' and 'judgment'; negative control: the input 'A delegated runtime does not take the whole-tree verdict; the orchestrator runs the integrated whole-tree gate outside the delegated sandbox, and a gate owner resolved under Independent judgment routing interprets it.' → [(False, True)]

Value at emission: [(True, False)]

`docs/audits/latest-changes-review-20261004-0902.md#LCR-21` — `python3 -c "import sys, argparse, shlex, unittest; sys.path.insert(0,'.'); from tools import launch_preconditions as lp; from markdown_it import MarkdownIt; doc=sys.argv[1]; spans=[c.content for t in MarkdownIt().parse(open(doc,encoding='utf-8').read()) if t.type=='inline' for c in (t.children or []) if c.type=='code_inline' and 'launch_preconditions.py rung' in c.content]; cap={}; argparse.ArgumentParser.parse_args=lambda self, *a, **k: (cap.setdefault('p', self), {}['stop']); unittest.TestCase().assertRaises(KeyError, lp._rung_main, []); req=sorted(o for a in cap['p']._actions if a.required for o in a.option_strings); print(len(spans), 'rung span(s) in', doc, 'required:', req); [print(repr(s), 'missing:', sorted(r for r in req if r not in [w.split('=')[0] for w in shlex.split(s)])) for s in spans]" references/judgment-routing.md` — proxy: CommonMark inline code spans containing the substring 'launch_preconditions.py rung'; negative control: impl-verify/SKILL.md (whose code span invokes launch_preconditions.py --expected-base, not rung) → 0 rung span(s) in impl-verify/SKILL.md required: ['--runtime', '--selectors', '--task-class']

Value at emission: 1 rung span(s) in references/judgment-routing.md required: ['--runtime', '--selectors', '--task-class'] ⏎ 'launch_preconditions.py rung --task-class planning --variant default' missing: ['--runtime', '--selectors']

#### What to do

1. State beside the `coordination` row that the operator-selected main-session coordinator is exempt from that row's minimum, which binds a delegated coordination child; keep the main-session floor rule for any final action the coordinator performs inline.
2. Rewrite runtime-execution.md's whole-tree gate sentence so the orchestrator runs the integrated gate outside the delegated sandbox and a gate owner resolved under `## Independent judgment routing` interprets it; update `DELEGATED_GATE_CLAUSES` to the new clause.
3. Correct judgment-routing.md's rung command to its complete form with `--runtime` and `--selectors` (and `--catalogue` for Codex).

Follow the pattern in: the section-local table parser `_JUDGMENT_ROUTING_SECTION` in `tools/launch_preconditions.py`.

#### Scope
- Files: `references/runtime-execution.md`, `references/judgment-routing.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Source readings move to their after-fix values: `#LCR-18` prints a row or coordinator paragraph differing from emission that states the exemption; `#LCR-19` prints `[(False, True)]`; `#LCR-21` prints a rung span with `missing: []`.
- [ ] `python3 -m unittest tests.test_launch_preconditions.IndependentJudgmentRouteTests` passes against the rewritten contract.
- [ ] The documented rung command, executed with real flags for claude-code `model,effort`, prints coordinates and exits 0.
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- Adding prose inside `## Independent judgment routing` leaves its table the only table there — a second table would make `resolve_judgment_route` refuse every judgment launch, and `IndependentJudgmentRouteTests` proves it does not.
- A coordinator below the floor that performs a final action inline is still bound by the main-session rule; only coordination itself is exempt.

#### Test scenarios
- **Unit:** `DELEGATED_GATE_CLAUSES` fails on the old 'owns its verdict' sentence and passes on the clause naming the resolved gate owner.
- **Integration:** `IndependentJudgmentRouteTests` and `rung --task-class planning --variant default --runtime claude-code --selectors model,effort` both succeed against the rewritten contract.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-8, IMPL-12, IMPL-13, IMPL-14

### IMPL-7: Send a top-rung seeded-defect miss to an operator gate

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-11`
**Severity/Priority:** low
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

Codex semantic review now starts at Astra, the top rung, so 'seeded-defect miss requires fresh stronger review' has nowhere to escalate and 'a failure at the top/Astra rung stays failed'. **Operator decision (2026-10-04):** a seeded-defect miss at the runtime's top rung stops at an operator gate carrying the miss evidence; it is never silently retried at the same rung and never downgraded.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-11` — `python3 -c 't=open("references/runtime-execution.md",encoding="utf-8").read(); r=open("redo-code-review/SKILL.md",encoding="utf-8").read(); print([l for l in t.splitlines() if l.startswith(chr(124)+" semantic review "+chr(124))]); print([" ".join(p.split()) for p in r.split("\n\n") if "seeded defect" in p])'` — proxy: the redo-code-review paragraph containing the substring 'seeded defect' (the table row is selected structurally by its first cell); negative control: the same paragraph selector on extended-code-review/SKILL.md → []

Value at emission: ['&#124; semantic review &#124; `standard/promoted`, `final`, domain-capable; seeded-defect miss requires fresh stronger review. &#124;'] ⏎ ['Before accepting a clean fresh result, check an orchestrator-held seeded defect through the same protected lens without revealing it in the worker brief. A miss invalidates `clean`, records the miss, and triggers one fresh stronger semantic review while the prior audit remains unread. If the protected capability is unavailable, report `BLOCKED`; never downgrade or continue to comparison.']

#### What to do

1. Extend the `semantic review` task-class row in `references/runtime-execution.md` with the top-rung case: when no stronger rung exists, a miss stops at an operator gate with the recorded miss.
2. State the same in `redo-code-review/SKILL.md`'s seeded-defect paragraph (it already reports `BLOCKED` when capability is unavailable; add the top-rung operator gate) without exceeding its target.
3. Update any task-class row reader in `tests/test_runtime_execution_contract.py` that pins the `semantic review` row text.

Follow the pattern in: the existing 'If the protected capability is unavailable, report `BLOCKED`' sentence in `redo-code-review/SKILL.md`.

#### Scope
- Files: `references/runtime-execution.md`, `redo-code-review/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The source reading `docs/audits/latest-changes-review-20261004-0902.md#LCR-11`, re-executed verbatim, prints a row and a paragraph that each differ from emission and name the top-rung operator gate.
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- On Claude, where a stronger rung exists above the standard/promoted floor, the existing 'fresh stronger review' path is unchanged — only the no-stronger-rung case gains the gate.

#### Test scenarios
- **Unit:** not testable beyond the prose readers, because the escalation is an orchestration instruction with no executable owner; the LCR-11 reading is its observable.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: IMPL-14

### IMPL-8: Map every admitted judgment envelope to a calibrated rung

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-01`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-09`
**Severity/Priority:** critical (LCR-01), low (LCR-09)
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

`_admit_judgment_pair` feeds the package `start_profile` into the judgment floor; the Claude advisory `high` row has one rung, so the envelope `required_reasoning_tier=high` + `start_profile=promoted` refuses every pair including `claude-opus-5-5/max` (base `a6da29e5` returned ready; committed verify reports carry this envelope). `tests/test_launch_preconditions.py` currently pins claude-code high/promoted → high/promoted. Separately the floor reads `reasoning_tier` only when `required_reasoning_tier` is absent (LCR-09); `protected_codex.protected_pair` has the same precedence. Its tests read the live `references/runtime-execution.md` judgment table, which IMPL-1 (wave 1) and IMPL-6 rewrite.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-01` — `python3 -B -c 'import sys; sys.path.insert(0,"."); from tools.protected_runtime_record import _admit_judgment_pair as a, ProtectedAdmissionError as E; exec("def f(m, e):\n try:\n  a({\"runtime\": \"claude-code\", \"parameters\": {\"model\": m, \"effort\": e}}, {\"execution_runtime\": \"claude-code\", \"protected_dispatch\": {\"envelope\": {\"required_reasoning_tier\": \"high\", \"start_profile\": \"promoted\"}}})\n  return \"admitted\"\n except (E, ValueError):\n  return \"refused\"\n"); print([(m, e, f(m, e)) for m, e in (("claude-opus-5-5", "max"), ("claude-fable-5", "xhigh"), ("claude-opus-5-5", "xhigh"))])'`

Value at emission: [('claude-opus-5-5', 'max', 'refused'), ('claude-fable-5', 'xhigh', 'refused'), ('claude-opus-5-5', 'xhigh', 'refused')]

`docs/audits/latest-changes-review-20261004-0902.md#LCR-09` — `python3 -B -c 'import sys; sys.path.insert(0,"."); from tools.protected_runtime_record import _admit_judgment_pair as a, ProtectedAdmissionError as E; exec("def f(m, e):\n try:\n  a({\"runtime\": \"claude-code\", \"parameters\": {\"model\": m, \"effort\": e}}, {\"execution_runtime\": \"claude-code\", \"protected_dispatch\": {\"envelope\": {\"reasoning_tier\": \"high\", \"required_reasoning_tier\": \"standard\", \"start_profile\": \"default\"}}})\n  return \"admitted\"\n except (E, ValueError):\n  return \"refused\"\n"); print([(m, e, f(m, e)) for m, e in (("claude-opus-5-5", "xhigh"), ("claude-opus-5-5", "max"))])'`

Value at emission: [('claude-opus-5-5', 'xhigh', 'admitted'), ('claude-opus-5-5', 'max', 'admitted')]

#### What to do

1. Make the judgment floor resolve only to rungs the runtime's calibration column defines: for Claude, a high judged rung with a promoted package profile resolves to the high rung (Opus 5.5 max / Fable 5); choose where (resolve_judgment_route clamp per runtime column, or the consumer) and apply it so preflight, terminal owner and protected_codex agree.
2. Take the floor as the maximum over every present tier field (`required_reasoning_tier`, `reasoning_tier`), in `_admit_judgment_pair` and `protected_codex.protected_pair`.
3. Replace the unit test that pins claude-code high/promoted → high/promoted, and add preflight tests for the high/promoted Claude envelope and the high/standard tier-field envelope.
4. Do not change `RECORD_FIELDS`, `RECEIPT_FIELDS`, `WRITER_FIELDS` or `codex_grant_models`: `tests/test_runtime_execution_contract.py` and `tests/test_lightweight_contract.py` import them.

Follow the pattern in: the existing routes ladder and `advisory_claude_column` readers in `tools/launch_preconditions.py`.

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/protected_codex.py`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_codex_flow.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/latest-changes-review-20261004-0902.md#LCR-01` reading prints `[('claude-opus-5-5', 'max', 'admitted'), ('claude-fable-5', 'xhigh', 'admitted'), ('claude-opus-5-5', 'xhigh', 'refused')]`.
- [ ] `docs/audits/latest-changes-review-20261004-0902.md#LCR-09` reading prints `[('claude-opus-5-5', 'xhigh', 'refused'), ('claude-opus-5-5', 'max', 'admitted')]`.
- [ ] Codex judgment launches still resolve `gpt-6-astra/ultra` on all four envelope routes and refuse Sol (`tests.test_protected_codex_flow`).
- [ ] `python3 -m unittest tests.test_launch_preconditions tests.test_protected_runtime_record tests.test_protected_codex_flow` passes.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- Claude high/default and standard/promoted envelopes admit exactly the pairs they admit at HEAD — only the previously empty high/promoted case changes.
- An envelope naming a pair still has to equal the launched pair after the clamp.

#### Test scenarios
- **Unit:** claude-code envelope high/promoted admits opus/max and fable/xhigh and refuses opus/xhigh.
- **Unit:** envelope {reasoning_tier: high, required_reasoning_tier: standard} refuses opus/xhigh on Claude.

#### Dependencies
- Blocked by: IMPL-1, IMPL-6
- Blocks: IMPL-12, IMPL-14

### IMPL-9: Return the canonical blocked handoff for judgment refusals

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-02`
**Severity/Priority:** medium
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

Judgment refusals raise plain `ValueError`/`TypeError` (from `resolve_judgment_route`, `codex_preflight`, `advisory_claude_column`) that `_cli` does not catch, so a pre-15.4.0 inventory without `runtime` dies with a traceback naming defaults it never wrote, and a below-floor pair exits 1 although runtime-execution.md documents 'exits 0 for `ready` and `blocked` alike: read `status`'. impl-verify, outcome-review and redo record the `pre-admission-blocked-v1` handoff `blocked_handoff` produces. `test_native_launch_requires_runtime_and_preserves_stronger_judged_floor` asserts only `ValueError` plus `JUDGMENT_ROUTE_UNRESOLVED`; keep that prefix in the message.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-02` — `python3 -c "import sys,json,tempfile,subprocess; p=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump({'launch_calls':[{'id':'w','selected':True,'command':'agent()','parameters':{'model':'claude-opus-5-5','effort':'xhigh'},'proves':['accepted_model','accepted_effort','no_history_run_id','admitted_writer_owners','writer_terminal_evidence']}]},p); p.close(); r=subprocess.run([sys.executable,'tools/protected_runtime_record.py','--preflight',p.name],capture_output=True,text=True); print(r.returncode, (r.stderr.split() or ['none'])[0])"`

Value at emission: 1 Traceback

#### What to do

1. Convert judgment-admission refusals in `preflight_launch` into the canonical blocked result (`blocked_handoff` with the correct missing coordinate and the call text), naming a missing `runtime` or `catalogue` field explicitly; malformed JSON or structure keeps exit 1.
2. Keep the function-level contract: `preflight_and_launch` never calls `launch` for a refused pair.
3. Add a CLI test for the no-runtime inventory and for a below-floor pair (exit 0, `status: blocked`, no traceback).

Follow the pattern in: the existing `blocked_handoff(coordinate, call_text)` returns in `preflight_launch`.

#### Scope
- Files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/latest-changes-review-20261004-0902.md#LCR-02` reading prints a first token other than `Traceback` (e.g. `0 none` with a blocked status JSON, or `1 BLOCKED:` only for genuinely malformed input) — record the exact after-fix value in the implementation report.
- [ ] A below-floor pair returns `status: blocked` with exit 0 and the `launch` callback uncalled.
- [ ] `python3 -m unittest tests.test_protected_runtime_record tests.test_full_measurements_contract tests.test_inner_redispatch` passes.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- Unreadable inventory JSON still exits 1 — only judgment refusals of a well-formed inventory become blocked results.

#### Test scenarios
- **Unit:** inventory without `runtime` returns blocked naming `runtime`; CLI prints JSON and exits 0.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-12, IMPL-14

### IMPL-10: Enforce the judgment floor on the native accepted pair for new launches

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-03`
**Severity/Priority:** medium
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

The floor exists only in the self-declared `--preflight` inventory; `produce_record` mints a canonical admission for a Claude verifier whose native record says `claude-sonnet-5/xhigh`. Planning, synthesis, gate and inline main-session owners have no executable check (disposition 3), yet CHANGELOG [15.4.0] and the new CLAUDE.md bullet present enforcement as delivered. Historical receipt validation must stay untouched ('This policy governs new launches, not historical evidence reads').

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-03` — `python3 -B -c "import json,sys,tempfile; sys.path.insert(0,'.'); from pathlib import Path; from tests.test_protected_runtime_record import ProtectedRuntimeRecordTests as T; from tools.protected_runtime_record import produce_record, ProtectedAdmissionError; t=T('test_cross_runtime_handover_produces_one_validating_record'); d=Path(tempfile.mkdtemp()); v=t.write(d,'v',t.claude_native_records(model='claude-sonnet-5',effort='xhigh')); w=t.write(d,'w',t.codex_native_records(model='writer-model',effort='low')); s=t.state(t.CLAUDE_AGENT_ID,t.CODEX_SESSION_ID); s.update(verifier_resolved_model='claude-sonnet-5',verifier_resolved_effort='xhigh'); exec('try:\n r=json.loads(produce_record(\'claude\',v,s,writer_runtime=\'codex\',writer_native_path=w))[\'direct_launch_receipt\']\n print(\'minted\',r[\'accepted_model\'],r[\'accepted_effort\'])\nexcept ProtectedAdmissionError as e:\n print(\'refused\',e)')"`

Value at emission: minted claude-sonnet-5 xhigh

#### What to do

1. In `produce_record` (new admissions only), check the native accepted pair against the same judgment floor `_admit_judgment_pair` applies, refusing a below-floor verifier; leave `validate_record` reads of committed history unchanged.
2. Reword the CLAUDE.md conventions bullet so it states exactly which launches are enforced in code and that planning/synthesis/gate inline ownership remains an instruction (disposition 3).
3. Add a regression test using the existing `ProtectedRuntimeRecordTests` helpers (claude-sonnet-5/xhigh refused; opus xhigh minted).

Follow the pattern in: the `test_cross_runtime_handover_produces_one_validating_record` fixture helpers in `tests/test_protected_runtime_record.py`.

#### Scope
- Files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/latest-changes-review-20261004-0902.md#LCR-03` reading prints `refused` with the floor named and no `minted` line.
- [ ] Committed historical records still validate: `python3 -m unittest tests.test_protected_runtime_record tests.test_runtime_execution_contract` passes.
- [ ] The CLAUDE.md bullet names the enforced routes and the unenforced inline ownership explicitly.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A record produced before 15.4.0 with a then-valid pair (e.g. Sol) still validates — only new production is floored.

#### Test scenarios
- **Unit:** produce_record refuses claude-sonnet-5/xhigh and mints claude-opus-5-5/xhigh.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14

### IMPL-11: One judgment ladder, one selector reader, precise refusals

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-16`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-23`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-24`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-08`
**Severity/Priority:** low
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

The judgment ladder literal sits in `protected_codex`, `protected_runtime_record` and `terminal_owner` beside a fourth ordering in `resolve_judgment_route`; `_admit_judgment_pair` re-implements `_explicit_selector`'s lookup and refuses a null-parameter + selector call as 'below floor' (LCR-16). `_launched_pair_allowed` swallows every ValueError so a corrupt catalogue reads as 'below the floor' (LCR-23); `RUNG_VARIANT_REQUIRED` advertises pre-floor Codex routes (LCR-24); `RUNTIME_EXECUTION_CONTRACT.read_text()` in `_admit_judgment_pair` and `terminal_owner._resolved_pair` has no `encoding=` (LCR-08).

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-16` — `python3 -B -c 'import sys, inspect; sys.path.insert(0,"."); import tools.protected_codex as A, tools.protected_runtime_record as B, tools.terminal_owner as C; lit=", ".join(str(t).replace(chr(39),chr(34)) for t in [("standard","promoted"),("high","default")]); out={"ladder_literal_in":sorted(m.__name__ for m in (A,B,C) if lit in inspect.getsource(m))}; call={"id":"v","selected":True,"command":["verifier"],"runtime":"claude-code","parameters":{"model":None,"effort":None},"model_selector":"claude-opus-5-5","effort_selector":"xhigh","proves":["accepted_model","accepted_effort","no_history_run_id","admitted_writer_owners","writer_terminal_evidence"]}; exec("try:\n out[\"null_selector_preflight\"]=B.preflight_launch({\"launch_calls\":[call]})[\"status\"]\nexcept B.ProtectedAdmissionError as e:\n out[\"null_selector_preflight\"]=str(e)"); print(out)'` — proxy: ladder_literal_in lists modules whose source contains the substring `("standard", "promoted"), ("high", "default")`; null_selector_preflight is an exact structural reading; negative control: inspect.getsource(tools.launch_preconditions) → False (not matched)

Value at emission: {'ladder_literal_in': ['tools.protected_codex', 'tools.protected_runtime_record', 'tools.terminal_owner'], 'null_selector_preflight': 'protected judgment launch pair is unavailable or below the required floor standard/promoted'}

`docs/audits/latest-changes-review-20261004-0902.md#LCR-23` — `python3 -c "import sys,tempfile; sys.path.insert(0,'.'); from types import SimpleNamespace as N; from tools.terminal_owner import _launched_pair_allowed as f; p=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); p.write('{not json'); p.close(); m=N(terminal_package_context=N(start_profile='default')); md={'execution_runtime':'codex','catalogue':p.name}; pair=('gpt-6-astra','ultra'); r=[]; exec('try: r.append(f(md,m,pair))\nexcept Exception as e: r.append(type(e).__name__)'); print(r[0])"`

Value at emission: False

`docs/audits/latest-changes-review-20261004-0902.md#LCR-24` — `python3 -B -c "import sys; sys.path.insert(0,'.'); import tools.launch_preconditions as L; k=dict(task_class='planning', runtime='codex', selectors='model,effort'); exec('try:\n L.resolve_cardless_rung(L.RUNTIME_EXECUTION_CONTRACT.read_text(), **k)\nexcept ValueError as e:\n print(e)')"`

Value at emission: RUNG_VARIANT_REQUIRED: 'planning' names 2 routes by role or condition; pass --variant default (`standard/promoted`, `final`) or --variant high (`high/default`, `final`, for architecture/security/lifecycle redesign)

`docs/audits/latest-changes-review-20261004-0902.md#LCR-08` — `python3 -c "import sys,os,json,tempfile,subprocess; p=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump({'launch_calls':[{'id':'w','selected':True,'runtime':'claude-code','command':'agent()','parameters':{'model':'claude-opus-5-5','effort':'xhigh'},'proves':['accepted_model','accepted_effort','no_history_run_id','admitted_writer_owners','writer_terminal_evidence']}]},p); p.close(); e={k:v for k,v in os.environ.items() if k!='PYTHONUTF8'}; e.update(LC_ALL='en_US.ISO8859-1',LANG='en_US.ISO8859-1'); r=subprocess.run([sys.executable,'tools/protected_runtime_record.py','--preflight',p.name],capture_output=True,text=True,env=e); print(r.returncode, json.loads(r.stdout)['status'] if r.stdout else r.stderr.strip())"`

Value at emission: 1 BLOCKED: protected judgment launch pair is unavailable or below the required floor standard/promoted

#### What to do

1. Create one helper in `tools/launch_preconditions.py` that yields the judgment pairs at or above a floor (Claude from the advisory column, Codex from the catalogue), used by all three consumers; keep terminal_owner's historical-floor read as an explicit argument.
2. Make `_admit_judgment_pair` read selectors through the same lookup `_explicit_selector` uses.
3. Catch only the resolver's unavailability error in `_launched_pair_allowed`; let parse errors propagate under their own names; name the supplied pair and the allowed set in refusal messages.
4. Build the `RUNG_VARIANT_REQUIRED`/`RUNG_VARIANT_UNKNOWN` text from floor-resolved routes.
5. Read the contract with `encoding="utf-8"` (or `read_runtime_contract()`) at both sites.

Follow the pattern in: `resolve_codex_pair` and `advisory_claude_column` in `tools/launch_preconditions.py`; ponytail probe diff recorded in the source report's method.

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/protected_codex.py`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_terminal_owner.py`, `tests/test_protected_codex_flow.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `#LCR-16` reading prints `{'ladder_literal_in': [], 'null_selector_preflight': 'ready'}` (at most one module if a shared constant is kept).
- [ ] `#LCR-23` reading prints `JSONDecodeError`; `#LCR-24` names the floor-resolved Codex routes; `#LCR-08` prints `0 ready` under `LC_ALL=en_US.ISO8859-1`.
- [ ] `python3 -m unittest tests.test_launch_preconditions tests.test_protected_runtime_record tests.test_protected_codex_flow tests.test_terminal_owner` passes; ruff and mypy clean.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- Preflight and terminal collect admit the same Claude pairs for the same floor after the helper is shared, or the difference is an explicit historical-floor argument.
- An unavailable-but-well-formed catalogue still refuses with a message naming the unavailable floor pair, not a parse error.

#### Test scenarios
- **Unit:** the null-parameter + `model_selector` call is admitted at the floor pair.
- **Unit:** `_launched_pair_allowed` raises `JSONDecodeError` for `{not json`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-12, IMPL-14

### IMPL-12: Kill the surviving admission mutations

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-07`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-12`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-13`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-14`
**Severity/Priority:** medium (LCR-07), low (LCR-12, LCR-13, LCR-14)
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

Six `_admit_judgment_pair` refusal branches survive deletion (LCR-07); `_launched_pair_allowed → True` survives the terminal suites (LCR-12); the documented-inventory test overwrites `parameters` so the documented example is never read (LCR-13); and only Codex exercises the cardless judgment floor (LCR-14). The documented inventory lives in `references/runtime-execution.md`, finalized by wave 1.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-07` — In a scratch worktree at HEAD, apply each mutation alone to tools/protected_runtime_record.py and run python3 -m unittest tests.test_protected_runtime_record tests.test_full_measurements_contract tests.test_inner_redispatch; confirm each run fails. (a) `if runtime != declared_runtime:` -> `if False:`; (b) `if any(named) and named != pair:` -> `if False:`; (c) the `raise ProtectedAdmissionError("protected judgment launch envelope is malformed")` line -> `envelope = {}`; (d) the `raise ProtectedAdmissionError("protected launch execution_context is malformed")` line -> `context = {}`; (e) insert `allowed.append(pair)` right after `transport, catalogue = "cli", listing`; (f) replace the `codex_preflight(str(data.get("version", "")), catalogue, *pair)` line with `pass`.

Value at emission: no such test exists (every mutation survives: (a) Ran 115 tests in 60.941s OK; (b) Ran 115 tests in 82.892s OK; (c) Ran 115 tests in 89.330s OK; (d) Ran 115 tests in 79.085s OK; (e) Ran 115 tests in 76.170s OK; (f) Ran 115 tests in 104.714s OK)

`docs/audits/latest-changes-review-20261004-0902.md#LCR-12` — In a scratch worktree at HEAD, insert the line `    return True` as the first statement after the docstring of `_launched_pair_allowed` in tools/terminal_owner.py and run python3 -m unittest tests.test_terminal_owner tests.test_terminal_effect_gate; confirm it fails.

Value at emission: no such test exists (mutation survives: Ran 62 tests in 947.695s OK)

`docs/audits/latest-changes-review-20261004-0902.md#LCR-13` — `python3 -B -c 'import io, re, sys, unittest; sys.path.insert(0, "."); import tests.test_full_measurements_contract as m; orig = m.text; hits = []; pattern = r"\"parameters\": \{[^}]*\}"; mutant = "\"parameters\": {\"model\": \"default\", \"effort\": \"inherited\"}"; m.text = lambda p: (hits.append(len(re.findall(pattern, orig(p)))) or re.sub(pattern, mutant, orig(p))) if p.endswith("runtime-execution.md") else orig(p); r = unittest.TextTestRunner(stream=io.StringIO()).run(m.ExplicitLaunchSelectorTests("test_the_documented_inventory_is_ready_and_blocks_without_its_selectors")); print("documented parameters rewritten to default/inherited:", hits, "-> test", "passes (mutant survives)" if r.wasSuccessful() else "fails (mutant killed)")'` — proxy: the regex "parameters": \{[^}]*\} locates the documented parameters object to rewrite (hits shows exactly one match); negative control: the string '"command": "agent(prompt, {label, phase, model, effort})", "proves": ["accepted_model"]' → [] (no match)

Value at emission: documented parameters rewritten to default/inherited: [1] -> test passes (mutant survives)

`docs/audits/latest-changes-review-20261004-0902.md#LCR-14` — in a scratch worktree at HEAD (git worktree add --detach <wt> 80acfe96), in tools/launch_preconditions.py function resolve_cardless_rung replace the line `    if route.authority == "final":` with `    if route.authority == "final" and runtime == "codex":` and run python3 -m unittest tests.test_launch_preconditions.CardlessRungTests tests.test_launch_preconditions.IndependentJudgmentRouteTests; confirm it fails

Value at emission: no such test exists (mutation survives: Ran 34 tests in 1.397s ... OK)

#### What to do

1. Add one test per surviving branch (runtime mismatch, envelope pair mismatch, malformed envelope, malformed execution_context, CLI-catalogue `codex_preflight`, CLI-catalogue Astra ready / Sol refused), each asserting the exact refusal and that `launch` was not called — against the post-IMPL-8/9/11 behaviour.
2. Add a collect-level terminal test with a below-floor envelope/native pair and a unit test of `_launched_pair_allowed`.
3. Make `test_the_documented_inventory_is_ready_and_blocks_without_its_selectors` assert the documented literal as written, substituting only placeholders.
4. Add `test_a_claude_rung_applies_the_handed_judgment_floor` with a handed contract whose claude-code row is high/default.

Follow the pattern in: existing ProtectedRuntimeRecordTests, TerminalOwnerTests, ExplicitLaunchSelectorTests and CardlessRungTests fixtures.

#### Scope
- Files: `tests/test_protected_runtime_record.py`, `tests/test_terminal_owner.py`, `tests/test_full_measurements_contract.py`, `tests/test_launch_preconditions.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Revert probes for `#LCR-07`, `#LCR-12` and `#LCR-14`: each mutation the source reading names now reddens a named test.
- [ ] `#LCR-13` reading prints `documented parameters rewritten to default/inherited: [1] -> test fails (mutant killed)`.
- [ ] `python3 -m unittest tests.test_protected_runtime_record tests.test_terminal_owner tests.test_full_measurements_contract tests.test_launch_preconditions` passes.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- Each new test fails for its own mutation and not for an unrelated one — mutation probes run one at a time.

#### Test scenarios
- **Unit:** each of the six preflight mutations, `_launched_pair_allowed → True`, the documented-parameters rewrite and the codex-only floor restriction reddens its named test.

#### Dependencies
- Blocked by: IMPL-1, IMPL-6, IMPL-8, IMPL-9, IMPL-11
- Blocks: IMPL-14

### IMPL-13: Pin judgment-routing obligations and the new section citations with a reader

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-15`
**Severity/Priority:** low
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

No reader pins the judgment obligations or the `## Independent judgment routing` citations; replacing judgment-routing.md with a two-line stub passes 555 tests. After IMPL-1 (relay sentence), IMPL-2 and IMPL-3 (citations) and IMPL-6 (corrected command) the obligations live in judgment-routing.md, so the reader binds that final text and the three citations. The text itself is the subject, so the reader declares `prose-contract` through `tests/gate_scope.py` per review-lifecycle `## Action-rule enforcement`.

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-15` — in a scratch worktree at HEAD, replace the whole content of references/judgment-routing.md with '# Coordination and judgment owners\n\nRead when coordinating a cycle.\n' and run python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract tests.test_launch_preconditions; confirm it fails

Value at emission: no such test exists (mutation survives: Ran 555 tests in 263.058s OK)

#### What to do

1. Add a reader class to `tests/test_runtime_execution_contract.py` that requires each judgment obligation in judgment-routing.md (summary cannot replace or narrow originals; artifact and verdict returned unchanged; main-session floor rule; missing capability blocks; owner operator questions relayed), and requires the `## Independent judgment routing` and `references/judgment-routing.md` citations in impl-guide, start-impl and review-cycle.
2. Declare the class's gate scope and `prose-contract` subject the way existing prose-contract readers in that module do.

Follow the pattern in: existing `prose-contract` readers declared through `tests/gate_scope.py` in `tests/test_runtime_execution_contract.py`.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Revert probe for `docs/audits/latest-changes-review-20261004-0902.md#LCR-15`: in a scratch worktree, replacing judgment-routing.md with the two-line stub makes the new reader fail; deleting one obligation from judgment-routing.md makes it fail by naming that obligation.
- [ ] Prose readers pass: `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_version_consistency`.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- The reader names the missing obligation; a reworded but equivalent sentence that keeps its key terms passes, while a deleted one fails.

#### Test scenarios
- **Unit:** the stub probe and the single-obligation deletion probe each redden the new class.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-6
- Blocks: IMPL-14

### IMPL-14: Release 15.4.1 with complete notes

**Source:** `docs/audits/latest-changes-review-20261004-0902.md#LCR-22`
**Severity/Priority:** low
**Workstream:** C — Judgment runtime contract and admission code
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** 4640 tests across 94 modules; `python3 tools/concurrent_test_run.py`; measured at `80acfe967441fc5e4634ba550cf03c1a9a29d5c5` on a quiet host, exit 0 (the review's independent gate run; `b169a949` adds only the source report). Modules: unmeasured.

#### Context

CHANGELOG [15.4.0] omits two caller-visible contract changes (preflight inventories need `runtime`, and a Codex `catalogue`; `rung` emits the canonical `claude-opus-5-5` for final `model,effort` routes). **Operator decision (2026-10-04):** this repair ships as 15.4.1. version.txt, the newest CHANGELOG entry and CLAUDE.md `Current state` change in one commit (LCR-25's failure shape).

#### Reading at guide time

`docs/audits/latest-changes-review-20261004-0902.md#LCR-22` — `python3 -c "s=open('CHANGELOG.md',encoding='utf-8').read().split('## [15.4.0]')[1].split(chr(10)+'## [')[0]; print(['inventor' in s, 'arguments' in s])"` — proxy: substrings 'inventor' and 'arguments' inside the CHANGELOG.md [15.4.0] section; negative control: the same reading over the [15.3.0] section → [False, False]

Value at emission: [False, False]

#### What to do

1. Add the two omitted caller-visible interface changes to the `## [15.4.0]` Changed list (they shipped in 15.4.0), and add `## [15.4.1]` listing this guide's fixes and what the judgment floor does and does not enforce after IMPL-10.
2. Bump version.txt and CLAUDE.md `- Version:` to 15.4.1 in the same commit.

Follow the pattern in: the existing CHANGELOG entry format.

#### Scope
- Files: `CHANGELOG.md`, `version.txt`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `#LCR-22` reading, re-executed verbatim, prints `[True, True]`; the 15.4.0 entry gains only the two omitted interface changes.
- [ ] `python3 -m unittest tests.test_version_consistency` passes at this card's commit.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- No existing 15.4.0 bullet is reworded; the entry only gains the two omitted interface bullets, and every other correction lives in the 15.4.1 entry.

#### Test scenarios
- **Unit:** `tests.test_version_consistency` passes with all three copies at 15.4.1.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One judgment-pair helper (pairs at or above a floor, per runtime) | IMPL-11 | `tools/launch_preconditions.py` | IMPL-11, IMPL-12 (preflight, terminal collect, protected_codex) |
| Version-copy agreement at commit time | IMPL-5 | `hooks/pre-commit`, `tools/lifecycle_gate_dispatch.py` | IMPL-14's release commit |

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; every agent is `standard` and the launch call carries per-agent model and effort, so no wave splits by tier. All waves remain inside this guide's initial `/start-impl` attempt; its fresh verify completes one round. Each agent owns its listed files, and no agent line carries a tier range. Wave 2 is one agent because its prose test module `tests/test_runtime_execution_contract.py` imports `tools/protected_runtime_record.py` while its code tests read the live `references/runtime-execution.md` — a cycle only one owner can satisfy.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-1..IMPL-4 share `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, the on-demand references and `tests/test_skill_behaviour.py`, so they run as one agent in this order; IMPL-5 shares nothing with them
- **Agent 1 — Workstream A: Judgment routing contract prose** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `start-impl/SKILL.md`, `references/start-impl-on-demand.md`, `references/judgment-routing.md`, `references/runtime-execution.md`, `tests/test_skill_behaviour.py`, `extended-code-review/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `latest-changes-review/SKILL.md`, `learn-project/SKILL.md`, `outcome-review/SKILL.md`, `redo-code-review/SKILL.md`, `vault-review/SKILL.md`, `references/review-areas.md`, `references/impl-guide-areas-10-18.md`, `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`, `operator-brief/SKILL.md`, `tests/test_review_cycle_change_brief_contract.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: Commit-time version agreement** — IMPL-5 — files: `hooks/pre-commit`, `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (after wave 1)
- Relation forced by: a card's test reads a file it does not own — IMPL-8's and IMPL-12's tests read the live `references/runtime-execution.md` and IMPL-13's reader reads `start-impl/SKILL.md`, `impl-guide/SKILL.md` and `review-cycle/SKILL.md`, which wave 1 rewrites; `tests/test_runtime_execution_contract.py` imports `tools/lifecycle_gate_dispatch.py`, which wave 1 (IMPL-5) changes
- **Agent 3 — Workstream C: Judgment runtime contract and admission code** — IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14 — requires: Workstream A — files: `references/runtime-execution.md`, `references/judgment-routing.md`, `tests/test_runtime_execution_contract.py`, `redo-code-review/SKILL.md`, `tools/launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/protected_codex.py`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_codex_flow.py`, `CLAUDE.md`, `tools/terminal_owner.py`, `tests/test_terminal_owner.py`, `tests/test_full_measurements_contract.py`, `CHANGELOG.md`, `version.txt` — complexity: L — reasoning: standard

### Guide execution wave 3 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate both waves; if a context family floor is breached by the restored mandatory text (delivery is expected to breach through IMPL-3's unconditional judgment-routing citation), commit the measured re-floor (fixture ceiling plus the CLAUDE.md ledger figures) on its own before the growth, per the 2026-10-04 operator decision; then run the two-pass context-budget re-record and the integrated whole-tree gate once.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 5 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 9 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 sequential | integration | S | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's DoD names its modules; run named classes, never the whole suite, in a worker (one gate runner per round). The parent runs the integrated full gate once; fresh verification owns its independent full gate, because this toolkit has no full-gate reuse boundary.

## Handoff
- Source: `docs/audits/latest-changes-review-20261004-0902.md`
- Scope: `docs/audits/latest-changes-review-20261004-0902.md#LCR-01`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-02`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-03`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-04`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-05`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-06`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-07`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-08`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-09`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-10`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-11`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-12`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-13`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-14`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-15`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-16`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-17`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-18`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-19`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-20`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-21`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-22`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-23`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-24`, `docs/audits/latest-changes-review-20261004-0902.md#LCR-25`
- State: `planned`
- Evidence: `b169a949a4040d111159be2c5e932de9a0eaabc4`; source report committed through the staged-role gate; baseline gate 4640 tests at `80acfe96`
- Next: `/start-impl docs/impl-guides/latest-changes-review-20261004-0902-impl-guide-20261004-0953.md`
