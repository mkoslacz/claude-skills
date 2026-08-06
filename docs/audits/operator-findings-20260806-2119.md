# Operator findings — the refresh template publishes twice, and the skill says it publishes once

**Toolkit version:** 6.1.0
**Generated:** 2026-08-06 21:19
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `design-prototype/templates/prototype-refresh.yml`, `design-prototype/SKILL.md`, `tests/` at `f140905`

Five findings, one root cause. The operator raised this as a systemic defect in a shipped template
rather than as a local incident, and measuring it against the tree confirms that framing: the
template is copied byte-for-byte into every prototype this skill publishes, so the defect is in the
artifact the skill *ships*, not in any one repository that received it.

**The root cause is an architecture choice made in `bc1f901`** (`feat(prototype): add self-refresh
pipeline`): the refresh workflow regenerates derived artifacts and then **commits and pushes them to
the published branch**. With Pages served from that same branch — which `SKILL.md:394` instructs —
one human push produces two publications.

The GitHub Actions/Pages incident of 2026-08-06 made this visible. It did not cause it.

Severity note, stated rather than assumed: none of these is ❌ crit. Nothing is lost, no credential
is exposed, and the artifact that reaches the reader is correct — it is published twice, from a
branch the workflow writes to with more permission than the job needs. What raises OP-01, OP-02 and
OP-04 to ⚠️ med. is **reach**: every prototype generated from this skill carries the same YAML.

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ⚠️ med. | `design-prototype/templates/prototype-refresh.yml`, `design-prototype/SKILL.md` | **One screen change publishes GitHub Pages twice, and the skill claims the opposite in its own words.** `templates/prototype-refresh.yml:87-88` runs `git commit -m "chore(prototype): refresh generated artifacts [skip ci]"` followed by `git push` into the branch the workflow was triggered from, and `SKILL.md:394` tells the operator to serve Pages from `main / root`. The sequence is therefore: a human pushes a screen → Pages deployment #1 → the refresh workflow runs → the bot pushes → **Pages deployment #2**. `SKILL.md:602` states the principle this violates verbatim: "**One round = one deploy = one regenerated `.fig`**". The three guards the skill tells the operator to keep intact — `paths-ignore` (`:12-20`), `[skip ci]` in the commit message (`:87`) and `concurrency` (`:26-28`) — are all guards against **the refresh workflow re-triggering itself**, and the skill's own comment at `:10-11` says exactly that. None of them touches the Pages build: with classic branch-served Pages the publication is GitHub's built-in `pages-build-deployment`, not an Actions workflow this repository authors, so a `[skip ci]` token in a commit message does not suppress it and `paths-ignore` on the refresh workflow's own `on.push` filter is irrelevant to it. The defect is architectural: a workflow that publishes by **writing to the published branch** cannot deduplicate its own deployment, whatever guards it carries. The fix is to stop writing to the branch at all — regenerate, package, and hand the package to `actions/deploy-pages`, so the artifact is produced and published in one process from one trigger. |
| OP-02 | ⚠️ med. | `design-prototype/templates/prototype-refresh.yml` | **The template grants `contents: write` to a job whose only reason to hold it is the behaviour OP-01 removes, and it packages nothing, so the question of what would be published has never been answered.** `:23-24` is `permissions: contents: write` — repository write, granted to every prototype this skill ships. The three permissions a Pages-publishing job actually needs (`contents: read`, `pages: write`, `id-token: write`) appear nowhere, nor does an `environment: github-pages`, nor `actions/upload-pages-artifact`, nor `actions/deploy-pages`. Because the workflow publishes by committing, it has never had to decide **what belongs in a published package** — and the checkout it works in contains `.git` (with `fetch-depth: 0`, the *entire* history) and `tools/node_modules` after `npm ci` at `:46-48`. Any move to artifact-based publishing that does not settle this ships the build toolchain and the full Git history to a public URL. This is not a consequence of OP-01's fix; it is a decision OP-01's fix forces, and it is worth its own finding so it cannot be treated as incidental packaging detail. |
| OP-03 | 💡 low | `design-prototype/templates/prototype-refresh.yml`, `design-prototype/SKILL.md` | **The generated `.fig` has no delivery contract that survives removing the second push.** Today the `.fig` reaches the reader by being committed to the published branch (`:75-77` sweeps `*.fig` into the bot commit) and fetched from it — which is precisely the mechanism OP-01 removes. `SKILL.md:602` promises "one regenerated `.fig`" per round and `PHASE 9` promises the two deliverables are "one URL and one `.fig`", so silently dropping it is a regression against a stated deliverable, not a simplification. Two routes exist and the skill must name one: publish it inside the Pages package so it has a stable URL beside the hub, or emit it as a workflow artifact with a retention window the skill states. What it must never be is a second push to the branch Pages serves — that reintroduces OP-01 through the one file the round exists to regenerate. Low rather than medium because the deliverable is recoverable by hand from any run; the finding is that the contract is unstated, not that the file is unobtainable. |
| OP-04 | ⚠️ med. | `tests/`, `design-prototype/templates/prototype-refresh.yml` | **Nothing in this repository reads the shipped workflow template, so its YAML is unparsed and a self-push can be reintroduced without reddening anything.** `grep -rln "prototype-refresh" tests/ design-prototype/tools/test/` returns exactly one file, `tests/test_design_prototype_stakeholder_loop.py`, which loads the template as text for unrelated assertions — no test parses it as YAML, and none asserts anything about its `permissions`, its jobs, or the absence of `git push`. A template that is copied verbatim into every generated prototype is the highest-reach artifact this skill ships and it is the one with no contract test. This is the shape `CLAUDE.md` records as "text that ships with no guard at all — the weakest shape and the easiest to miss because there is nothing to probe". After OP-01 lands the exposure inverts: the removed self-push is exactly the kind of change a later author restores "to fix the missing `.fig`", and without an assertion the restoration is invisible. |
| OP-05 | 💡 low | `design-prototype/SKILL.md` | **Every prototype already published carries the old template, and the skill offers them no route to the new one.** `SKILL.md`'s workshop mode covers re-running the skill on an existing prototype, and `PHASE 9`'s refresh section covers a first-time copy of the template — neither covers replacing a template already in `.github/workflows/`. The migration is not a file copy: the operator must also change the Pages source from branch-served to GitHub Actions, and a prototype whose repository settings still say `main / root` will keep publishing from the branch while the new workflow uploads an artifact nobody serves — a silent no-op that reads as a broken deploy. Low because it affects only prototypes already generated and is a documentation gap rather than a defect in the artifact; it is here because omitting it turns a correct fix into a support burden. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-2119.md#OP-01` | whether the shipped template writes to the branch it is triggered from, and whether the skill still claims three guards deliver one deployment | `grep -cE "git (commit\|push)" design-prototype/templates/prototype-refresh.yml`, and read `design-prototype/SKILL.md`'s refresh section for the "three loop guards" claim against `:602`'s "One round = one deploy" | **2** matching lines (`:87` `git commit`, `:88` `git push`); the skill instructs Pages from `main / root` at `:394`, asserts one-deploy-per-round at `:602`, and tells the operator to keep the three loop guards intact — a claim no guard supports for the Pages build |
| `docs/audits/operator-findings-20260806-2119.md#OP-02` | the template's permission block, and whether it builds a Pages package at all | `grep -n "permissions:" -A3 design-prototype/templates/prototype-refresh.yml` and `grep -cE "upload-pages-artifact\|deploy-pages\|environment:" design-prototype/templates/prototype-refresh.yml` | `permissions:` is `contents: write` and nothing else (`:23-24`); **0** occurrences of any Pages action or `environment:`; `.git` is present at full depth (`fetch-depth: 0`, `:38`) and `tools/node_modules` after `npm ci` (`:48`), with no rule excluding either from anything published |
| `docs/audits/operator-findings-20260806-2119.md#OP-03` | how the generated `.fig` reaches a reader | `grep -n "fig" design-prototype/templates/prototype-refresh.yml` for its delivery path | the `.fig` reaches the reader **only** by the bot commit — `:19-20` exempt it from re-triggering and `:75-77` sweep `*.fig` into the pushed commit; there is no artifact upload and no published-package path, so removing the push removes the only delivery route the template has |
| `docs/audits/operator-findings-20260806-2119.md#OP-04` | whether any test parses the shipped workflow template or constrains its contents | `grep -rln "prototype-refresh" tests/ design-prototype/tools/test/` and, in whatever it returns, `grep -c "yaml\|safe_load"` | **1** file matches (`tests/test_design_prototype_stakeholder_loop.py`), reading the template as text for unrelated assertions; **0** tests parse it as YAML and **0** assert anything about `permissions`, jobs, or the presence of `git push` |
| `docs/audits/operator-findings-20260806-2119.md#OP-05` | whether the skill tells the operator of an existing prototype how to move to the new template and Pages source | `grep -n "migrat" design-prototype/SKILL.md` | **0** matches — no migration instruction exists anywhere in the skill, and the Pages-source change the migration requires is a repository setting no file in the prototype can carry |

