# Integration receipt — process-debt round 2

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Integration run / receipt artifact:** `run_pd_r2_integration_20260728` / `art_pd_r2_integration_20260728`
- **Operation:** `cherry_pick`
- **Heads:** `sha256:94b249cf2ba90e430fdf8433d02c660c43a2603975eff52a1dd79ea3edcf7321` → `sha256:1ea82fe479554c88047d9262cab78f31a9998cc8edcf133b62af77c329552258`
- **Attempts bound:** five; **cases:** five, the exact union of those attempts' scopes
- **Authority:** this receipt records that work arrived and was integrated. It is not verification and closes no case.

## Semantic retrieval
- **Semantic summary:** Integrates round 2 of the four-guide process-debt round — all five workstreams of `artifact_pc_process_plan_20260728`, one of which shipped the card's rejected route after proving the preferred one repeals a documented ordering rule, and one of which found half its card's premise false at the base.
- **Delivery state:** implemented and integrated; unverified. Not merged to any upstream, not deployed.
- **Provenance:** six agent commits (one workstream produced two) cherry-picked onto `bc0d7cf`, plus the orchestrator's cross-file edits; round commit `d693049`.
- **Retrieval terms:** ingress request-key whitelist generalization; lint document-integrity census; attempt-integration stranding window; route rejected on evidence; card premise false at base

## What was integrated

| Attempt | Card | Case | Agent commit | Merged as |
|---|---|---|---|---|
| `attempt_pcp_a_ingress_keys` | IMPL-1 | `case_81ea1b57ec63ff54ac0b1381` | `dd91946` + `94f588a` | `14ef20a` |
| `attempt_pcp_b_artifact_integrity` | IMPL-2 | `case_bdd3428725abb0ddeef96fbc` | `b26afdd` | `8ae07c6` |
| `attempt_pcp_c_integration_window` | IMPL-3 | `case_4e0c85827db37be81461a3b9` | `4f9f022` | `99ef93a` |
| `attempt_pcp_d_skill_descriptions` | IMPL-4 | `case_f1ef2bc72386ee83175e9953` | `56df0c7` | `b03bc44` |
| `attempt_pcp_e_mypy_scope` | IMPL-5 | `case_580f9e58bb86c1503f644878` | `660544c` | `8d9b49f` |

Round commit `d693049`. All five attempts `implemented` / `unverified`.

`attempt_pcp_a_ingress_keys` produced **two** commits — the extracted mechanism
and the fix that uses it — and was picked as the range `bc0d7cf..impl-save/pcpA`.
Round 1 lost exactly this shape to a single-commit pick, so every round-2 agent
was told to say so loudly in its report and this one did.

## Gates at the integrated ref

```
unittest              554 tests, OK (round 1 left 520, +34)
ruff                  All checks passed
mypy                  Success: no issues found in 13 source files
coverage              77.3% branch (fail_under=73; round 1 left 77.0%)
install.sh            OK
```

## Orchestrator-owned DoD items, closed here

`attempt_pcp_b_artifact_integrity` could prove its card only against a `/tmp`
byte-copy, and flagged that the main tree held one artifact its copy did not.
Both halves were run on the real ledger after the merge:

```
lint --root .         status complete, errors [], warnings []
                      document_integrity: verified 63, mutated 0,
                                          unavailable 0, other_repository 0
cost                  1.8 ms median of 20, over 63 artifacts / 1.55 MiB
                      against a 1946 ms load_graph — 0.09%, 0.029 ms per artifact
```

The agent measured 2.2 ms against 1795 ms on its copy; the two agree, and its
"no opt-out" conclusion holds by three orders of magnitude against the criterion
it recorded. **The 63rd artifact — the one its copy lacked — is this round's own
predecessor receipt, `art_pd_r1_integration_20260728`, and it verifies.** Worth
stating precisely: the check confirms that a registered document's *bytes* are
intact, not that its *claims* are true. That distinction matters for that
particular receipt, and `## Findings` in the implementation report says why.

## The card whose preferred route was wrong

`IMPL-3` was planned around relaxing `_apply_integration`'s attempt-head equality
to the carry-forward traversal, on the reasoning that
`ref_set_is_current_or_carried_forward` already does this for observation and
planning. The workstream implemented that, ran it, and the suite refused it:
`tests/test_lineage_v4_routing_contract.py`'s round-ordering test went red.

