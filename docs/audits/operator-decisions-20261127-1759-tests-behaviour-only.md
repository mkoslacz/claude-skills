# Operator decisions — tests check behaviour only: one document per gate, no other repository

**Generated:** 2026-11-27 17:59:25
**Source:** Mateusz's messages in this session's chat on 2026-11-27, quoted verbatim: "D3-A" to a /guide-me walkthrough, and "tu ma nie byc zadnych testow sprawdzajacych zadne inne repo, wtf"; the removal itself is G-351 and G-352 of `docs/audits/operator-decisions-20261127-1639-tests-review-v4-landed-and-document-tests.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c14a9912210c3369a9df225ec2a41b9bedd81555`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-353 | Does the whole-tree gate still read one committed lifecycle document? | "D3-A": each lifecycle-content check runs on exactly one document, the newest committed document of its role by its own minute stamp; a newest document older than the check's rule skips by name and never falls back to an older one | `tests/gate_scope.py` `gate_document_subjects` and its callers, delivered in `c14a9912210c3369a9df225ec2a41b9bedd81555` | Mateusz ("D3-A", 2026-11-27) | approved |
| G-354 | May a test read another repository or a copy of its documents? | no: "tu ma nie byc zadnych testow sprawdzajacych zadne inne repo" | the five `tests/test_asystent_*.py` modules, `tests/fixtures/asystent-round14/` and the `ASYSTENT_REPRO_ROOT` pass-through in `tools/wave_driver.py` removed in `c14a9912210c3369a9df225ec2a41b9bedd81555`; behavioural tests rewritten onto synthetic input | Mateusz (quoted, 2026-11-27) | approved |
| G-355 | Route for the removal? | one operator-directed commit through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), after a full gate of the same tree off-checkout: `Ran 6113 tests in 363.6s` at `50f0ff4e76bb1c53cd7aeef254796ff97507437a` → `Ran 5995 tests in 232.7s across 122 modules (0 failed)`, coverage floors unchanged | `c14a9912210c3369a9df225ec2a41b9bedd81555` (its targeted gate: `Ran 208 tests in 1.271s`) | coordinator under G-351..G-354 | approved |

## Handoff
- Source: `docs/audits/tests-review-report-v4.md`
- Scope: `G-353`, `G-354`, `G-355`
- State: `reviewed`
- Evidence: `c14a9912210c3369a9df225ec2a41b9bedd81555`
- Next: `none`
