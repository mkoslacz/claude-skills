# Implementation Guide — Post-Cutover Pointer Hygiene Repair

- **Source:** `docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md`
- **Generated:** 2026-08-01
- **Severity filter:** low — all 15 findings become cards
- **Toolkit version:** 4.1.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_pointer_hygiene_plan_20260801` / `art_pointer_hygiene_plan_20260801`
- **Based on:** source artifact `art_pointer_hygiene_20260801` (content digest `sha256:0d7e782bf1cbb2f4de1a1df1c10775808eb30441f947f772425d5c1c1a3aa23b`) at ref set `repo_claude_skills` / `toolkit` / `git:6130083a0173754c30f28f4dc961b495a6f02f93` / `git-tree:78a18d8090461e588968b777720bc5f3c3f671f6` / `sha256:3da67d5c4427e34e9b76db23d4e5ae47c825bd7edd13ef1dded3323678efe4cd`; ingress event `evt_7de36f864b5f4cf1ce94b7d0` (digest `sha256:d444322f7909b97ae69357d97084d5f9c89cf5902e5f06f60bd631ab5c0f87cd`); graph frontier at planning `evt_7de36f864b5f4cf1ce94b7d0`
- **Cases:** `case_be740bddd1aa22d2e14da3c8`, `case_f95d73e3656579193d1c752e`, `case_b797543a18c1985a4105ee30`, `case_cba7978abf061174092d8709`, `case_25298e9efb9c28e85a35eb16`, `case_caf0732b0bc13ac42e0e19bf`, `case_2e04973f42108dffdd4b860a`, `case_bb986c5d619d3928de5ea443`, `case_c5b98abe72e3b93b7d39c7fc`, `case_0663704944d883cbec846b11`, `case_7ef59704fb1b79563d3b53c3`, `case_137b9eddc46d4ba43fcddf4a`, `case_9d9fc78ade8e1e2db908bde2`, `case_3341278b3799dc1663e891a7`, `case_e12dcc08fe16ebc975933f78` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Repair plan for the claude-skills toolkit after the 2026-07-31 lean cutover: four blocked documented routes (consumer staging, continued-flow start-impl, dead PREPARATION gates, deleted snapshot procedure with a verbatim test pin), hardening of the git/CLI seams the cutover left half-guarded, two live-reproduced terminal-continuation defects, CLAUDE.md byte headroom, test hygiene, and a deleted-symbol residue sweep — sourced from the pointer-hygiene review admitted as `art_pointer_hygiene_20260801`.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md` at `git:6130083a0173754c30f28f4dc961b495a6f02f93`
- **Retrieval terms:** lean cutover pointer hygiene; attempt_dispatch deleted route; consumer staging GIT_TREE_DIRTY; dead gate integration_proof_run_id; snapshot section rewrite; git_head subprocess hardening; terminal continuation contract version; silent ingress request defaults

---

## Workstream A — start-impl contract chain and dead gates

**Attempt:** attempt_ph_a_20260801
**Hypothesis ID:** hyp_4818d42096f4e4c1 — sha256:4818d42096f4e4c165e40e9c847a47db704cffa82a4cb0d007823771c1a4cce6
**Root cause digest:** sha256:fc7897a5b187fbb45561c0613bed6a42b28cfebe75827eae9cdad4cec0397c96

**Hypothesis:** Rewriting the start-impl contract chain against the surviving append and git-ref machinery and re-pinning the affected tests will make the documented continued-flow route executable again.

**Root cause:** The lean cutover deleted start-impl's dispatch tool, snapshot procedure and integration-proof gates while the prose and test pins routing through them were updated only at the sites the repair round happened to look at.

### IMPL-2: Route `attempt_started` through `append` at every site that names the deleted dispatch tool

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#2
**Case ID:** case_f95d73e3656579193d1c752e
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ❌ crit.
**Workstream:** A — start-impl contract chain and dead gates
**Model:** opus

#### Context
`start-impl/tools/attempt_dispatch.py` was deleted by the lean cutover (commit b6d1903), but six live prose sites still present it as the only continued-flow route that may open `attempt_started`, and two tests pin the deleted name. The graph already records the working route: the Step 5 cycle opened both attempts through the generic `append` writer, which the contract permits because `attempt_started` is an ordinary lifecycle event (`### Which events the generic writer may emit` in `references/lineage-v4-artifacts.md`).

#### What to do
1. Rewrite the six sites to route `attempt_started` through `append`: `start-impl/SKILL.md:105` (the "only route" claim), `references/start-impl-routing.md:106` (the operative step 4), `references/start-impl-dispatch.md:60` (the runnable fenced command), `references/start-impl-worker-brief.md:26`, `references/start-impl-local-ready-runner.md:57`. State the event body shape once and cite it from the others rather than duplicating.
2. Update the two pins: `tests/test_start_impl_execution_contract.py:1234` and `tests/test_start_impl_local_ready_runner_docs.py:44`.
3. Add an absence test asserting no file under `*/SKILL.md` or `references/` names `attempt_dispatch.py` (excluding CHANGELOG, `docs/`, and the archive), following the three-part shape of `SilentRequestDefaultInventoryTests` (classifier + no-survivor + non-vacuous).
4. Delete the stale `start-impl/tools/__pycache__/attempt_dispatch.cpython-312.pyc` if still present.

