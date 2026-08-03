# Code Review — Full Audit v9

## Audit Metadata

- **Date:** 2026-08-02 15:07:08 CEST
- **Review window:** 2026-07-29 00:00 CEST through 2026-08-02
- **Branch:** `main` (`ahead 2` of `origin/main` at finalization)
- **Commit:** `0a8cb961bebde3e29bf013e2d166dcfbb3e3e2c8` — `fix: remove continuity matrix lint residue [IMPL-9]`
- **Reviewer:** Codex, using `latest-changes-review`, `extended-code-review`, and `brain-memory`
- **Toolkit version:** 4.1.0

## Source lineage

**Status: source-unavailable — non-plannable.** No review run, artifact, case,
or matcher identity was allocated. Both the Git source head and the sidecar
frontier advanced while this audit was running (`b5e05ad…` → `0a8cb96…`; 81 →
88 transaction refs). The final report is intentionally not admitted onto the
graph: turning a moving review-only inspection into an immutable planning source
would be a false authority claim. `Match` is therefore blank throughout.

The `Open on the graph` section is a read-only projection at the final frontier,
not an admission or closure action.

## Executive Verdict

The repository has strong engineering discipline around local integrity: the
append-only event model, CAS, exact artifact-byte binding, atomic settlement,
fail-closed reads, and the rule that only independent verification may close a
case are all valuable. The graph is useful as an evidence ledger for the narrow,
high-risk review → plan → implementation → verification path.

It is not an optimal general issue tracker. It lacks ordinary issue-management
semantics such as priority, ownership, due dates, labels, and a human workflow,
while its identity model is still too dependent on producer and wording. The
current Git-ref sidecar also has a reproduced cross-host idempotency defect:
identical transaction bytes produce the same logical ref but different Git
commit objects because commit timestamps are not fixed; the second publish is
rejected as `SIDECAR_TRANSACTION_COLLISION`.

The present marginal ROI is negative. Runtime and disk cost are acceptable; the
real cost is attention, token payload, maintenance, and procedural churn. Keep a
thin immutable ledger with the core safety invariants, but stop treating it as
the backlog and stop expanding its event vocabulary until deterministic
multi-host transport and honest end-to-end ROI measurements exist.

## Five-Day Change Review

The window contains **224 commits** and a baseline-to-final diff of **1,443
files, +137,196 / -30,108 lines**. Of those commits, **142 (63%)** touched graph
implementation, graph tests, graph contracts, or graph storage, and **97 (43%)**
changed only metadata/documentation/archive-style paths. This is not ordinary
maintenance throughput; it is a product-sized redesign and migration concentrated
inside the toolkit's own coordination layer.

Positive direction:

- the old tracked staging and snapshot-manifest residue was removed;
- `project-cases --summary` and compact projection receipts sharply reduced one
  known full-projection transport cost;
- sidecar CAS, raw-byte artifact binding, atomic settlement, and closure
  authority are extensively tested;
- the `start-impl` kernel is only 7,826 bytes and its compiled worker brief is
  5,106 bytes despite a 199,582-byte static upper-bound profile;
- Python format, lint, type checking, 1,016 tests, Node behavior tests, Node
  coverage, Node format, and Node lint all passed at the final source head.

Negative direction:

- the lineage runtime is now **16,577 LOC**, with roughly **30k LOC** of lineage
  tests, **20 CLI subcommands**, and **18 event types**;
- the current root has **222 events, 78 cases, 127 observations, 28 attempts,
  40 runs, and 24 artifacts**, yet 32 cases remain active;
- 69% of the previously measured 215-event snapshot was bookkeeping rather than
  a new finding or verification fact;
- the fresh-root migration reduced historical storage, but not the cognitive
  model: the main lineage contract and its three companions total 136,738 bytes;
- prompt body mass fell materially during the diet, then started growing again:
  all `SKILL.md` files total 496,434 bytes now, still about 8% below the selected
  pre-window baseline but 11,032 bytes above the post-diet low point;
