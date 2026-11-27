# Operator decisions — IV-01 of the unattended-start cycle closes landed: the hook trust and the guardian's hook-free spawn

**Generated:** 2026-11-27 14:12:12
**Source:** Mateusz's answer in this session's chat on 2026-11-27 to a /guide-me walkthrough, quoted verbatim: "D1-A"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `848ac9e93ba2e58686210a051e8e3e68a8055d6b`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-347 | How does `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md#IV-01` (an unattended Codex start meets Codex's "Hooks need review" dialog) close? Its cycle-launch half is Mateusz's attended `/hooks` trust (G-323; `~/.codex/config.toml` `[hooks.state]` `trusted_hash = "sha256:9d1b9d0878a132f352fe24d60011d812b62b4a8c843f63609cd99b51e8d1adca"`), after which acceptance attempts 2 and 3 raised no hook-review dialog (G-339); its guardian half is `docs/audits/pragmatic-review-report-v112.md#CR-02`, delivered as IMPL-1 of `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md` (`c45838277997b590c52d3743db36e3d3fab46a6c`) and verified in `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340-verify-report-20261127-1246.md` | "D1-A": `landed`, with no replan guide; the live effect of `--disable hooks` is read at the first live Codex guardian spawn after the 16.12.30 `./install.sh` refreshes the installed copy | the `landed` row below | Mateusz ("D1-A", 2026-11-27) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md#IV-01` | landed | Mateusz (G-347, "D1-A") | landed (G-347): the operator's attended `/hooks` trust removed the cycle's dialog, and the Codex guardian spawn carries `--disable hooks` | an unattended Codex cycle or guardian start again stops at a hook-review dialog | `c45838277997b590c52d3743db36e3d3fab46a6c` | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tools.guardian_host import _child_command as c;a=c('/r',['spawn','--model','m','--effort','high','--sandbox','workspace-write','--approval','on-request','p']);print(a[a.index('--disable')+1] if '--disable' in a else 'absent')"` — the reading of `docs/audits/pragmatic-review-report-v112.md#CR-02`, an exact structural reading: list membership and the next index of the argv the wrapper returns | At `307c1147b0daf45bf696da25a5247e258db50c5e`: `absent`. At `c45838277997b590c52d3743db36e3d3fab46a6c` and at `848ac9e93ba2e58686210a051e8e3e68a8055d6b`: `hooks` |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md`
- Scope: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md#IV-01`
- State: `reviewed`
- Evidence: `c45838277997b590c52d3743db36e3d3fab46a6c`
- Next: `none`