#### Scope
- Files: `start-impl/SKILL.md`, `references/start-impl-routing.md`, `references/start-impl-dispatch.md`, `references/start-impl-worker-brief.md`, `references/start-impl-local-ready-runner.md`, `tests/test_start_impl_execution_contract.py`, `tests/test_start_impl_local_ready_runner_docs.py`, one new absence-test class

#### Definition of Done
- [ ] All six prose sites route through `append`; none names the deleted tool
- [ ] **(record-required)** `grep -rn "attempt_dispatch" --include='*.md' . | grep -v -E 'CHANGELOG|docs/|archive'` output pasted, showing zero live-prose hits
- [ ] Absence test exists, and mutation-checked: reintroduce the name in one reference, confirm the test fails, restore
- [ ] Existing tests pass; linting passes

#### Edge cases
- The `__pycache__` file is untracked; deleting it must not dirty the tree for a later admission.

#### Test scenarios
- **Unit:** absence test fails when any shipped prose names `attempt_dispatch.py`; passes on the repaired tree.

#### Dependencies
- Blocked by: none. Blocks: IMPL-15 (sweep re-checks this class).

### IMPL-3: Remove the dead PREPARATION gates and their unraisable reason codes

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#3
**Case ID:** case_b797543a18c1985a4105ee30
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ❌ crit.
**Workstream:** A — start-impl contract chain and dead gates
**Model:** opus

#### Context
`MISSING_REF:integration.integration_proof_run_id` and `LEGACY_LEDGER_BOOTSTRAP_REQUIRED` have zero occurrences in `lineage/*.py` — nothing can raise them — yet the first gates PREPARATION step 6 of `extended-code-review/SKILL.md:34` and `product-review/SKILL.md:29` and both appear in `references/start-impl-routing.md:93-99` as recognized results. Their remedies route to deleted snapshot machinery and to a recovery section that moved to `references/lineage-v4-recovery.md`. The finalization template still requires the corresponding `Integration proof` fields (`references/start-impl-finalization.md:291`), pinned by `tests/test_lineage_v4_routing_contract.py:3022,3040`.

#### What to do
1. Read the live reason-code surface first: grep `lineage/` for the codes the lean CLI can actually raise (`GIT_TREE_DIRTY`, `SOURCE_HEAD_STALE`, `STALE_CODE_HEAD`, `MISSING_REF:expected_graph_heads`, …) and decide per gate: delete it, or re-point it at a code that exists.
2. Remove the two dead codes from both review skills' PREPARATION and from `start-impl-routing.md`; fix the recovery citation to name `references/lineage-v4-recovery.md`'s live heading.
3. Remove the `Integration proof` fields from the finalization template, or replace them with the lean equivalent (the integration event ID and result ref set), and update the two pinning assertions.

#### Scope
- Files: `extended-code-review/SKILL.md`, `product-review/SKILL.md`, `references/start-impl-routing.md`, `references/start-impl-finalization.md`, `tests/test_lineage_v4_routing_contract.py`

#### Definition of Done
- [ ] **(record-required)** `grep -rn "integration_proof_run_id\|LEGACY_LEDGER_BOOTSTRAP_REQUIRED" --include='*.md' .` output pasted showing zero hits outside `docs/` history and the archive
- [ ] Both review skills' PREPARATION reference only raisable codes; the exact-string tests updated and green
- [ ] Existing tests pass; linting passes

#### Edge cases
- `tests/test_lineage_v4_code_product_contract.py` pins PREPARATION sentences of both review skills — expect and fix collateral pin breaks there, not only in the routing-contract file.

#### Test scenarios
- **Unit:** updated pins anchored between headings per the repo's anchor rule; mutation-check one restored dead code fails the new pin.

#### Dependencies
- Blocked by: none. Blocks: IMPL-15.

### IMPL-4: Rewrite the snapshot-era finalization section against git-bound refs

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#4
**Case ID:** case_cba7978abf061174092d8709
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ❌ crit.
**Workstream:** A — start-impl contract chain and dead gates
**Model:** opus

#### Context
`references/start-impl-finalization.md:28-109` ("The last snapshot follows the last in-scope write", plus lines 218, 336, 350) instructs against `lineage/snapshot.py`, `DEFAULT_EXCLUSIONS`, `verify_snapshot` and `.review-lineage/snapshot-exclusions.json` — none exists after the cutover. `tests/test_lineage_v4_routing_contract.py:4322-4334` pins verbatim the sentence claiming ref sets "are content digests (`sha256:…`) from `create_snapshot`, not git revisions, so they cannot be passed to `git diff` directly" — on the lean root they are exactly git revisions, so the test defends a false statement. The graph already tracks the narrow version of this defect (`case_7d804baeeaec38b5f9682fb9`, related); this card is the whole section.

