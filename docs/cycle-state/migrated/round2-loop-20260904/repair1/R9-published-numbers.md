# R9-published-numbers — repair round 1 note

**Workstream:** R9-published-numbers
**Cards:** IMPL-19
**Guide:** `/Users/botmateusz/workspaces/claude/claude-skills/docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
**Verification consumed:** `/Users/botmateusz/workspaces/claude/claude-skills/docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
**Base:** `51ef0356816d40529305eb813971adf33ca52c94` (worktree
`/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_9c42ab6d-952-9`)
**Outcome:** `partial` — no repository change was owed or made; the one unmet bullet is
operator-side and cannot be met by any agent. Tree left clean, no commit.

---

## IMPL-19 — Say what the release gate is while CI has never executed, and get the billing question answered

### The bullet that was unmet

Verification `…-verify-report-20260903-2044.md` §`IMPL-19`, DoD bullet **6 of 7**:

> The implementation report carries the operator's decision answer and the billing read's exit
> status verbatim

measured **NOT MET (half)**: the billing half was present and verbatim in the round's implementation
report, the operator's answer to the card's `Decision needed` was absent, and that report itself said
so — *"the operator's own words on the card's `Decision needed` never reached the round"*. Bullets
1–5 and 7 were `MET`.

### What I changed

**Nothing in the repository.** The unmet half is not a repository defect and has no repository
repair:

- The card's `Decision needed` asks whether the operator will run `gh auth refresh -h github.com -s
  user`, and whether they accept the local block as the written promise until then. The card's own
  text concedes the point: *"the billing half cannot proceed without the scope grant, which only the
  operator can perform."*
- No operator answer exists at my base. I read both decisions reports that landed since the
  verification — `docs/audits/operator-decisions-20260903-0839.md` and
  `docs/audits/operator-decisions-20260904-0055.md`. Neither carries it; the three `landed` rows in
  the latter close unrelated findings.
- The question has already been filed where the graph can see it, by another card
  (`merged-review-v6…#IMPL-26`):
  `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md#OP-01` is verbatim
  IMPL-19's billing question, carries three costed options, and its `State` is `reviewed` with
  `Next: /guide-me`. So the *repairable* half of IMPL-19's operator gap was already done before this
  round started; what is left is the operator's own turn.
- I did not manufacture an answer. An agent's inference, or another agent's message, is not the
  operator's decision.

Two things I re-derived rather than repaired, and one I deliberately left alone, are below.

### Numbers re-derived at MY base (nothing copied from guide or verification)

The card note warned that `CLAUDE.md`, `AGENTS.md` and `README.md` were rewritten a few commits ago.
They were — by `18ede85` (`feat: raise the skill payload target to 37,000 B`). Every figure below was
read fresh at `51ef035`.

| What | Command run at my base | Result |
|---|---|---|
| Billing read exit status | `gh api /users/mkoslacz/settings/billing/actions` | exit `1` |
| Billing read stdout | same | `{"message":"Not Found","documentation_url":"https://docs.github.com/rest/billing/billing#get-github-actions-billing-for-a-user","status":"404"}` |
| Billing read stderr | same | `gh: Not Found (HTTP 404)` / `gh: This API operation needs the "user" scope. To request it, run:  gh auth refresh -h github.com -s user` |
| Active token scopes | `gh auth status` | `'gist', 'read:org', 'repo', 'workflow'` — no `user` scope, so the 404 is the scope refusal and not a billing measurement |
| Card `Read how` (CI successes) | `gh api 'repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=20' --jq '[.workflow_runs[]\|select(.conclusion=="success")]\|length'` | `0` |
| Newest `tests.yml` run | `gh api 'repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=5' --jq '.workflow_runs[]\|{id,conclusion,created_at,updated_at}'` | id `33556492820`, `failure`, `created_at == updated_at == 2026-09-01T20:38:22Z` |
| That run's job count | `gh api repos/:owner/:repo/actions/runs/33556492820/jobs --jq '.total_count'` | `0` |
| Published commit ref in all three docs | `git cat-file -e 18ede85` | resolves — `18ede85 feat: raise the skill payload target to 37,000 B` |

**Consequence for the published promise.** The gate-region sentence
*"is the release gate until a `tests.yml` run reports `jobs.total_count > 0`"* is still **true** at my
base: the newest run is 8 days newer than the reading the verification saw, and it still concludes
`failure` in its own creation second with `jobs.total_count: 0`. No published number in my file set is
stale, so DoD bullets 1–2 needed no edit rather than being assumed to hold.

**Left alone, and why.** `CLAUDE.md`'s Current-state CI paragraph still says *"Re-measured 2026-08-25
…: 0 of the newest 20 runs succeeded, latest `2026-08-25T17:32:48Z`"*. My fresh reading makes the
latest run `2026-09-01T20:38:22Z`. That line is **not stale**: it is explicitly dated and attributed
to `code-review-report-v15.md#CR-01`, so it is a historical measurement rather than a live claim, and
it is outside IMPL-19's `What to do` steps 1–4 and outside every DoD bullet. Editing it would broaden
scope and collide with siblings that also own `CLAUDE.md`. Flagged here instead of changed.

