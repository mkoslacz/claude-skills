# Toolkit repair: full-gate reuse boundary and committed implementation reports

2026-09-24/25. Toolkit baseline `28b50425b989e39b5a71be8f574409356b8361ba` on
`codex/round12-toolkit-repairs`. Inputs, read in full and used as evidence only (both untracked in
Asystent): `/Users/botmateusz/workspaces/asystent-2/docs/diagnostics/2026-09-24-toolkit-gate-reuse-and-legacy-repair-prompt.md`
(SHA-256 `f01e14e1…a305a`) and `…/2026-09-24-toolkit-r18-fixes-verification.md` (`4ef2a7a4…d3d281`).
DIX (`/Users/botmateusz/workspaces/discinventoryz`, pinned `eacc8a0`) and Asystent were read only;
every historical run used a disposable clone under `/private/tmp`. Neither product's code, reports,
ledgers, Goal or budget changed: Asystent stays at `98b72cc`, 18/18, and nothing here authorizes
attempt 19. DIX stays clean at `eacc8a0`.

This is an ordinary repair record, not a lifecycle closure. The prompt file's `Paste-ready prompt`
was changed at 22:04:10 to require an ordinary coding session rather than `/review-cycle`; this
session read the earlier version first, then followed the current one and wrote no lifecycle
artifact.

## What changed

| Defect | Repair | Commit |
|---|---|---|
| A — a stale full-gate PASS was reused after an actual gate input changed | `tools/round_evidence.py gate-reuse` (`full-gate-reuse-v2`) treats every changed tracked path as a gate input. A lifecycle path under `docs/audits/`, `docs/impl-guides/`, `docs/plumbrule/` or `docs/cycle-state/` leaves the inputs only under a prefix the target gate's owner declares unread in a committed `.plumbrule/full-gate-boundary.json` (`plumbrule-full-gate-boundary-v1`: exactly `schema`, `unread`, `reason`). The declaration is read from the compared head's committed blob and is itself always a gate input; missing, malformed, uncommitted or later-committed declarations exempt nothing. The toolkit-marker special case is gone. The output names what it compares (`committed trees`) and what it does not check (`command`, `runtime`, `tool versions`, `environment`). `references/protected-delivery-evidence.md` and `impl-verify` make the verifier rerun both gates unless the implementation report records the same command, runtime, tool versions and environment. `report_preflight.full_gate_currency_error` needed no change: it consumes `reusable`/`reasons`. | `e371a53` |
| B — committed implementation reports were rejected over a historical `Attempted card subset` | Field problems (missing/duplicate field lines, duplicate refs, non-card refs, unresolvable paths) are carried on the artifact instead of raised in `analyze`. The prospective validator `_attempted_card_set_errors` (problems plus the three-way equality) binds only a report not active at HEAD, the scope the immutability guard protects. `check` applies it through one helper shared with the expected-effects cell rule (a wedged Git is an error, never an answer). Bare `check` applies it to every report when there is no HEAD. The staged gate plan refuses a staged-new blob's field problems. Draft preflight stays strict except for a report active at HEAD at that path, which its before-verifier run meets; an edit at that path is refused by the immutability guard. Committed history's attempted set is its Card results through `finding_guard.effective_attempted_cards`, which `round_close.py` resume now uses, so re-measured cards stay apart from attempted ones. `effective_attempted_cards`'s docstring enumerates every reader of the contract, and `test_every_reader_of_the_attempted_contract_is_enumerated` fails on an unlisted one. `start-impl` and `references/review-lifecycle.md` state the same scope. | `38d2a5e`, `2c6ff42` |

Mandatory-path documentation edits are byte-neutral: `start-impl/SKILL.md` 47,331 B and
`references/review-lifecycle.md` 45,021 B unchanged, and `impl-verify/SKILL.md`,
`references/protected-delivery-evidence.md` and `references/quality-feedback-loop.md` together
59,733 B, unchanged. The trims in `quality-feedback-loop.md` remove only text restated in its own
TL;DR, headings and "Not raw logs" paragraphs. `context_budget_rerecord.py check` is OK with 0
files changed, so no context figure, ceiling or provenance moved.

## Before and after

| Reading | `28b5042` | `2c6ff42` |
|---|---|---|
| Stale-PASS counterexample: `check.sh` reads `docs/cycle-state/budget.md`, only `bound=18`→`19` committed | gate exit 1 at head; public CLI exit 0, `reusable: true`; preflight accepts | gate exit 1; public CLI exit 1, `reusable: false`; preflight refuses |
| Undeclared changed `docs/impl-guides/report.md`, gate unchanged (0, 0) | CLI exit 0, reusable | CLI exit 1, refused as an unknown dependency |
| Declared harmless document (`unread: ["docs/impl-guides/"]`), gate unchanged (0, 0) | CLI exit 0, reusable | CLI exit 0, reusable; preflight accepts |
| DIX clone at `eacc8a0`: `open`, `check --base HEAD`, `cards`, `closed`, `round_close.py progress --guide docs/impl-guides/code-review-report-v6-impl-guide-20260831-1507.md` | all five exit 1; `open` prints 13 `ERROR` lines and no table | all five exit 0; `open findings: 37 / 166`; `check`: `ok (166 findings, 168 cards, 37 open)`; progress `wave 1 of 2, 3 of 5 cards independently verified; 5 attempted` |
| OP-05 recorded reading (`…-20260902-2138-card-subset-reader-gaps.md#OP-05`), also with its `\|` unescaped as CommonMark renders the cell | `{…equality: 1, repair-scoped: 0, invocation branches: 0, parse paths: 2}` | identical, both forms |