#### What to do
1. Rewrite the section around the lean reality: the recorded ref is a clean-tree commit SHA (`lineage/git_head.py`), diffable directly; the finalization order stays as `### Artifact finalization order` states it.
2. Replace the pinned false sentence with its lean counterpart (refs are git revisions; `git diff {head}` works) and re-anchor the test to the new sentence between its existing anchors.
3. Sweep the same file's lines 218, 336, 350 for snapshot-machinery references and rewrite each against the surviving 12-subcommand surface.

#### Scope
- Files: `references/start-impl-finalization.md`, `tests/test_lineage_v4_routing_contract.py`

#### Definition of Done
- [ ] **(record-required)** `grep -n "create_snapshot\|verify_snapshot\|snapshot-exclusions\|DEFAULT_EXCLUSIONS" references/start-impl-finalization.md` output pasted showing zero hits
- [ ] The rewritten section names only machinery that exists; the re-anchored pin mutation-checked (break the new sentence, confirm failure, restore)
- [ ] Existing tests pass; linting passes

#### Edge cases
- The section's *procedural* content (when to finalize relative to writes) is still correct — rewrite the mechanism, keep the ordering rule.

#### Test scenarios
- **Unit:** re-anchored pin; absence of the four dead names in the file.

#### Dependencies
- Blocked by: none. Blocks: IMPL-15.

### IMPL-12: Re-anchor the three citations broken by the split and dedup

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#12
**Case ID:** case_137b9eddc46d4ba43fcddf4a
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** A — start-impl contract chain and dead gates
**Model:** opus

#### Context
Three heading citations broke when the contract split (b7e17da) and the skill dedup (cc12fa7) moved and renamed sections: `references/start-impl-finalization.md:210` cites `#### Reading the rows out of the registered document` in `lineage-v4.md` — it lives as `###` in `references/lineage-v4-ingress.md:255`; `references/start-impl-dispatch.md:591` cites `## Case-scoped attempts, integration proof, and partial verification` which exists nowhere (surviving owner: `## Attempts, integration, and verification` in `lineage-v4-artifacts.md:139`); `impl-guide/SKILL.md:502` cites `### The ledger in the agent briefing` as living in start-impl — the dedup renamed and rehomed it to `### The ledger rule in the compiler input` at `references/start-impl-dispatch.md:330`.

#### What to do
1. Fix each citation to the live file, level, and exact wording. Grep the backticked heading form and the wrapped form separately per the repo's split-carries-pointers rule.

#### Scope
- Files: `references/start-impl-finalization.md`, `references/start-impl-dispatch.md`, `impl-guide/SKILL.md`

#### Definition of Done
- [ ] **(record-required)** for each of the three cited headings: grep output showing the citation and its target heading now match exactly
- [ ] Existing tests pass; linting passes

#### Edge cases
- IMPL-4 rewrites other parts of `start-impl-finalization.md` — same workstream, coordinate edits in one pass.

#### Test scenarios
- **Unit:** none new required; the shared-reference integrity test must stay green.