- many recent fixes repair contradictions or residues produced by the graph
  redesign itself. The graph is currently consuming the majority of the
  toolkit's improvement capacity.

## Graph ROI Assessment

The published “19.4% overhead” result is not an ROI proof. It compares the lean
graph with an exceptionally heavy earlier graph and measures bytes per event;
it does not compare against no graph or a compact ledger, excludes total agent
and operator time, and does not measure tokens, command count, retries, duplicate
prevention, reopen rate, or missed-case rate. Event bodies actually grew 12% in
that experiment.

Measured on the current root:

| Dimension | Result | Assessment |
|---|---:|---|
| `sidecar-status` output | 23–26 KB | Too verbose for a default preflight |
| `lint` output | 48 KB | Too verbose; always includes full artifact bindings |
| full `project-cases` | 158 KB | Correctly avoidable through compact output, but still mandated by some review paths |
| `project-cases --summary` | ~2 KB | Good transport shape, but it still builds the full projection internally |
| `lint` wall time | ~1.3–1.6 s | Acceptable by itself |
| `load_graph` median | ~510 ms | Dominated by repeated sidecar validation; model build is ~12 ms |
| full Python suite | 381 s | Too slow for the only routine feedback tier |
| sidecar payload | ~0.6 MB at 81 refs | Disk is not the bottleneck |

The right target is not another full rewrite. Preserve five domain facts — case
observation/opening, attempt, integration, verification, and artifact binding —
plus append-only CAS and single-writer closure. Make all other state a projection
unless a measured decision needs it. Use one atomic report registration and one
compact, digest-bound receipt. Keep the Git-ref sidecar only if offline
multi-worktree/multi-host operation is a real requirement after its transport is
made deterministic and durable.

## Findings (sorted by severity)

