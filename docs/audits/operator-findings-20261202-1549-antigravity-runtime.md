# Operator findings — Antigravity (`agy`) runtime support: mapped Google models, a refused protected boundary, and an install target

**Generated:** 2026-12-02 15:49:38
**Toolkit version:** 16.12.63
**Source:** Mateusz's 2026-12-02 request to make the skills work under Antigravity with a stated model mapping, his earlier request to add an agy install to the next release, and his same-day amendment answers 1–5, all relayed verbatim by the coordinator's brief `…/c30-next-20261116/agy/brief.md` and its follow-up message (E-01, E-02, E-03). Promoted without a separate specification round, because the brief runs in continuous mode and fixes the coordinator defaults this report records (E-02).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, read at `03bbb8c772374264506d461751e386044dede8bb` (16.12.63)

The skills do not run usefully under Antigravity today. `references/runtime-execution.md` Step 1 and Step 2 name Claude Code and Codex and leave "any other runtime" to live enumeration (E-05), so an agy session has no way to turn a card's tier into an agy model. The protected delivery tools accept only `claude-code` and `codex` (E-06), so an agy orchestrator that reaches them fails on an argparse choice that names no route. `install.sh` links into `~/.claude/skills` and `~/.codex/skills` only, and the operator linked 31 skills into `~/.gemini/config/skills` by hand (E-04, E-07).

- **OP-01: run the skills under agy at the operator's mapped models.** One code-owned mapping, a runtime adapter reference, and a protected-step boundary that refuses by name before any dispatch.
- **OP-02: an Antigravity install target.** `install.sh` links each skill into `~/.gemini/config/skills/<skill>` when agy is installed; `uninstall.sh` removes those links.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | "daj obsluge antigravity w skillach bo teraz nie dziala" | E-01, E-05, E-06 | OP-01 |
| B-02 | "wszystko na opus na neon, fable na carbon, haiku na hydrogen, sonnet na neon, zachowujemy takie same efforty (chyba ze nie mapuje sie 1:1 to dobierz)" | E-01, E-08 | OP-01 |
| B-03 | Amendment 1: Sonnet takes Neon one effort level below Opus's level for the same effort, floor `low` | E-03, E-08 | OP-01 |
| B-04 | Amendment 2: under agy only Google models, never the `claude-*` IDs agy also lists | E-03, E-08 | OP-01 |
| B-05 | Amendment 3: full protected delivery under agy is a follow-up cycle; this change keeps the boundary, worded as "not yet supported under Antigravity (planned: an agy launch and record adapter)" | E-03, E-06, E-10 | OP-01 |
| B-06 | "dodaj tez do kolejnego releasu instalacje do antigravity (agy)"; amendment 4 keeps it in scope | E-01, E-03, E-04, E-07 | OP-02 |
| B-07 | "jak sie nie zgadzasz to daj znac z czym i zaproponuj zmiane" | E-08, E-09 | disposition: `## Conflicts` C-01..C-03 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | the coordinator's brief `…/c30-next-20261116/agy/brief.md`, section "Operator request" | Mateusz's two requests, quoted verbatim in B-01, B-02 and B-06 | observed | B-01, B-02, B-06, B-07 |
| E-02 | operator | the same brief, "Coordinator defaults" 1–4 | Continuous mode: a code-owned mapping in `tools/agy_models.py`, an on-demand `references/antigravity-runtime.md` with one pointer from `runtime-execution.md`, a refused protected boundary through the existing runtime choice, and an install target. These are coordinator defaults for Mateusz's review | observed | all rows |
| E-03 | operator | the coordinator's follow-up message, "The operator amended the brief (Mateusz, 2026-12-02, answers 1-5)" | (1) Sonnet one Neon level lower, floor `low`; (2) Google models only; (3) protected delivery is a follow-up cycle, refusal worded "not yet supported"; (4) the install target stays in scope | observed | B-03..B-06 |
| E-04 | local | `ls -la ~/.gemini/config/skills` on mac-mini-bot, as recorded by the brief | 31 hand-made links `<skill> -> /Users/botmateusz/workspaces/claude/claude-skills/<skill>`; agy 1.5.22 at `~/.local/bin/agy` | observed | B-06 |
| E-05 | local | `references/runtime-execution.md` `## Step 1 — detect the runtime` and `## Step 2 — map the reasoning tier` at `03bbb8c7` | Step 1's worked examples are Claude Code and Codex; "any other runtime exposes its own equivalents, and this file names none of them". Step 2's table row "any other" applies "the equivalent per-agent selectors" | observed | B-01 |
| E-06 | local | `grep -n 'choices=' tools/round_close.py tools/wave_driver.py tools/protected_runtime_record.py` at `03bbb8c7` | `report-kit`, `report-route`, `launch-outcome` take `--runtime {claude-code,codex}`; `protected_runtime_record.py --runtime` takes the `ADAPTERS` keys; `wave_driver.py prepare` and `codex_wave.py` take a free `--orchestrator-runtime`; `launch-verify` takes none; `round_close.py terminal` reads its runtime from the context JSON | observed | B-01, B-05 |
| E-07 | local | `install.sh` and `uninstall.sh` at `03bbb8c7` | Targets `~/.claude/skills` and `~/.codex/skills`, each skippable; a real directory in a slot is skipped, a regular file in a slot makes `ln -s` fail under `set -e` | observed | B-06 |
| E-08 | runtime | `agy models` on mac-mini-bot, saved as `…/agy/agy-models.txt` | 20 data rows `<id>\t<label>`: Neon low/medium/high/xhigh, Carbon low/medium/high, Hydrogen low/medium/high/xhigh, three orchestrator IDs, and `claude-opus-5-5-{low,medium,high}`, `claude-sonnet-5-5-{low,medium,high}`. The effort is part of the ID | observed | B-02..B-04 |
| E-09 | local | `references/runtime-execution.md` `## Advisory calibration` at `03bbb8c7` | `standard` default is Sonnet 5.5 at `high`, promoted Opus 5.5 at `high`; `high` is Opus 5.5 at `high` (planning `max`) or Fable 5.1 at `xhigh`/`high`; `economy` is Haiku 5.5 at `low` or Sonnet 5.5 at `low` | observed | C-01, C-02 |
| E-10 | local | `~/.gemini/antigravity-cli/builtin/skills/native_swarm/SKILL.md` | agy's sub-agent surface is `swarm{action:"add", name, brief, model, workspace}`; `workspace:"share"` or `"branch"` isolates an author. "Run every worker on your own model … The exception is the user: if they ask for a different model … use exactly the model they asked for." No Claude Code `Workflow` transcript exists | observed | B-05, OP-01 |
| E-11 | runtime | the two `## Expected effects` readings, run in a clean clone at `03bbb8c7` and in a clone with the candidate patch applied | OP-01 prints `1 0 1` at `03bbb8c7` and `16 0 0` with the patch. OP-02 prints `1 0 1` and `5 0 0`. With the patch's protected callers reverted, 9 of the 16 OP-01 tests fail; with `install.sh`/`uninstall.sh` reverted, 4 of the 5 OP-02 tests fail | observed | OP-01, OP-02 |