### Bullets 1–5 re-measured at my base (they moved under `18ede85`; they still hold)

- Release-gate prose present in all three gate regions: `CLAUDE.md:300-303`, `AGENTS.md:103-106`,
  `README.md:214-217`; each names `jobs.total_count > 0`, `gh api
  repos/:owner/:repo/actions/workflows/tests.yml/runs`, and rejects
  ``never whole-account `gh run list` `` by name.
- `release_gate_defects(root)` → `{}` (empty), read live from `tests/test_version_consistency.py`.
- `read_gate_blocks(root)` → all three fences share one SHA-256 prefix `fab0c3643c256d49`, so the
  bash fence is byte-identical across the three (DoD 4).
- `python3 -m unittest tests.test_version_consistency -v` → exit `0`, `Ran 33 tests in 0.352s`, `OK`;
  `test_every_gate_document_states_the_release_gate` `ok` and
  `test_every_documented_gate_block_copy_is_identical` `ok`.
- `.github/workflows/tests.yml` untouched: `git log --oneline -1 -- .github/workflows/tests.yml` →
  `8a7bdd5 guard session learning emission and ingestion`, unrelated and earlier (DoD 5).

### Mutation applied, and the MEASURED reddened set

The guard for bullets 1–3 had to be re-measured rather than inherited: its subject documents were
rewritten by `18ede85` after the verification measured them, so a green reader at my base proves
nothing until something is made to redden it. The earlier sample reached only two of the three
documents; this one reaches all three, so per-document coverage is measured rather than argued.

Runner: `python3 tools/probe_runner.py --root . --json --spec <scratchpad>/impl19-probes.json`
→ exit `0`. Command under each probe: `python3 -m unittest tests.test_version_consistency`.
Raw JSON: `<scratchpad>/impl19-probe-result.json`.

| Probe | Target | old → new | Predicted | **MEASURED reddened** | Verdict |
|---|---|---|---|---|---|
| `IMPL19-R1` | `README.md` | ``is the release gate until a `tests.yml` run reports `jobs.total_count > 0`.`` → `is one of several checks.` | `test_every_gate_document_states_the_release_gate` | `test_every_gate_document_states_the_release_gate` | `match` |
| `IMPL19-R2` | `AGENTS.md` | ``never whole-account `gh run list` `` → `and any other command` | `test_every_gate_document_states_the_release_gate` | `test_every_gate_document_states_the_release_gate` | `match` |
| `IMPL19-R3` | `CLAUDE.md` | ``is the release gate until a `tests.yml` run reports `jobs.total_count > 0`.`` → *(deleted)* | `test_every_gate_document_states_the_release_gate` | `test_every_gate_document_states_the_release_gate` | `match` |

Counters: `groups_planned 3`, `groups_matched 3`, `groups_skipped 0`, `baselines_measured 3`,
`baselines_inherited 0`, `mutation_actions 3`, `restorations_verified 3`, `errors []`,
`fail_stop.triggered false`, `success true`. Baseline `Ran 33` green before each of the three
mutations; `observed_discrimination true` on every member.

**Restore proof — byte-identical.** SHA-256 before the probes and after them, identical on all four
files in the card's scope:

```
b675a084893bfb2e4b65bfcfeff267262dea49325841deff652d7c50dd8dbc32  CLAUDE.md
f11d84d5f492e7c9738f5348f1e2274c797709b98235e6eace80b7f70bc322e7  AGENTS.md
f9c0270706f0ab788241daab39fcfbcac6cf3df565b496ef06a991fa01c25400  README.md
4007d6ffdd534db918fbacdb6db69532a5ab6652cb41b055e8db83d606820616  tests/test_version_consistency.py
```

`restore_verified: true` on all three probes, and `git status --porcelain` prints nothing after the
run.

### Bullet that cannot be met, and why

**DoD 6, operator half.** It requires the operator's own words answering the card's `Decision
needed`. No agent can supply them: widening a GitHub token's scope is an operator action, and an
inference or another agent's message is not consent. The half that *is* mine is delivered above,
freshly measured (exit `1`, the 404 body, both stderr lines, and the token-scope reading that
explains the 404) — and the card is explicit that a `404` naming the missing scope is *"a recorded
non-measurement, not a pass"*, so I record it as exactly that.

`IMPL-19` therefore stays `partial` at 6 of 7. It becomes closable the moment
`docs/audits/operator-findings-20260904-0055-open-operator-decisions.md#OP-01` is answered through
`/guide-me` and the answer is written into an `operator-decisions-*.md` row; nothing else is blocking
it.

### Gates run (once each, at this tree state)

- `python3 -m unittest tests.test_version_consistency -v` → exit `0`, `Ran 33`, `OK`.
- `python3 tools/probe_runner.py …` → exit `0`, three `match` verdicts.
- Not run, by instruction: `tools/concurrent_test_run.py` and the coverage floors.

### Receipt

- Owner: `worker:R9-published-numbers`
- Cards: `IMPL-19`
- Owned changed paths: **none** (empty set)
- Collector status: `no-op`
- Final HEAD: `51ef0356816d40529305eb813971adf33ca52c94`
- Workspace closeout: `git status --porcelain` empty