## Notes for whoever plans this

- **The deliverable is one architecture, not five patches.** OP-01 through OP-03 are one workflow
  rewrite: `checkout → setup → npm ci → node tools/refresh.js → assemble the package →
  upload-pages-artifact → deploy-pages`, with `contents: read`, `pages: write`, `id-token: write`
  and `environment: github-pages`. Planning them as separate cards in separate rounds would put
  several agents in one YAML file, which is the merge case the execution plan exists to prevent.
  OP-04 and OP-05 are genuinely separable — a test suite and a documentation route.
- **The package's contents are a decision, not a default.** Name what goes in. The screens, the hub,
  the review pages, the generated `changelog.json`, `usecases.built.json`, `docs/usecases*`, the
  previews and the `.fig` are candidates; `.git`, `tools/`, `tools/node_modules` and `research/` are
  not. Prefer an explicit include list over an exclude list — an exclude list silently ships the
  next directory someone adds.
- **`fetch-depth: 0` must stay.** `build-changelog.js` refuses a shallow history rather than
  publishing a truncated changelog that looks complete (`:36-37`). That is a deliberate rule and the
  rewrite must not trade it away to make packaging easier; exclude `.git` from the *package* instead.
- **The fork and protected-branch branch at `:62` disappears with the push.** Its condition
  (`github.event.repository.fork == false && github.ref_protected == false`) exists only to avoid a
  red job where the token cannot write. An artifact-based deploy has no such failure mode, so the
  condition should go rather than be carried forward — but say so in the report, because deleting a
  guard silently is how the next reviewer files a finding about it.