| # | Type | Area | Severity | Location | Problem | Recommendation | Match |
|---|---|---|---|---|---|---|---|
| CR-01 | defect | 14, 15 | ❌ crit. | `lineage/storage.py:831-849`, `lineage/storage.py:2256-2315` | A transaction ref is content-addressed, but the commit it names is not deterministic because `_commit_tree` fixes identity but not author/committer dates. Two independent repositories writing identical event bytes produce the same ref and different object IDs; the second publish is rejected as `SIDECAR_TRANSACTION_COLLISION`. Cross-host idempotency is therefore false. | Use a deterministic object (fixed dates plus deterministic commit, or a ref to a tree/blob) and add a two-repository, two-clock test requiring identical bytes to be an idempotent retry. | |
| CR-02 | durability | 10, 11, 15 | ❌ high | `references/lineage-v4.md:96-104`, `lineage/storage.py:2277-2345` | Sidecar writes are local until a separate manual `sidecar-push`; ordinary clone/fetch does not carry the namespace and the repository declares no concrete lineage remote. A host failure before publish loses the only authoritative copy. | Configure a `lineage.remote`, expose unpublished transaction count in postflight, and require a durable delivery state before handoff. Use create-only automatic publish or a persistent retry queue. | |
| CR-03 | architecture / ROI | 2, 16, 22 | ❌ high | `lineage/`, `references/lineage-v4*.md`, `docs/impl-guides/lineage-diet-step5-measurements-20260731.md:25-47` | The graph has become a product-sized subsystem while its claimed ROI compares only against its own much heavier predecessor. It is over-specified for ordinary issue tracking and consumes most recent engineering attention. | Freeze new event types. Run a compact-ledger A/B over ten real cycles, then reduce to the smallest model that preserves closure, provenance, stale-state refusal, and unadmitted-finding detection. | |
| CR-04 | context cost | 2, 19, 22 | ❌ high | `lineage/cli.py:742-762`, `lineage/cli.py:2155`, `references/lineage-v4.md:656-658`, `references/review-ingress.md:31-32,192` | Required preflight/postflight commands emit roughly 122 KB of raw JSON in a normal flow. `lint` has no compact mode and returns all artifact bindings; `sidecar-status` returns all transaction details. | Default to compact digest-bound receipts with status, heads, counts, and warnings/errors. Put transactions and bindings behind explicit detail output. Reuse one validated preflight snapshot and return only the postflight delta. | |
| CR-05 | identity design | 2, 20 | ❌ high | `lineage/ingress.py:52-57`, `lineage/ingress.py:128-226`, `references/lineage-v4-ingress.md:203-208` | Case matching depends on producer plus normalized wording/location/severity. A paraphrase or another producer tends to create another case; the current graph has 127 observations and no related edges. This is weak issue identity and limits anti-loop value. | Add a stable producer-independent `subject_key` based on repository/component, symbol/location, and problem class. Keep wording and severity as observation metadata; require explicit approval for ambiguous merges. | |
| CR-06 | performance / test gap | 6, 17 | ❌ high | `lineage/model.py:1435-1469`, `lineage/storage.py:1590-1638`, `lineage/storage.py:2043-2070`, `tests/test_lineage_v4_load_graph_cost.py:15-32` | One `load_graph()` performs up to three sidecar status/validation passes. The scale fixture puts 1,000 events into one transaction, while production cost grows with many transaction refs, so the dominant O(transactions) path is not tested. | Produce one immutable storage snapshot/proof per command and pass it through load/build/lint. Add a realistic 1,000-transaction fixture and structural read-count budget. | |
| CR-07 | evaluation gap | 18, 23 | ❌ high | `tests/`, `references/review-areas.md:207-211` | Tests strongly pin schemas, required phrases, and mechanical contracts, but there is no versioned task set showing that the 18 skills improve actual agent output: finding precision/recall, omissions, false positives, routing accuracy, or context cost. The tests prove syntax more than behavioral effectiveness. | Add small end-to-end golden scenarios for each skill family and score output quality and cost. Keep string-contract tests only for truly load-bearing literals. | |
| CR-08 | orchestration cost | 19, 22 | ❌ high | `extended-code-review/SKILL.md:56-59`, `redo-code-review/SKILL.md:83` | Full reviews instruct every area agent to receive the full codebase context, multiplying the largest context cost by up to five and contradicting the toolkit's own least-context guidance. | Give each agent a repository map, its checklist slice, and candidate file set; let it pull additional files on demand. | |
| CR-09 | misleading gate | 16, 18, 19, 22 | ⚠️ med. | `tools/skill_payload_budget.py:382-429` | `skill_payload_budget` reports PASS because the 88 KB cap applies only to raw `SKILL.md`, even though 14 of 18 static profiles exceed 88 KB and several reach 200–285 KB. The static profile is only an upper bound, but the gate measures neither mandatory route payload nor real reads. | Measure and gate separate `entry`, `mandatory-by-mode`, `worker-dispatch`, and `worst-case` payloads. Record actual read bytes/tokens by route. | |
| CR-10 | maintainability | 1, 4, 9, 16 | ⚠️ med. | `lineage/` and `tests/test_lineage_v4_function_length.py:1-235` | Six lineage modules exceed 1,000 lines and several exceed 2,000. Eight functions at or above 150 lines pass the function-length gate when a docstring contains `Deliberately left whole`; the gate verifies a declaration, not justified complexity. | Split by responsibility and use branch/cyclomatic budgets plus explicit, reviewed exception records. Do not auto-green a long function from prose inside that function. | |
| CR-11 | resilience | 8, 14 | ⚠️ med. | `lineage/model.py:1513-1527`, `lineage/settlement.py:336-374`, `lineage/storage.py:987-1001` | Local write locks and final process waits have no upper time bound. A stuck writer or Git child can block a write path indefinitely. | Add bounded lock acquisition, bounded post-kill wait, and stable `LOCK_TIMEOUT`/process-timeout failures. | |
| CR-12 | integrity scope | 2, 15 | ⚠️ med. | `lineage/linter.py:52-76` | When more than one repository identity is present, `local_repository_keys()` returns an empty set, so lint may verify zero local artifact byte sets and still return `complete` with artifacts classified as other/unavailable. | Require an explicit local repository identity or mechanically bind the checkout identity; distinguish graph integrity from zero-document local verification. | |
| CR-13 | stale authority | 20 | ⚠️ med. | `tools/skill_payload_budget.py:33,531`, `extended-code-review/SKILL.md:38`, `redo-code-review/SKILL.md:81` | The checker and review skills hard-code `case_b3950697f0ba9e5ae9611c8f`, which does not exist on the current graph. Tests preserve a stale case identity rather than authority derived from current state. | Remove the ID from code and prompts. Resolve any graph relationship dynamically or pass an exact case explicitly as input. | |
| CR-14 | contract drift | 20, 24 | ⚠️ med. | `redo-code-review/SKILL.md:75-83`, `impl-verify/SKILL.md:165` | `redo-code-review` delegates areas 18–23 and silently omits area 24; `impl-verify` says the lean CLI has 12 subcommands while the parser has 20. Long prose contracts are already drifting from executable reality. | Cover areas 18–24 with an enumerated test and generate CLI inventories from the parser rather than writing counts in prose. | |
| CR-15 | routing ambiguity | 20 | ⚠️ med. | `impl-guide/SKILL.md:3-14`, `start-impl/SKILL.md:3-9` | “Implement a new feature” matches both the planning skill's broad feature-request triggers and the implementation skill. One prepares a guide; the other executes one. | Reserve `impl-guide` for explicit planning language or an existing source report; route general implementation language to execution only when a guide is present, otherwise to a clearly named planning prerequisite. | |
| CR-16 | duplicate detection gap | 3, 18 | ⚠️ med. | `tools/skill_payload_budget.py:331-351` | Duplicate detection only finds byte-identical pairs of direct reference files inside one skill. It does not detect semantic duplication or repeated prose between a skill body and references; identical routing paragraphs already survive across multiple skills. | Add repeated-section/n-gram reporting and stop presenting “no duplicate payloads” as evidence that prompt duplication is controlled. | |
| CR-17 | throughput | 17 | ⚠️ med. | `.github/workflows/tests.yml` | The only full Python feedback tier took 381 seconds for 1,016 passing tests. There is no routine deterministic tier below 30 seconds, making small prompt or contract changes expensive to validate. | Separate a fast unit/schema/changed-module tier from the full sidecar/worktree matrix required before merge; publish per-suite timing. | |
| CR-18 | dead / legacy contract | 1, 9 | 💡 low | `lineage/ingress.py:263-279`, `lineage/ingress.py:819`, `lineage/ingress.py:885-913`, `lineage/schema.py:89-109` | `source_ref_set_verified` is accepted but unused; `_observed_head_movement` has no call site; comments still describe `observed` as a stronger live route although it is legacy replay vocabulary. | Remove dead inputs/functions and label `observed` consistently as legacy-only. | |
| CR-19 | boundary defect | 20 | 💡 low | `extended-code-review/SKILL.md:57-59` | The strategy defines `>10` files and `<10` files, leaving exactly ten files without an execution branch. | Use `>10`/`<=10` or `>=10`/`<10` and add a boundary test. | |