#### Dependencies
- Blocked by: none (same-workstream ordering after IMPL-4's rewrite). Blocks: nothing.

---

## Workstream B — consumer staging contract

**Attempt:** attempt_ph_b_20260801
**Hypothesis ID:** hyp_e869411ee2bcab37 — sha256:e869411ee2bcab37824de56bdf3fcae3331fdef1810d2c7b7d3aba8c06050c18
**Root cause digest:** sha256:d75659af7bf436cfe4bd14ddab303f868ba7d0b4ccbea58ef40ac026a56139d4

**Hypothesis:** Stating the staging ignore requirement in the shared contract and emitting it from the bootstrap skills will make the first ingress succeed in any consumer repository.

**Root cause:** The staging ignore rule was added only to this repository's own .gitignore while the shared recipes instruct every consumer repository to stage requests inside the tree the admission requires clean.

### IMPL-1: Make the `.review-lineage/pending/` ignore rule part of the shared contract, not this repo's local state

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#1
**Case ID:** case_be740bddd1aa22d2e14da3c8
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ❌ crit.
**Workstream:** B — consumer staging contract
**Model:** opus

#### Context
The lean admission refuses a dirty tree; the staging recipes (`references/review-ingress.md:109`, `references/impl-guide-proposal.md:41`, `references/active-backlog-companion.md`, `references/impl-guide-active-backlog.md`) instruct every producer to stage under `.review-lineage/pending/` inside the tree. The repair round added the ignore rule to **this** repo's `.gitignore` only (case `case_9e12a41ba2267f5108723c20`, verified_resolved, related). Any consumer repository following the toolkit reproduces `GIT_TREE_DIRTY:1` on its first `ingest-review`.

#### What to do
1. State the requirement once in `references/lineage-v4.md`, beside the paragraph that calls `pending/` caller-written staging that is never ledger state: a graph-hosting repository must ignore `.review-lineage/pending/`.
2. Cite that rule from `references/review-ingress.md` at the staging step (one sentence, no duplication), and check the sibling recipes cite or inherit it.
3. Emit the rule from the bootstrap skills: `kickstart/SKILL.md` and `learn-project/SKILL.md` add `.review-lineage/pending/` to the generated/updated `.gitignore` when they set a project up for the pipeline.
4. Add a test (new file, e.g. `tests/test_consumer_staging_contract.py`) asserting the contract sentence exists in `lineage-v4.md` and that both bootstrap skills instruct the rule — anchored, not bare `assertIn`.

#### Scope
- Files: `references/lineage-v4.md`, `references/review-ingress.md`, `references/impl-guide-proposal.md`, `references/active-backlog-companion.md`, `references/impl-guide-active-backlog.md`, `kickstart/SKILL.md`, `learn-project/SKILL.md`
- New files: `tests/test_consumer_staging_contract.py`

#### Definition of Done
- [ ] The contract states the ignore requirement exactly once; recipes cite it; both bootstrap skills emit it
- [ ] **(record-required)** in a scratch consumer repo (git init + the emitted .gitignore line), a staged request under `.review-lineage/pending/` leaves `git status --porcelain` empty — command output pasted
- [ ] New test green and mutation-checked; existing tests pass; linting passes

#### Edge cases
- An existing consumer repo without the rule: the error path stays `GIT_TREE_DIRTY:1` — the recipes' citation must tell the reader the one-line fix at the point of failure.

#### Test scenarios
- **Unit:** anchored assertions on the contract sentence and both skills' emission instructions.
- **Integration:** the scratch-repo reproduction in the DoD.

#### Dependencies
- Blocked by: none. Blocks: IMPL-15.

---

## Workstream C — lineage core hardening

**Attempt:** attempt_ph_c_20260801
**Hypothesis ID:** hyp_d2c420118c4b97ba — sha256:d2c420118c4b97ba2f8a774a9e1ef22e5d7be5828c87b8eeffc34c8c5540357c
**Root cause digest:** sha256:05a308af97e489b4de1bc07d8495016427a6193e225ca38a26f4584c121cee73

**Hypothesis:** Hardening the git subprocess seam, splitting the I/O error routes, guarding the admission bypass, and requiring the ingress request keys will close the whole defect class rather than the observed instances.

**Root cause:** The lean cutover's git and CLI seams were hardened only at the exact coordinates where defects were observed, leaving sibling call sites, ambient-environment assumptions, a public bypass and silent request defaults unguarded.

### IMPL-7: Harden `_git` — timeout, environment isolation, encoding, stderr

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#7
**Case ID:** case_2e04973f42108dffdd4b860a
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lineage core hardening
**Model:** opus

#### Context
`lineage/git_head.py::_git` carries the source-identity guarantee on four unhardened assumptions (no timeout/stdin isolation; ambient `GIT_DIR`/`GIT_WORK_TREE`/`GIT_INDEX_FILE` overriding `-C`; `text=True` without `encoding`; discarded stderr with only `args[0]` in reasons). A related open case (`case_170425e9b3198680a10fbacd`) tracks the duplicated four-line block in the same file — do not close it here; if extracting a shared helper is the natural shape for this card, note the overlap in the report instead of claiming that case.

#### What to do
1. Run git with `timeout=` (pick and justify a bound; don't invent a magic number silently), `stdin=subprocess.DEVNULL`; map `subprocess.TimeoutExpired` (not an `OSError`) to a `GitHeadError` with a `GIT_TIMEOUT:<subcommand>` reason.
2. Pass `env=` with the repo-selecting `GIT_*` variables stripped (keep `PATH`, `HOME` etc. — git needs them).
3. Set `encoding="utf-8", errors="replace"`.
4. Include `args[1]` and a bounded first stderr line in failure reasons so `rev-parse HEAD` vs `HEAD^{tree}` and "not a repo" vs "dubious ownership" stop collapsing.

#### Scope
- Files: `lineage/git_head.py`, tests (extend the file's existing test module)

#### Definition of Done
- [ ] All four assumptions closed; reasons stay in the `CODE:context` shape with no full host paths
- [ ] **(record-required)** a test run with `GIT_DIR` pointing at a foreign repo passes only because the variable is stripped — test output pasted
- [ ] Existing tests pass; linting and mypy pass

#### Edge cases
- Worktrees and submodules set legitimate `GIT_*` vars in hooks; stripping must not break running from a plain shell.
- `errors="replace"` must not corrupt SHAs (they are ASCII; replacement only affects stderr text).

#### Test scenarios
- **Unit:** TimeoutExpired mapping; env stripping; non-UTF-8 stderr handled; distinct reasons for the two rev-parse calls.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-8: Split `load_json`'s error routes and guard `emit` against a closed pipe

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#8
**Case ID:** case_bb986c5d619d3928de5ea443
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lineage core hardening
**Model:** opus

#### Context
The repair round's `OSError` fix covered `main()` (case `case_2ac682b7662ff5255ffe70a0`, verified_resolved, related) but not `load_json` (maps `OSError` → `INVALID_JSON:{full host path}` — wrong routing signal, and violates `host_io_reason`'s own no-full-path rule fifteen lines below) or `emit` (bare `print` inside the new handler re-raises `BrokenPipeError`; exit 1 or 120, both outside `EXIT_BY_STATUS`).

#### What to do
1. In `load_json`, split the excepts: `OSError` → a `host_io_reason`-shaped `unavailable` reason with `Path(path).name`; `json.JSONDecodeError` → `INVALID_JSON:<name>`.
2. Guard `emit`'s `print` with `except OSError`; wrap the handler's own emit in `contextlib.suppress(BrokenPipeError)`.
3. Follow the pattern in: `host_io_reason` and the IMPL-2 handler in `lineage/cli.py` (the repair this completes).

#### Scope
- Files: `lineage/cli.py`, `tests/test_lineage_v4_cli_flags.py`

#### Definition of Done
- [ ] **(record-required)** `python3 references/lineage-v4.py lint --root . | head -c 20` (closed-pipe reproduction) exits inside `EXIT_BY_STATUS` — exit code and stderr pasted
- [ ] A permission-denied request file reports `unavailable`/12 with the basename only
- [ ] Existing tests pass; linting and mypy pass

#### Edge cases
- Do not print a second payload after a failed emit — the guard is silence, not retry.

#### Test scenarios
- **Unit:** OSError→unavailable with basename; JSONDecodeError→INVALID_JSON; emit under closed pipe.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-9: Make `require_ref_set_matches_git` check the identity its docstring promises

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#9
**Case ID:** case_c5b98abe72e3b93b7d39c7fc
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lineage core hardening
**Model:** opus

#### Context
The docstring promises a ref set "naming a repository this root is not a checkout of … is refused rather than trusted", but the function compares only `head`/`tree`/`content_digest` — never `repo_id`/`component`. A fork or vendored copy sharing the commit passes.

#### What to do
1. Decide the honest contract with the callers in `lineage/ingress.py`: either compare `repo_id` (and `component` where scoped) against a caller-supplied expected identity and refuse mismatches with a named reason, or narrow the docstring to the actual guarantee. Prefer the check — the graph stores `repo_id` on every ref row precisely so it can be compared.
2. Find all call sites first (the repo's "find all occurrences" rule) and thread the expectation through each.

#### Scope
- Files: `lineage/git_head.py`, `lineage/ingress.py`, tests

#### Definition of Done
- [ ] A ref set with a foreign `repo_id` at the same commit is refused with a named reason; test proves it
- [ ] Existing tests pass; linting and mypy pass

#### Edge cases
- The graph's own `repo_id` is registry data, not derivable from git — the expectation must come from the graph/request side, never guessed from the remote URL.

#### Test scenarios
- **Unit:** same-commit foreign-repo_id refusal; matching identity passes.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-10: Pin or privatize the `verify_source_head` bypass

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#10
**Case ID:** case_0663704944d883cbec846b11
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lineage core hardening
**Model:** opus

#### Context
`verify_source_head=False` on `ingest_review`/`ingest_proposal` (both in `__all__`) skips source verification; the docstring asserts the CLI never sets it, nothing pins that, ten test call sites pass `False`.

#### What to do
1. Add a source-inspection guard test in the shape of `test_oserror_is_caught_after_the_named_families`: assert no file outside `tests/` passes `verify_source_head=False` (classifier + no-survivor + non-vacuous).
2. Consider renaming to `_verify_source_head` or routing tests through a module-private seam; keep whichever preserves the ten test call sites with the least churn — record the decision in the report.

#### Scope
- Files: `lineage/ingress.py`, one new test class

#### Definition of Done
- [ ] Guard test green and mutation-checked (add a `False` call site in a scratch copy of the source string, confirm failure)
- [ ] Existing tests pass; linting and mypy pass

#### Edge cases
- The guard must scan source text, not runtime imports, so it also catches a future CLI flag.

#### Test scenarios
- **Unit:** the three-part guard.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-11: Require the ingress request keys the handlers currently default

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#11
**Case ID:** case_7ef59704fb1b79563d3b53c3
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lineage core hardening
**Model:** opus

#### Context
`request.get("findings", [])`, `request.get("items", [])`, `request.get("source_available", True)`, `request.get("source_artifacts", [])`, `request.get("presentation_rows", [])` silently substitute — an omitted `findings` admits a review with zero cases and reports `complete`. The sibling `expected_graph_heads` is explicitly required with a comment stating why substitution is a lie. This is the class `SilentRequestDefaultInventoryTests` exists to prevent, one module over.

#### What to do
1. Require each listed key the way `expected_graph_heads` is required (`MISSING_REF:<key>` and nothing written). `ingest-review`'s `findings` may legitimately be an *empty list* only as an explicit `[]` from the caller — absence is the refusal, presence-empty is "a source with no findings table".
2. Extend `SilentRequestDefaultInventoryTests` (or add a sibling class) to cover `lineage/cli.py`'s ingress handlers — classifier + no-unguarded-survivor + non-vacuous.

#### Scope
- Files: `lineage/cli.py`, `tests/test_lineage_lean_invariants.py` (or the inventory test's home)

#### Definition of Done
- [ ] **(record-required)** the extended inventory test's classifier output pasted: every `request.get` default in `lineage/cli.py` listed as guarded/required
- [ ] An omitted `findings` key is refused with `MISSING_REF:findings`; explicit `[]` still admits registration-only
- [ ] Existing tests pass; linting and mypy pass

#### Edge cases
- `FINDINGS_ALREADY_ADMITTED` idempotency must keep meaning "nothing retained", not "table present" — don't change that warning's semantics.

#### Test scenarios
- **Unit:** refusal per key; empty-list registration-only path preserved.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-14: Fix the three new-suite test defects

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#14
**Case ID:** case_3341278b3799dc1663e891a7
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** C — lineage core hardening
**Model:** opus

#### Context
Three defects: `StagingDirectoryDoesNotDirtyTheTreeTests` writes a probe into the **real** working tree (race, `ENOTEMPTY`, parallel-unsafe) where the sibling test's `git check-ignore -q` technique needs no file; the `gc` unwritable-staging test relies on `chmod(0o500)` which root bypasses (fails on exit 0 in root CI); the exit-code coverage test reads only `main()`'s source while claiming handlers are covered by construction.

#### What to do
1. Rewrite the staging probe with `git check-ignore -q .review-lineage/pending/x.json` (returncode 0), no file writes.
2. `skipIf(os.geteuid() == 0)` on the chmod case; add a permission-independent case patching `Path.unlink` to raise `PermissionError`.
3. Iterate `SUBCOMMAND_HANDLERS.values()` in the exit-code test and assert over each handler's source (or assert returns ∈ `EXIT_BY_STATUS.values()` behaviourally); fix the docstring's claim.

#### Scope
- Files: `tests/test_lineage_lean_invariants.py`, `tests/test_lineage_v4_cli_flags.py`

#### Definition of Done
- [ ] No test writes into the repository working tree; suite green as root and non-root
- [ ] Existing tests pass; linting passes

#### Edge cases
- The rewritten staging test must still fail if someone deletes the `.gitignore` rule — verify by mutation (remove the rule in a temp clone, confirm failure).

#### Test scenarios
- **Unit:** the three rewritten tests, each mutation-checked.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream D — terminal-continuation contract

**Attempt:** attempt_ph_d_20260801
**Hypothesis ID:** hyp_c9dbd11c3779ec73 — sha256:c9dbd11c3779ec7317fd949bfb48811ec2e3e2a7adbedfeb35e4785a604d1789
**Root cause digest:** sha256:e248a5a9d1fe42a5281e18f329db6ddf7456c56d727a76a6bcb272509902385a

**Hypothesis:** Correcting the documented contract version and scoping the latest-token filter away from registered skill names will let all eighteen adopters record continuations.

**Root cause:** The terminal-continuation reference and validator drifted after the v2 bump: the document still states contract 1 and the dynamic-reference filter matches one adopter's own registered name.

### IMPL-5: Correct `## Accepted facts` to `contract: 2` and pin it to the code

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#5
**Case ID:** case_25298e9efb9c28e85a35eb16
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** D — terminal-continuation contract
**Model:** sonnet

#### Context
`references/terminal-continuation.md:57` documents `contract: 1`; `brain-memory/tools/terminal_continuation.py` sets `CONTRACT_VERSION = 2` and refuses anything else (`UNSUPPORTED_CONTRACT`). Reproduced live: a payload following the reference verbatim is rejected first.

#### What to do
1. Change the documented literal to `contract: 2`; check the surrounding block for other v1-era field claims.
2. Add an assertion (in the terminal-continuation test modules) pinning the documented literal to `CONTRACT_VERSION` so the next bump cannot silently strand the doc.

#### Scope
- Files: `references/terminal-continuation.md`, one test file under `tests/test_terminal_continuation_*.py`

#### Definition of Done
- [ ] Doc states `contract: 2`; pin green and mutation-checked (set doc back to 1, confirm failure)
- [ ] Existing tests pass

#### Edge cases
- The doc also says "New pointers use `continuation_contract: 2`" — keep the two statements consistent, one authority.

#### Test scenarios
- **Unit:** the doc↔code pin.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-6: Let registered skill names through the `\blatest\b` filter

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#6
**Case ID:** case_caf0732b0bc13ac42e0e19bf
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** D — terminal-continuation contract
**Model:** sonnet

#### Context
`_require_literal_text`'s dynamic-reference check (`re.search(r"\blatest\b", …)` at `brain-memory/tools/terminal_continuation.py:196`) rejects `invocation.skill` = `latest-changes-review` — the word boundary matches at the hyphen. One of the 18 adopters cannot record its own continuation. Reproduced live: `DYNAMIC_REFERENCE: invocation.skill`.

#### What to do
1. Fix at the field, not the regex: validate `invocation.skill` against the closed set of discovered skill names (the repo derives skill inventory from `*/SKILL.md` elsewhere — reuse that source), or exempt the skill field from the latest-token check while keeping it for reference-selecting fields.
2. Add a test passing every discovered skill name through `prepare_terminal_continuation`'s invocation validation.

#### Scope
- Files: `brain-memory/tools/terminal_continuation.py`, `tests/test_terminal_continuation_writer.py`

#### Definition of Done
- [ ] **(record-required)** the every-skill-name validation test's pass output pasted (18/18)
- [ ] `latest`/`HEAD` still refused in reference-selecting fields — negative test kept green
- [ ] Existing tests pass

#### Edge cases
- Do not widen the filter for `evidence`/`boundary` fields — the prohibition on `latest` as a *selector* is load-bearing.

#### Test scenarios
- **Unit:** 18-name pass; selector-field refusal unchanged.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream F — CLAUDE.md headroom

**Attempt:** attempt_ph_f_20260801
**Hypothesis ID:** hyp_cb2d0b225a22a4b8 — sha256:cb2d0b225a22a4b84ab88db1a0d9ac7763a8bea02f8cd91d21182136ea13f513
**Root cause digest:** sha256:2bb11f0dcf05cce37fbdc201cceb8701887e9c642da9b9f9a7c99db7cda8f092

**Hypothesis:** Re-curating the overflow sections into pipeline-notes under the existing byte-budget rule will restore workable headroom.

**Root cause:** The last curation pass landed CLAUDE.md flush against its own hard cap, leaving three bytes of headroom.

### IMPL-13: Re-curate CLAUDE.md to ≥2 KB of headroom

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#13
**Case ID:** case_9d9fc78ade8e1e2db908bde2
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** ⚠️ med.
**Workstream:** F — CLAUDE.md headroom
**Model:** sonnet

#### Context
CLAUDE.md is 39,997 B against its 40,000 B hard cap. The template's own narration says a near-flush cap fires within a day of active work; the earlier incident fired at 6 bytes.

#### What to do
1. Move overflow to `docs/pipeline-notes.md` per the established curation rule (candidates: the longest Gotchas entries already summarized there; keep the pointer lines). Do not delete load-bearing facts — relocate them.
2. Target ≥2,048 bytes of headroom (rationale: the observed one-day burn at <10 B; 2 KB absorbs a normal session's Known Issues re-derivation).

#### Scope
- Files: `CLAUDE.md`, `docs/pipeline-notes.md`

#### Definition of Done
- [ ] **(record-required)** `wc -c CLAUDE.md` output pasted, ≤ 37,952 bytes
- [ ] `tests/test_claude_md_enumerations.py` and the byte-cap check stay green
- [ ] No fact deleted without a surviving pointer to its new location

#### Edge cases
- The enumeration tests pin specific CLAUDE.md content — verify which sentences are pinned before moving them.

#### Test scenarios
- **Unit:** existing enumeration/byte tests.

#### Dependencies
- Blocked by: none. Blocks: nothing. (Round-1 placement is safe: no other card edits CLAUDE.md.)

---

## Workstream G — deleted-symbol residue sweep (Round 2)

**Attempt:** attempt_ph_g_20260801
**Hypothesis ID:** hyp_ec112a612774d3b5 — sha256:ec112a612774d3b54ea0b0399e830051a034f983be112c2e57334e206c9d9869
**Root cause digest:** sha256:b71230b322a6a34017220c05d17fadf395a2a406292f1e68650199e883cc36a4

**Hypothesis:** One sweep pass driven by an explicit deleted-symbol list, recording per-symbol before and after hit counts, will align every surviving mention with the lean machinery.

**Root cause:** Deletion rounds rewrote the load-bearing prose but left docstrings, ignore rules, tombstone contents and rationale sentences naming the removed machinery.

### IMPL-15: Sweep the eleven residue sites against a deleted-symbol list

**Source:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md#15
**Case ID:** case_e12dcc08fe16ebc975933f78
**Source artifact:** art_pointer_hygiene_20260801 at git:6130083a0173754c30f28f4dc961b495a6f02f93
**Severity/Priority:** 💡 low
**Workstream:** G — deleted-symbol residue sweep
**Model:** opus

#### Context
Eleven sites survive from before the cutover: six Python docstrings/comments naming `resolve`, `recover-init`, `verify-artifact` and the deleted resolver (`lineage/cli.py:2`, `lineage/projection.py:4`, `lineage/linter.py:29`, `lineage/schema.py:597`, `lineage/ingress.py:1262`, `lineage/model.py:2368`); the dead `.review-lineage/.legacy-bootstrap.lock` ignore line; the archive tombstone's `contents` list omitting the later-added contract file; `references/quality-feedback-loop.md:159`'s inverted rationale; `references/skill-byte-budget.md`'s stale derivation (82,473 B / 17 skills vs live 68,285 B / 18); `references/start-impl-dispatch.md:349` forbidding subcommands that no longer exist; and `GIT_TREE_DIRTY:<n>` naming a count with no paths.

#### What to do
1. Build the deleted-symbol list first (from the cutover commit: `git show b6d1903 --stat` deletions + the 12-subcommand survivors); record per-symbol hit counts before the pass.
2. Fix each site: rename to surviving names; drop the dead ignore line; amend the tombstone `contents` (or move the step-3 file beside, not inside, the sealed dir — prefer amending the receipt's `contents` list with a dated note, never the archived ledger itself); rewrite the quality-feedback-loop rationale to the lean reason (git-clean admission honors `.gitignore`; caches must stay outside the tree); refresh the byte-budget derivation numbers; update the dispatch prohibition list; append the first 5 porcelain paths to `GIT_TREE_DIRTY`'s reason.
3. Re-run the count; add an absence test for the deleted-symbol list over `lineage/*.py` docstrings and `references/*.md` (excluding history/archive).

#### Scope
- Files: the eleven sites above, one new absence-test class

#### Definition of Done
- [ ] **(record-required)** per-symbol before/after hit counts pasted; after-count zero outside history/archive/CHANGELOG
- [ ] `GIT_TREE_DIRTY` reason carries up to 5 repo-relative paths; test updated (IMPL-14's rewritten assertion pins `GIT_TREE_DIRTY:1` — coordinate, it lands first in Round 1)
- [ ] Existing tests pass; linting and mypy pass

#### Edge cases
- The archived ledger is byte-for-byte sealed — only the tombstone *receipt* may gain a dated amendment; nothing under `20260731-v4/v4/` changes.

#### Test scenarios
- **Unit:** the absence test, mutation-checked on one reintroduced symbol.

#### Dependencies
- Blocked by: IMPL-2, IMPL-3, IMPL-4 (workstream A owns `start-impl-dispatch.md` in Round 1), IMPL-7/8/11 (C owns `lineage/*.py`), IMPL-1 (B owns the references it cites). Blocks: nothing.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Consumer staging contract (graph-hosting repo must ignore `.review-lineage/pending/`; bootstrap skills emit it) | IMPL-1 | `references/lineage-v4.md` + `kickstart`/`learn-project` | every future consumer repository |
| Deleted-symbol absence test (classifier + no-survivor + non-vacuous over prose) | IMPL-2 | new test class | IMPL-15 generalizes it to the full symbol list |

Cards that CREATE patterns run in Round 1; IMPL-15 (uses both) runs in Round 2.

## Execution plan

### Round 1 (parallel — 5 agents)
- **Agent 1 — Workstream A: start-impl contract chain** — IMPL-2, IMPL-3, IMPL-4, IMPL-12 — files: `start-impl/SKILL.md`, `references/start-impl-*.md`, `extended-code-review/SKILL.md`, `product-review/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_start_impl_*.py`, `tests/test_lineage_v4_routing_contract.py` — complexity: L — model: opus
- **Agent 2 — Workstream B: consumer staging contract** — IMPL-1 — files: `references/lineage-v4.md`, `references/review-ingress.md`, proposal/backlog refs, `kickstart/SKILL.md`, `learn-project/SKILL.md`, new test — complexity: M — model: opus
- **Agent 3 — Workstream C: lineage core hardening** — IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-14 — files: `lineage/git_head.py`, `lineage/cli.py`, `lineage/ingress.py`, `tests/test_lineage_v4_cli_flags.py`, `tests/test_lineage_lean_invariants.py` — complexity: XL — model: opus
- **Agent 4 — Workstream D: terminal continuation** — IMPL-5, IMPL-6 — files: `references/terminal-continuation.md`, `brain-memory/tools/terminal_continuation.py`, `tests/test_terminal_continuation_*.py` — complexity: S — model: sonnet
- **Agent 5 — Workstream F: CLAUDE.md headroom** — IMPL-13 — files: `CLAUDE.md`, `docs/pipeline-notes.md` — complexity: S — model: sonnet

### Round 2 (after Round 1)
- **Agent 6 — Workstream G: residue sweep** — IMPL-15 — requires: A, B, C merged — complexity: M — model: opus

### Round 3 (sequential) — Integration
- Full quality gates on the merged tree (unittest, ruff format+check, mypy, coverage with the cache-redirected commands), shared-reference integrity, `lint --root .` on the live ledger, resolve cross-workstream doc drift.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 5 parallel | 14 | S–XL | opus ×3, sonnet ×2 | none |
| 2     | 1 | 1 | M | opus | Round 1 |
| 3     | 1 sequential | integration | M | opus | Round 2 |

## Planning-run observations (not cards, not findings)

Recorded per Step 6 before finalization; the route for any of these that turns
out to be a defect is a scoped review's findings table, never this guide.

- **Rule discovered from code:** `ingest-review` accepts `related_case_ids`
  pointing at `verified_resolved` cases and returns `match: related` (rows 1
  and 8 of the source review) — the contract prose documents the refusal only
  for exact-fingerprint carries. Behaved correctly; worth stating in prose
  someday, not a defect.
- **Invented convention:** IDs `run_pointer_hygiene_review_20260801` /
  `art_pointer_hygiene_20260801` / `attempt_ph_{a..g}_20260801` follow the
  Step 5 round's `{prefix}_{slug}_{date}` shape; the absence of any stated ID
  format already has an open case (`case_c35caf02ea754df3a6c6afda`), so this
  run adds an observation there rather than a new row.
- **Refusals reasoned about:** none — ingress, lint and postflight all returned
  `complete`/0 on first invocation. The staging path worked because this
  repository already carries the ignore rule; consumer repositories do not
  (card IMPL-1).
- **Workaround:** none required this run.