The reason is that the equality carries **two rules, not one**. It is also the
middle of the three that `start-impl/SKILL.md` composes into "open a round's
attempts after the previous round's integration, never before" — which that file
calls "an ordering rule and not a preference". `merge` is itself a carry-forward
operation, so the traversal reaches the abandoned head and the relaxation repeals
that ordering silently.

Route 2 shipped instead: the contract now states the stranding and gives a
numbered re-bind procedure, and `start-impl/SKILL.md` points at it from the
ordering rule. The rejection is recorded in the contract, in a code comment and
in the commit that made it. The two stranded attempts on this ledger are
untouched, proved by an exact-ID scan of all 320 events and by byte-identical
`project-cases` output for both their cases.

**This is the mirror of this project's most-repeated gotcha.** The known shape is
a fix that names too few *sites*; here there is one site whose one predicate
serves two independent *purposes*. "Find all occurrences" cannot catch it. Only
running the full suite did.

## The card whose premise was half false

`IMPL-4` was planned as two missing capability statements. One was real —
`impl-verify`'s detached-legacy mode reached the body and never the frontmatter.
The other was not: `legal-review`'s description has carried the self-delta
sentence, byte-identical to its two sibling skills', since its creation commit.

The claim traces through three artifacts — a round-3 integration receipt, then
the implementation report's finding 4, then this card — and none of them
re-checked it against the file it was about. The workstream trusted the code over
the card, as the procedure instructs, and added a regression test rather than
"fixing" something that was never broken.

Its step-3 question — should the toolkit state a rule that a body capability must
appear in its description — came back **no**, because the confirmed count is two
rather than three once the phantom is removed, and because unlike this project's
other recurring-defect rules there is no mechanical detector to pair it with.

## Cross-file work applied at merge

Four edits the agents reported rather than made:

1. `start-impl/SKILL.md` — the stranding window and the re-bind pointer, appended to `#### When attempts come into existence` where the ordering rule it qualifies already lives.
2. `references/lineage-v4.md` — what `lint` now checks, that a mutation is a warning rather than an error, that an absent document is `unavailable`, the `document_integrity` census, the multi-repository case and the measured cost.
3. `CLAUDE.md` — the same fact in Current State. The gate-carries-two-rules gotcha went to `docs/pipeline-notes.md` instead: `CLAUDE.md` had under 1.1 KB of headroom and the entry is 1.1 KB, so the cap forced the overflow the template already prescribes.
4. `.github/workflows/tests.yml` — a comment on the `Type check` step. Optional, offered rather than required, and accepted: the `Lint` step directly above it carries a comment explaining *its* missing path argument, and the two steps omit the argument for opposite reasons. Without the second comment the first reads as covering both.

No ownership collision was raised this round. `attempt_pcp_c_integration_window`
notes that route 2 is precisely what made edits to another workstream's test file
and to `start-impl/SKILL.md` unnecessary — under route 1 both would have needed
changes it did not own.

## Per-attempt evidence

| Attempt | `evidence_digest` |
|---|---|
| `attempt_pcp_a_ingress_keys` | `sha256:307142de3eb1a62d5c79e0fb648238b2857db05923ad64d8f3cc392b77f97950` |
| `attempt_pcp_b_artifact_integrity` | `sha256:82d6069dab430306e2c6e8e75f10609790cc47f6ff8030b2fe0d415b000ae929` |
| `attempt_pcp_c_integration_window` | `sha256:6acefb0eb97235133012a1639e6faa4fad8f87a013d8ba3f4c8026bbbe82d75e` |
| `attempt_pcp_d_skill_descriptions` | `sha256:1def0ef09c91e2882f8125fabb38c7670ab5d6ff63268ab3699c2a0c632d4c7e` |
| `attempt_pcp_e_mypy_scope` | `sha256:bcd551f4c38a3947cb6e009861e2afffd05263f1cf223add7d9f9fdb31006aba` |

Each digest covers a canonical block naming the attempt, its card and case, its
agent and merged commits, the result ref set, the gate line above, the work and
evidence states, and a one-sentence outcome note. The authoritative values are
the ones carried by each `attempt_progressed` event.

## Postflight

`resolve` returned `complete` for all five attempts in its one valid window —
after the progress events, before this integration. Every result carried
`GUIDE_CASES_REMAIN_OUTSTANDING`, which is correct and not suppressed: each
attempt covers one case of a five-case guide, so from each attempt's own
perspective the other four are outstanding. With this integration the guide's
whole case scope is attempted.

## Boundary

Five attempts are `implemented` and `unverified`. No case outcome changed and
none may until an `impl-verify` run records one. Nothing here is merged upstream
or deployed.