Web: skip. Every material claim is a local or runtime reading on this host (E-04..E-11).

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | B-02's "sonnet na neon" with kept efforts versus E-09: Sonnet `high` (standard default) and Opus `high` (standard promoted) would both resolve to `gemini-4-neon-high`, so the promoted rung and the retry ladder would buy nothing | the standard tier's two rungs | Resolved by the operator's amendment 1 (E-03): Sonnet steps one Neon level down, so standard default is `gemini-4-neon-medium` and promoted `gemini-4-neon-high` | resolved |
| C-02 | B-02's kept efforts versus E-08: Carbon has no `xhigh`, no line has `max` | the `high` tier's Fable `xhigh` and planning `max` | "chyba ze nie mapuje sie 1:1 to dobierz": the strongest offered level at or below, so Neon/Hydrogen `max→xhigh`, Carbon `xhigh→high`, `max→high`, recorded as Step 2 degradation | resolved |
| C-03 | B-01's "obsluga w skillach" versus E-06, E-10: protected delivery needs Workflow transcripts or Codex native records, which agy does not produce | which skills work under agy in this change | Amendment 3 (E-03): protected steps refuse by name and route to a Claude Code or Codex session; the agy launch and record adapter is a follow-up cycle | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | The `gemini-4-` ID prefix stays stable for the life of this mapping | E-08 | `resolve --models-file` refuses an absent ID by line and effort, so a renamed generation is a named refusal, not a silent fallback | no | non-material |
| A-02 | An agy session passes `antigravity` as the runtime value at a protected entry point because `references/antigravity-runtime.md` tells it to | E-02 | the adapter reference names each entry point and the value; the refusal itself is tested per entry point | no | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | the brief names the repository and head | exact target `03bbb8c7` (16.12.63) | not-triggered |
| G-ACCEPTANCE | E-11 | each OP has a structural unittest reading run at `03bbb8c7` and on the candidate patch, with revert controls | cleared |
| G-REFERENCE | E-01..E-03 | the requests and amendments reached this run through the coordinator's brief and message | cleared |
| G-INJECTION | E-04, E-08, E-10 | no read content addressed the author; agy conversation stores were read for schema only | not-triggered |
| G-CONFLICT | C-01..C-03 | all resolved | cleared |
| G-EVIDENCE | A-01, A-02 | non-material | not-triggered |
| G-WEB | E-04..E-11 | Web: skip | not-triggered |
| G-DECISION | E-02, E-03 | the mapping, amendment 1–4 and the coordinator defaults 1–4 of the brief, for Mateusz's review | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | runtime | Under Antigravity no skill can resolve a card's tier to an agy model, and the protected delivery tools refuse `antigravity` only as an argparse choice that names no route (E-05, E-06). Requested outcome: `tools/agy_models.py` owns the operator mapping (`opus→neon`, `sonnet→neon` one level lower with floor `low`, `fable→carbon`, `haiku→hydrogen`; an effort a line lacks takes the strongest offered level at or below it; Google IDs only; an ID absent from a live `agy models` listing refused by line and effort), with `resolve` and `table` commands; `references/antigravity-runtime.md` gives detection, the `swarm add` launch call, Step 2 resolution and the boundary, reached by one conditional line in `runtime-execution.md` Step 1; and `/start-impl` writer waves, `report-kit`/`report-author` signing, `launch-verify` and the protected verifier, the protected outcome owner and the terminal owner refuse `antigravity` before any dispatch with `ANTIGRAVITY_PROTECTED_STEP: … not yet supported under Antigravity (planned: an agy launch and record adapter); run this step from a Claude Code or Codex session …` |
| OP-02 | low | install | `install.sh` has no Antigravity target, so the 31 skill links in `~/.gemini/config/skills` are hand-made (E-04, E-07). Requested outcome: when `agy` is on `PATH` or `~/.gemini/config` exists (and `SKIP_ANTIGRAVITY` is unset), `install.sh` links each skill into `~/.gemini/config/skills/<skill>` idempotently, each skill's `references` link resolving through it, replaces its own existing link and refuses to overwrite a non-symlink file or directory; `uninstall.sh` removes those links. Tests use a temporary `HOME` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-01` | Three values: the tests run, failures and errors of `tests.test_agy_models`, which pins the 20-row mapping, its live-listing resolution, the Google-only rule, the script-mode CLI and each protected entry point's refusal | `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_models'));print(r.testsRun,len(r.failures),len(r.errors))"` — from the toolkit root; an exact structural reading of unittest's own result | `1 0 1` at `03bbb8c7`: the module is absent, so the loader's one failed test counts as an error. With the candidate patch it prints `16 0 0`; with the patch's protected callers reverted, `16 2 7` (E-11) |
| `docs/audits/operator-findings-20261202-1549-antigravity-runtime.md#OP-02` | Three values: the tests run, failures and errors of `tests.test_install_contract.AntigravityInstallTests`, which runs the real `install.sh`/`uninstall.sh` against a temporary `HOME` | `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_install_contract.AntigravityInstallTests'));print(r.testsRun,len(r.failures),len(r.errors))"` — from the toolkit root; an exact structural reading of unittest's own result | `1 0 1` at `03bbb8c7`: the class is absent, so the loader's one failed test counts as an error. With the candidate patch it prints `5 0 0`; with `install.sh` and `uninstall.sh` reverted, `5 4 0` (E-11) |

## Handoff
- Source: `Mateusz's 2026-12-02 Antigravity requests and amendment answers 1–5, relayed by …/c30-next-20261116/agy/brief.md and the coordinator's follow-up message (E-01..E-03)`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `03bbb8c772374264506d461751e386044dede8bb`; both readings were run at that head and on the candidate patch with revert controls (E-11)
- Next: `/impl-guide docs/audits/operator-findings-20261202-1549-antigravity-runtime.md low --goal`
