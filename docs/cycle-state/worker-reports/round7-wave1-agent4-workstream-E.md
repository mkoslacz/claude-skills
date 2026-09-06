*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 4, Workstream E

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_b78ed3cd-e1c`, agent `a162fb703c376fcbb`, declared `opus`/`xhigh` for tier `high`), one worktree each; its bytes are the producing commit `d405dfb`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
All gates are in. Final state verified: the three overrides survive a fresh `npm ci`, and only my three owned files are modified.

Workstream E: the audit gate — complete
Base: 222bc2c80559ababc3633dceca5b92a2a6e578ab (observed HEAD was ad535d725f7b1cf7d554490ba93410717676c511, a clean ancestor; `git merge --ff-only 222bc2c` → 222bc2c80559ababc3633dceca5b92a2a6e578ab)
Commit: not committed — orchestrator integrates

IMPL-9: OK
  Root cause/Fix: The advisory database moved under an unchanged lockfile and had opened seven advisories, not the one the card's Context names — `qs` 1158506+1158507, `fast-uri` 1158521/1158524/1158527/1158530, `stream-json` 1164823; fixed six by upgrade (`fast-uri` 3.1.5→3.1.7 in-range under ajv's `^3.0.1`, needing only a lockfile move; `qs` 6.15.3→6.16.0 via a third `overrides` entry, because express@4.22.2 and body-parser@1.20.6 both cap it at `~6.15.1` and both are already the newest in their lines) and the seventh by a reviewed dated exception, after measuring that its only fixed versions break the consumer.
  Reading re-run: `npm audit policy accepted 1 advisory paths with 1 approved exceptions.` / `policy check exit 0` (run from the repository root, Node 22 at `/usr/local/opt/node@22/bin`, on a fresh `npm ci` tree — the published block's own order; value at emission was `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3) — audit read from …/audit.raw.json (exit 1)`, which I reproduced verbatim before changing anything)
  DoD: 5/5 | Tests: 0 new | Files: `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `design-prototype/tools/quality/npm-audit-policy.json`

Why the exception path was taken for `stream-json` (card step 2, measured not assumed): advisory 1164823 covers `<=3.4.0`, so every 1.x and 2.x is vulnerable and only 3.5.0/3.6.0 are fixed. Both fixed versions ship an `exports` map (`"./*": "./src/*"`) that performs no extension resolution, and firebase-tools requires four deep subpaths — `stream-json/filters/Filter`, `/filters/Pick`, `/streamers/StreamObject`, `/streamers/StreamArray`. I installed 3.6.0 in a throwaway directory and probed: `stream-json` itself resolves, all four deep requires fail `MODULE_NOT_FOUND`. `firebase-tools@15.29.0` (newest) still declares `stream-json ^1.7.3`, `express ^4.16.4`, `body-parser ^1.19.0`, so bumping the direct dependency lifts nothing, and npm's only offered fix is the semver-major downgrade to `firebase-tools@10.1.1` — the case the card's edge case flags. Exception carries id `1164823`, owner `tooling-quality`, exact path `node_modules/stream-json`, the reason above, `reviewed_at: 2026-09-06`, `expires: 2026-12-06`. `npm audit fix --force` was never run. The `uuid ^11.1.1` override is untouched, per step 3.

Gates: each run once per tree state, each as its own command with its own exit status
- `npm run test` — exit 0 — `# tests 379 # pass 374 # fail 0 # skipped 5 # duration_ms 123794.958222`
- `npm run test:coverage` — exit 0 — `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":379,…,"evidence_bytes":103174}`
- `npm run format:check` — exit 0 — `All matched files use Prettier code style!`
- `npm run lint` — exit 0 — no diagnostics
- `npm ci` (new manifest+lockfile pair, published block's first step) — exit 0 — `added 956 packages, and audited 957 packages in 57s`
- `python3 -m ruff format --check .` — exit 0 — `209 files already formatted`
- `python3 -m ruff check .` — exit 0 — `All checks passed!`
- `python3 -m mypy` — exit 0 — `Success: no issues found in 23 source files`
- `tools/skill_payload_budget.py` not run — no `*/SKILL.md` changed

Changed paths: `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `design-prototype/tools/quality/npm-audit-policy.json`
Terminal state: complete
Workspace closeout:
```
 M design-prototype/tools/package-lock.json
 M design-prototype/tools/package.json
 M design-prototype/tools/quality/npm-audit-policy.json
```
Deviations:
1. **Scope was larger than the card's Context states, and the DoD is what settles it.** The Context names advisory 1158506 alone; the tree carried seven across three packages, and `check-npm-audit.js` refuses every unapproved one, so "carries no unapproved advisory" required all seven. `fast-uri` and the second `qs` advisory (1158507) were never named in any of the three source findings.
2. **`qs` was fixed by an `overrides` entry, not a version bump.** The card admits "its transitive `qs` through the lockfile"; `~6.15.1` in express@4.22.2 and body-parser@1.20.6 makes 6.16.0 unreachable otherwise, and both are `latest-4`/`latest-1.x`. This follows the manifest's own established pattern, and the `//overrides` comment was extended with the reason and its removal condition. I probed `qs@6.16.0` directly: `parse`/`stringify`/`formats` unchanged, and express and body-parser both load against it.
3. **The first `npm run test` was a bound-kill, not a verdict, and I re-ran it once.** It exited 1 with a single failure — `the local coverage package command emits independently verifiable explicit and default receipts`, `duration_ms: 300024`, error `the nested coverage command exceeded its 300000 ms budget and was stopped` — while host load averaged 5–6 from the parallel wave-1 agents, total 306,883 ms against round 5's 135,943 ms for the same suite. Standalone `npm run test:coverage` finished its child in ~30 s. The re-run returned 0 with `# fail 0` in 123,794 ms. Per the protocol a bound-kill is not a gate failure, so the re-run was to obtain a verdict, not to reconfirm one.
4. `python3 -m ruff format --check .` was issued twice: the first used `${PIPESTATUS[0]}` behind a pipe, which is empty in zsh (`$pipestatus` is the zsh name), so it produced no exit-status reading at all. The second, unpiped, is the reading of record.

Blocked: No card blocker.

Two observations for the integration writer, both outside my owned files:
- `CLAUDE.md:557` reads "audit-policy exceptions remain reviewed and empty by default." The shipped policy now carries one reviewed exception, so that sentence is stale in substance. I do not own `CLAUDE.md` and did not touch it. (`CHANGELOG.md:768`'s `"exceptions": []` mention is historical for an earlier release and needs nothing.)
- Ten `design-prototype-node-coverage-*` directories are stranded under `$TMPDIR`, most predating this session; the bound-kill path documents that it deliberately leaves its own behind for inspection. One is from my first `npm run test`. An `rm -rf` on them was refused by the sandbox, so none were removed.

Two hazards checked and clear: no test pins the overrides block, the `//overrides` comment, or the live policy file — `tests/` reads only `engines` from this manifest, and `test/quality/npm-audit-policy.test.js` deliberately uses fixture policies (`docs/pipeline-notes.md` records why). No `*/SKILL.md` was touched, so the payload budget is unmoved.
```