## Open on the graph

Read-only projection at graph head `evt_sidecar_close_c_integrated_20260802`:
78 cases total, 46 `verified_resolved`, 32 active. The projection digest is
`sha256:0313424475e7e37dd6fd7829a70af40a616623d769212277ea6605d210bd2c1b`.

| Case ID | Title | Outcome | Kind | Attempt count | Evidence state | Earliest observation |
|---|---|---|---|---:|---|---|
| `case_0274029a57b4997c22ee6916` | The plane-oracle fix lacks the DoD's mutation control (restore the `.git` probe, assert the named failure) and a CLI-level nested-root run; the nested test asserts mode+refs but not heads/project identity. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_052840fe8a86913641725b73` | The serial-contamination diagnostic runs before the ordinary ownership loop and `continue`s past excluded paths, so on multi-commit ranges it masks the more specific `excluded_file` and `out_of_scope` refusals. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_pointer_contracts_verify_20260802` / `run_pointer_contracts_verify_20260802` / `git:61c354f4e7c986bee3e93e44614221f32b479650` |
| `case_099077345d180e4aacad77d8` | A/C integrated without the complete repository gate; targeted green output was insufficient. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_sidecar_completion_impl_20260802` / `run_sidecar_completion_impl_20260802` / `git:6459df144727e88c0a343db079b9856743baa220` |
| `case_10f717e7ecc66cab263a44fe` | G's scope-recovery commit restored two live deleted-token sites and immediately failed the absence guard G introduced. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_pointer_hygiene_impl_20260801` / `run_pointer_hygiene_impl_20260801` / `git:bc31a0573656845076c29c911a6dedb4b27ed71f` |
| `case_170425e9b3198680a10fbacd` | Duplicate clean-head/stale-head logic can diverge across two invariant paths. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_code_review_v8_20260731` / `run_code_review_v8_20260731` / `git:b135439435504a1935a71edcb1bb5c7fac4d5065` |
| `case_1aed35f1394f133c8d2c1c86` | The `ARTIFACT_BYTES_MUTATED` explanation still describes the pre-IMPL-10 working-tree rule. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_1d13adcb1bf10c3fc02c6004` | The IMPL-14 acceptance matrix was not saved as a repeatable repository control. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_2b0574c15183950dcf9b23c8` | Record evidence validates shape but not whether the output belongs to the named requirement. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_375ef2556dce224c7f88e8b6` | The documented compiler-output excerpt is not reproducible from the real compiler. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_pointer_contracts_verify_20260802` / `run_pointer_contracts_verify_20260802` / `git:61c354f4e7c986bee3e93e44614221f32b479650` |
| `case_46af27ef65ad6c5af15469be` | Persisting a graph write can move code HEAD beyond the ref set the write just recorded. | open | Kind: unavailable — project-cases does not expose it | 4 | failed | `art_lineage_self_movement_verify_20260801` / `run_lineage_self_movement_verify_20260801` / `git:e68e7c34e457bd9ebd50e607139f9aefea10dd55` |
| `case_498acc7540a436dcfe7484fd` | Linked worktrees share the sidecar namespace and can displace the orchestrator's expected head. | open | Kind: unavailable — project-cases does not expose it | 2 | failed | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_4a632e27cc17ad3637f7a549` | `start-impl` names deleted `attempt_dispatch.py` as the only continued-flow route. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_lean_defect_repair_20260731` / `run_lean_defect_repair_20260731` / `git:44833baddeced425d4853ba3cd9d455807dc6020` |
| `case_567327720642ca337a27f35f` | The verification report template duplicates the `## Continuation facts` heading with different meanings. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_lean_repair_verify_20260731` / `run_lean_repair_verify_20260731` / `git:44833baddeced425d4853ba3cd9d455807dc6020` |
| `case_61bc1f4692afc37ac2839cfe` | A factually false linked-worktree rationale survives in the implementation contract. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_69342f936d6152150fc9944b` | A prior implementation report falsely classified a new mypy failure as baseline. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_70f57735fc7ab85112f5c53b` | Divergent-frontier refusal logic is duplicated across multiple read paths. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_code_review_v8_20260731` / `run_code_review_v8_20260731` / `git:b135439435504a1935a71edcb1bb5c7fac4d5065` |
| `case_7314841a8ccbb5429f8eafe5` | Immutable `impl-save` tags are invisible to lint and case projection. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_sidecar_completion_impl_20260802` / `run_sidecar_completion_impl_20260802` / `git:6459df144727e88c0a343db079b9856743baa220` |
| `case_7d804baeeaec38b5f9682fb9` | A contract still describes removed `create_snapshot` digest semantics. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_lean_defect_repair_20260731` / `run_lean_defect_repair_20260731` / `git:44833baddeced425d4853ba3cd9d455807dc6020` |
| `case_84cbd0eb60226e614c0863e3` | Local lineage transactions were ahead of origin with no routine publish authority. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_86d42222526980d99c61da59` | Guide artifacts must carry source ref sets, but the rule is not documented. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_lean_defect_repair_20260731` / `run_lean_defect_repair_20260731` / `git:44833baddeced425d4853ba3cd9d455807dc6020` |
| `case_8962e6829112243e80dcd51f` | Omitting the guide block can compile a legacy manifest with zero record obligations. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_pointer_contracts_verify_20260802` / `run_pointer_contracts_verify_20260802` / `git:61c354f4e7c986bee3e93e44614221f32b479650` |
| `case_953c354730b1ca4e5b72f504` | The implementation report template requires removed integration-proof fields. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_lean_defect_repair_20260731` / `run_lean_defect_repair_20260731` / `git:44833baddeced425d4853ba3cd9d455807dc6020` |
| `case_9c1fc5a1ed39e236af00e305` | The contract still names an undefined “approved sidecar transport.” | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_a23d8c6a26eeb2f66c1cf59e` | Authorized linked-worktree settlement can move current refs past primary-checkout HEAD without recovery rules. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_a60e86da33b28ea7d916ea78` | A registered report contains three accuracy gaps in tag coverage, artifact tests, and branch-coverage prose. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_b0ae99569cf62e1455a162b1` | Handoffs do not declare all required permissions before dispatch. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_sidecar_completion_impl_20260802` / `run_sidecar_completion_impl_20260802` / `git:6459df144727e88c0a343db079b9856743baa220` |
| `case_b5811d509639ad5c576cae17` | Environment-policy blockers lack a routable transfer to another authorized environment. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_sidecar_completion_impl_20260802` / `run_sidecar_completion_impl_20260802` / `git:6459df144727e88c0a343db079b9856743baa220` |
| `case_b725eccd43889d6fd63570c3` | No-op integration can project as merged, indistinguishable from real code arrival. | open | Kind: unavailable — project-cases does not expose it | 1 | unverified | `art_sidecar_completion_verify_20260802` / `run_sidecar_completion_verify_20260802` / `git:1df5b99be2625afdef8f12782946b6b57d71761e` |
| `case_c35caf02ea754df3a6c6afda` | Human-readable run/artifact/attempt IDs have no documented naming convention. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_lean_defect_repair_20260731` / `run_lean_defect_repair_20260731` / `git:44833baddeced425d4853ba3cd9d455807dc6020` |
| `case_d0c9661dec52ec0ec78b1dce` | There is no dedicated DoD marker for an action requiring operator authority. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_sidecar_completion_impl_20260802` / `run_sidecar_completion_impl_20260802` / `git:6459df144727e88c0a343db079b9856743baa220` |
| `case_d7de35e1ce46d84beb5359e9` | Two documented pointer-drift refusals are untested and the deletion guard only checks source substrings. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_pointer_contracts_verify_20260802` / `run_pointer_contracts_verify_20260802` / `git:61c354f4e7c986bee3e93e44614221f32b479650` |
| `case_d89d09e3f05d9a5ef6a316c5` | An erratum does not identify the artifact it corrects and no supersedes relation exists. | open | Kind: unavailable — project-cases does not expose it | 0 | unverified | `art_pointer_contracts_verify_20260802` / `run_pointer_contracts_verify_20260802` / `git:61c354f4e7c986bee3e93e44614221f32b479650` |

## Details per Area

### 1. Code Quality & Clean Code — ⚠️

Named failures and boundary helpers are strong, but module and function size is
too high and some legacy/dead seams remain. Long-function exceptions are
self-attested rather than complexity-tested.

### 2. Architecture & Design — ❌

The immutable evidence-ledger core is sound. The surrounding model has expanded
beyond the decisions it needs to support, mixes human issue tracking with
provenance, and still has weak cross-producer case identity.

### 3. Duplication & Shared Mechanisms — ⚠️

Shared references reduced literal copying, but semantic prompt duplication and
repeated storage validation remain. The duplicate-payload checker covers only a
narrow byte-identical case.

### 4. Test Quality — ⚠️

Coverage of failure contracts is unusually broad and the full suite is green.
However, graph scale tests model one large transaction rather than many refs,
prompt tests mostly pin text, and there is no behavioral evaluation of skill
output.

### 5. Security — ✅

No new exploitable command injection, credential exposure, or unsafe dependency
boundary was found. Git subprocess inputs and bounded artifact validation are
generally disciplined.

### 6. Performance — ❌

Repeated sidecar validation dominates graph reads; output transport is much more
expensive in tokens than command wall-clock. The summary path saves output, not
the underlying full projection work.

### 7. Error Handling & Resilience — ⚠️

Machine-readable fail-closed errors are a strength. Unbounded locks and final
process waits can still hang write paths.

### 8. Defensive Programming & Resource Limits — ⚠️

The code contains many explicit limits and atomic cleanup paths. Lock acquisition
and some child-process termination lack an upper bound.

### 9. Readability & Maintainability — ⚠️

Names and comments are generally precise, but 16.6k LOC of lineage code, several
2k–3k-line modules, and stale prose contracts make local reasoning expensive.

### 10. Configuration — ⚠️

No concrete lineage remote or durable delivery policy is configured. Runtime
and payload caps exist, but important thresholds are not evidence-based.

### 11. DevOps & Delivery — ⚠️

CI is comprehensive and read-only. Sidecar authority is not part of normal
clone/fetch and remains vulnerable between local write and manual publish.

### 12. Observability — ⚠️

Commands expose abundant state, but mostly as oversized raw JSON. There is no
routine telemetry for actual skill tokens, reference reads, cache behavior,
operator time, retries, or graph-prevented defects.

### 13. Dependencies — ✅

The lineage runtime remains standard-library only. Node dependency policy and
coverage checks passed.

### 14. Concurrency — ❌

Local CAS and atomic writes are strong. Cross-host transaction objects are not
deterministic, linked-worktree semantics remain unsettled, and lock waits are
unbounded.

### 15. Data Integrity — ❌

Artifact byte binding and independent verification closure are excellent. The
multi-host collision and unpublished local authority are high-severity gaps in
the sidecar's claimed distributed durability.

### 16. Bloat & Scope Control — ❌

The graph and its tests are too large for the decisions they support. Raw skill
body mass improved, but mandatory/on-demand payload is not governed honestly.

### 17. Quality Feedback Loop — ⚠️

The gates are broad and green, but the 381-second full suite is too slow as the
only routine tier. There is no realistic many-transaction benchmark or mutation
score.

### 18. Prompt Quality — ⚠️

Injection boundaries, explicit refusal semantics, and Polish output rules are
strong. Prompts still contain stale authority IDs, semantic duplication, and
large conditional manuals.

### 19. Context Management — ❌

Full-repository fan-out to five agents, 48 KB lint output, and 100–285 KB static
profiles defeat the intended context economy.

### 20. Routing & Orchestration — ⚠️

Fail-closed routing is mature, but trigger overlap, omitted review area 24, stale
CLI counts, and 20 graph subcommands show contract drift and excess state.

### 21. Output Parsing & Validation — ✅

Structured JSON, schemas, CAS checks, exact digest receipts, and negative-path
tests are the strongest part of the toolkit.

### 22. Cost & Efficiency — ❌

Current cost measurement is mostly static bytes and local command latency. It
does not justify the graph's total token, maintenance, or operator overhead.

### 23. Evaluation & Testing of AI Behavior — ❌

There is no evidence-backed answer that most prompt-only skills “do what they
should.” Mechanics are tested; model behavior is not.

### 24. Output Language — ✅

Repository-facing English and Polish operator-facing output are clearly
separated and enforced. No material language-policy defect was found.

## Skill Length and Effectiveness

The skills are not uniformly too long. The important distinction is between a
small kernel with compiled dispatch and a long procedural manual that the model
must interpret repeatedly.

| Priority | Skill | Raw bytes | Static upper bound | Assessment |
|---:|---|---:|---:|---|
| 1 | `impl-guide` | 40,029 | 284,824 | Too many modes and graph procedures in one route |
| 2 | `conversion-review` | 68,285 | 272,650 | Body itself is too long; externalize report mechanics and mode-specific detail |
| 3 | `impl-verify` | 36,551 | 220,497 | Contract already drifts; remove migration/history prose from the execution path |
| 4 | `ux-review` | 35,244 | 176,490 | Borderline body; full mode loads every cluster |
| 5 | `session-wrap-up` | 28,668 | 158,238 | Excessive worst case for an end-of-session procedure |
| 6 | `redo-code-review` | 20,324 | 140,837 | Reasonable kernel, duplicated review/graph route |
| 7 | `extended-code-review` | 15,856 | 136,369 | Kernel is acceptable; fan-out and graph reads are the problem |
| 8 | `design-prototype` | 39,710 | 56,314 | Large body but much smaller reference overhead; lower priority |

`start-impl` is the best pattern: 7,826-byte kernel and 5,106-byte compiled
worker brief. Preserve that design and reduce its orchestration companions.

The formal payload gate passes, but that does not prove the skills are cheap.
For 17 of 18 skills there is no telemetry of actual mandatory reads or model
tokens. For prompt-only review skills there is also no behavioral golden set, so
the honest conclusion is: their contracts are internally consistent and often
produce useful artifacts, but the repository does not yet prove comparative
effectiveness.

## Quick Wins

1. Make sidecar transaction objects deterministic and add the two-host retry test.
2. Add compact output to `lint` and make detailed `sidecar-status` opt-in.
3. Remove the stale hard-coded case ID and fix the redo-review area 24 omission.
4. Add a fast test tier under 30 seconds.
5. Change full-review agent dispatch from full codebase context to scoped,
   pull-on-demand context.

## Strategic Recommendations

1. Freeze graph feature growth and run a ten-cycle current-vs-compact-ledger A/B.
2. Reduce the domain model to the five facts that change decisions; derive the
   rest and move ordinary backlog management outside the evidence ledger.
3. Establish deterministic, durable sidecar transport before calling the graph
   multi-host authoritative.
4. Build behavioral evaluations for skill families and route-specific token
   telemetry before further prompt dieting.

## Technical Debt

- stale migration-era terminology and dead parameters/functions;
- human-readable ID conventions remain undefined;
- long modules and self-attested function-size exceptions;
- no semantic duplicate detector for prompts;
- no mutation score and no realistic many-transaction performance benchmark;
- graph case projection does not expose issue kind, priority, owner, or routing
  metadata needed by a true tracker.

## Audit Statistics

- Tracked files: 1,543
- Python files: 86; Markdown files: 334; JavaScript/CommonJS files: 29
- Review findings: 2 critical/high distributed-integrity defects, 6 additional
  high architecture/cost/evaluation findings, 9 medium findings, 2 low findings
- Areas OK: 5, 13, 21, 24
- Areas needing improvement: 1, 3, 4, 7–12, 17, 18, 20
- Areas with problems: 2, 6, 14–16, 19, 22, 23
- Graph lint: `complete`, 0 warnings, 0 errors, 24/24 documents verified
- Python tests: 1,016 passed in 381.328 seconds
- Python format: 420 files compliant
- Ruff lint: passed
- mypy: passed, 18 source files
- Node tests: 69 passed
- Node executable-quality coverage: passed
- Node format and lint: passed
- Python branch coverage: not measured in this audit; the duplicate instrumented
  run was stopped after the plain full suite completed
- Mutation score: not available

## Suggested CLAUDE.md Updates

No update applied in this review-only invocation. The durable architectural fact
worth adding after owner acceptance is: the graph is an evidence/provenance
ledger, not the human issue tracker; its distributed-authority claim depends on
deterministic transaction objects and durable publication.