- **A YAML contract test needs a YAML parser.** Check what this repository already has before adding
  a dependency: `markdown-it-py` is the only runtime dependency and it was added deliberately, with
  a documented install step and a warning in `install.sh`. A second one is a decision of the same
  weight, and a text-level assertion over the template may be sufficient for what OP-04 actually
  needs — say which was chosen and why.
- **The skill's version is a deliverable of this work.** The operator's instruction is explicit: bump
  it and describe the change as a repair of a defective publishing architecture, not as a local
  exception. `templates/prototype-refresh.yml` is shipped byte-for-byte, so every prototype generated
  before the fix has the old one — which is what OP-05 is about.
- These five findings are **not** planned by
  `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039.md`,
  which was committed before they were raised. They need cards in the next planning round.

## Handoff
- Source: `operator request`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`
- State: `reviewed`
- Evidence: `f140905` — `design-prototype/templates/prototype-refresh.yml:23-24` grants `contents: write`; `:87-88` commit and push to the triggering branch; `design-prototype/SKILL.md:394` serves Pages from `main / root` and `:602` asserts one deploy per round; `grep -rln "prototype-refresh" tests/` returns one file, which parses no YAML; introduced in `bc1f901`
- Next: `/impl-guide docs/audits/operator-findings-20260806-2119.md`
