# Operator decisions — a delegated Codex writer runs the Flutter/Dart toolchain by per-command escalation

**Generated:** 2026-11-04 08:50:00
**Source:** Mateusz's direct messages in this session's chat, 2026-11-04 ~08:40 CET: "Chodzi o to żeby codex mógł też to uruchamiać, że Claude może tutaj to ja wiem", and his answer to the session's question tool ("Jak dać writerowi Codex możliwość uruchamiania Flutter/Dart?"): "Eskalacja per komenda (Recommended)"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `ada44baa4aecb263488b82947573ace48ea2ce9f`

## Context

The consumer session "NOP Figma parity 1:1" reported that delegated Codex writers cannot run `flutter` or `dart`: under the pinned `--sandbox workspace-write` the SDK cannot write its cache (`bin/cache/engine.stamp`), and with writable roots added the Dart VM aborts (`cpuinfo_macos.cc: 42: error: unreachable code`). Measured on this host (Intel, `x86_64`): Codex's macOS seatbelt allows `hw.optional.arm.*` but none of the `machdep.cpu.*` sysctls the Dart VM reads (`codex sandbox … /usr/sbin/sysctl -n machdep.cpu.vendor` → `Operation not permitted`), and Codex exposes no setting that extends that allowlist. It does honour execpolicy `prefix_rule(..., decision="allow")` files from `~/.codex/rules/` or the repository's `.codex/rules/`: with such a rule, the pipeline's own Codex (`/usr/local/lib/node_modules/@openai/codex/bin/codex.js`, codex-cli 0.159.2) under `codex exec -s workspace-write`, `writable_roots=[]`, no network, `approval_policy=never` ran `dart hello.dart` → `dart-ok`, exit 0, and `flutter --version` → `Flutter 3.44.7 • channel stable`, exit 0; without the rule the same `dart` run exits 1 on `engine.stamp`. A rule in a parent directory of the repository is not read. The rule matches a command whose program is `flutter`/`dart` (also wrapped as `zsh -lc '…'`), not a chain such as `cd app && flutter test` (`codex execpolicy check`). Probe evidence: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v53-probe/`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-166 | How does a delegated Codex writer run the Flutter/Dart toolchain? | per-command escalation | The writer stays in `workspace-write`; only commands whose program is `flutter` or `dart` (plus their `/usr/local/bin/` paths) run outside the seatbelt, through the host execpolicy file `~/.codex/rules/plumbrule-toolchain.rules` the coordinator installed on 2026-11-04. The whole writer never runs `danger-full-access`. The toolkit is to own that rule and tell writers how to call the toolchain through `/pragmatic-review` v53 and `/add-to-cycle` (G-64, G-162), released as a 16.12.x patch | Mateusz | approved |

## Handoff
- Source: `Mateusz's direct messages, 2026-11-04 ~08:40 CET`
- Scope: none — this register decides no finding; G-166 decides the route
- State: `reviewed`
- Evidence: `ada44baa4aecb263488b82947573ace48ea2ce9f`
- Next: `/pragmatic-review` v53 of the toolchain escalation route