The expected-effect readings used above are the exact one-line commands the change was measured
with. Gate exit codes were taken by running the fixture's own `sh check.sh`, independently of the
reuse helper. The resume consumer cannot be exercised on DIX: none of its Goal packages is
resumable through a legacy report's chain. It is exercised instead by
`LegacyAttemptedSubsetResumeTests`, which runs the public `resume` CLI over committed reports with
bare IDs, an absent field, bare ID plus prose naming unattempted cards, an incomplete exact subset
and full-ref ellipsis endpoints; each selects its Card results, and a re-measured card stays
re-measured.

## Preserved refusals and negative controls

- Gate reuse is still refused for changes to `src/`, `tests/`, `check.sh`, a lockfile, `acceptance/`,
  `docs/reference/`, `README.md`, `docs/diagnostics/`, and for a non-ancestor or unknown measured
  commit. It is now also refused for an added, changed or removed declaration, 19 malformed-declaration
  shapes, a symlinked declaration, a declared directory's sibling prefix, a worktree-only or
  index-only declaration, and a declaration committed after the compared head. Mutants that read the
  declaration from disk, from the index or from checkout HEAD, or that drop the trailing-slash or
  backslash guard, each fail a named test.
- New and staged implementation reports stay strict for `initial/full` and repair: every legacy
  shape is refused untracked and staged-new through `check`; field problems also refuse the staged
  gate plan; a committed Handoff-less stub completed later is held strict; unrelated artifact errors
  on committed reports still fail; immutability still refuses editing a committed report.
- The toolkit's own exact-refs-plus-prose form stays accepted: a pathless-ID refusal tried during
  review was removed because it refused four committed toolkit reports' shape and one Asystent
  report's, while catching nothing the three-way equality misses.
- Asystent real-history modules (`test_asystent_round14_flow`, `…round16_flow`, `…round18_flow`,
  `test_asystent_historical_op16`) passed in both gated runs on shared read-only clones.

## Independent review

An ordinary code review, not a lifecycle review skill. Five lenses (A soundness, B guard, B
consumers, test quality, documentation) reported 18 non-nit findings; one skeptic per finding tried
to refute it. 16 were confirmed (1 major: the pathless-ID over-refusal; 15 minor) and 2 refuted
(a symlink alias under a false owner declaration — the owner's declaration is the accepted trust
boundary — and CLAUDE.md coverage). All 16 were fixed and a second pass confirmed each resolved; it
added three minors and four nits, fixed except the one recorded as a limit below. A last
independent check of that delta found four more: comparing a draft with its committed blob refused
clean committed reports under a non-UTF-8 locale and under the `ident` attribute, one docstring
still contradicted the reader enumeration, and the scope wording was ungrammatical and dropped
"committed". `2c6ff42` returns history to the path, fixes the docstring and rewords both documents
at unchanged byte counts.

## Gates

Published local block through `tools/lifecycle_gate_dispatch.py --execute --then-commit` for each
commit (lossless check, the whole Python block, shellcheck; Node skipped: no `package.json`):

| Commit | `concurrent_test_run.py` | Coverage floors (guard / tools / scratch / phase / learning) | Other stages |
|---|---|---|---|
| `e371a53` | 3870 tests, 72 modules, 0 failed, 728.6 s | 93 / 86 / 88 / 88 / 98 % | payload budget, ruff format and check, mypy, shellcheck: pass |
| `38d2a5e` | 3896 tests, 72 modules, 0 failed, 760.9 s | 93 / 86 / 88 / 88 / 98 % | same, pass |
| `2c6ff42` | 3895 tests, 72 modules, 0 failed, 756.7 s | 93 / 86 / 88 / 88 / 98 % | same, pass |

Baseline at `28b5042`: 3853 tests, 0 failed. The first gate attempt for `e371a53` refused to commit:
`test_terminal_bootstrap_sandbox`'s real-`claude` 10 s startup timed out under full-suite load. It
passed 3/3 alone (1.4–2.4 s), and the rerun gate passed with the index unchanged. An earlier
integration run under heavy parallel load likewise saw `test_asystent_round18_flow`'s fake-daemon
socket refuse; that module passed alone (3/3, 334 s) and in both gates.

## Limits

- The declaration is the target gate owner's claim. A false one — including a gate that reaches a
  declared prefix through a symlink or a computed path — reuses a stale PASS by design; it is
  committed, reviewable and always a gate input. No dependency scanner was added.
- `gate-reuse` checks committed trees only. No implementation-report field yet records the full
  gate's runtime, tool versions or environment, so a verifier following the rule reruns both gates
  in practice. Draft preflight checks tree currency only, and the identity half stays the
  verifier's duty. The reuse path stays available to a producer that records those values.
- The expected-effects cell-count rule is still skipped by bare `check` with no HEAD. `open`,
  `cards` and `closed` stay lenient derivations; they reach the attempted contract only with
  `--base`.
- DIX's own resume chains are not resumable for unrelated metadata reasons, so the resume consumer
  is proved on synthetic committed reports.
- Swift `SOURCE_SUFFIXES`, admission-v1/v2 reconciliation and cross-guide product-regression support
  stay outside this package. Toolkit verification is not product readiness for DIX or Asystent.
