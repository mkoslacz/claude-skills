# Antigravity runtime adapter

Read on demand, only from `references/runtime-execution.md` Step 1 when this session is Antigravity
(`agy`). Everything that file says still applies; this file adds the three things it leaves to
"any other runtime": the launch call, how Step 2 resolves a tier, and which steps refuse here.

## Detection

This session is Antigravity when both hold:

1. the skill was loaded from an Antigravity skills directory — `~/.gemini/config/skills/…` (App and
   CLI), `~/.gemini/antigravity-cli/skills/…` or `~/.gemini/skills/…` (CLI), or a workspace
   `.agents/skills/…`; a symlinked skill can be read from several, so this is corroboration only;
2. the session exposes the `swarm` tool (`status`, `models`, `add`, `model`, `kill`, `title`).

There is no Claude Code `Workflow`/`Agent` tool and no Claude transcript here. Record the
enumeration exactly as Step 1 asks.

## Launch call

The launch call is `swarm{action:"add", name, brief, model}`. Record its selectors as Step 1 asks:

- **model:** `model` takes an agy model ID. The ID carries the effort (`gemini-4-neon-high`), so
  one value sets both Step 2 coordinates and there is no separate effort selector.
- **workspace isolation:** `workspace:"share"` gives an author its own working copy;
  `"branch"` is a fully isolated clone; readers and verifiers stay on `inherit`. Step 3 still
  decides the mode.
- **brief:** the brief is public on the swarm board and is everything the worker gets; pass
  exact paths and the original requirements, as for any sub-agent.

`swarm{action:"models"}` (or `agy models` in a shell) lists the IDs this account can run right now.

## Step 2 under Antigravity

Resolve the tier to a Claude model and effort exactly as Step 2 and the advisory calibration say,
then translate that pair once:

```bash
python3 <toolkit>/tools/agy_models.py resolve --model <claude model or family> --effort <effort> \
  --models-file <saved `agy models` output>
```

It prints the agy ID to pass as `model`, or refuses by line and effort when the live listing lacks
it. `python3 <toolkit>/tools/agy_models.py table` prints the whole mapping. The mapping is the
operator's decision and lives only in that module: it resolves Google models only, never the
`claude-*` IDs agy also lists. The operator asked for these models, which is the exception the
`swarm` skill's "run every worker on your own model" rule allows; state it when you add a worker.
Record the Claude pair and the agy ID per agent, and a step-down as Step 2's degradation.

## Protected-step boundary

Review, advisory and guide skills run natively here, with sub-agents through `swarm add` at mapped
models: code, pragmatic, product, UX and tests reviews, `guide-me`, `impl-guide` planning,
`toolkit-help`, `session-wrap-up`, `brain-memory`, `open-threads` and `progress-status`.

Protected delivery needs Claude Code's Workflow transcripts or Codex's native records, and no agy
launch and record adapter exists yet. These steps are not yet supported under Antigravity:

| Step | Entry point that refuses `antigravity` |
|---|---|
| `/start-impl` writer waves | `wave_driver.py prepare --orchestrator-runtime antigravity`; `codex_wave.py --orchestrator-runtime antigravity` |
| `report-kit`/`report-author` signing | `round_close.py report-kit` / `report-route --runtime antigravity` (`report-author` needs `report-route`'s resolution) |
| `launch-verify` and the protected verifier | `wave_driver.py launch-verify --orchestrator-runtime antigravity`; `protected_runtime_record.py --runtime antigravity` and `--preflight` on an `antigravity` call or context |
| the protected outcome owner | `wave_driver.py launch-outcome --runtime antigravity` |
| the terminal owner | `round_close.py terminal` on a context whose runtime is `antigravity` |

Pass `antigravity` as the runtime value at each of them; each refuses with
`ANTIGRAVITY_PROTECTED_STEP` before any dispatch. Run the step from a Claude Code or Codex session
on the same repository; the lifecycle artifacts are plain Markdown, so the cycle continues there.

## Install

`./install.sh` links every skill into `~/.gemini/config/skills/<skill>` when `agy` is on `PATH` or
`~/.gemini/config` exists (`SKIP_ANTIGRAVITY=1` skips it); `./uninstall.sh` removes those links.
