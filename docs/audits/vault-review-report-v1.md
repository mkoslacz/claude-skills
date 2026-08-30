# Shared AI Memory Review — v1

## Audit Metadata

- **Date:** 2026-08-30 14:35 CEST
- **Vault:** `/Users/botmateusz/workspaces/obsidian/brain` — 18,958 Markdown notes; scoped subsystem: `AI/` — 524 Markdown notes
- **Implementation workspace:** `/Users/botmateusz/workspaces/claude/claude-skills` — `main` @ `b9c3ecfff3bdff0502c7c4c8e4b430ee27270c64` — `ingest repaired session learning corpus`
- **Reviewer:** Codex using `brain-memory` and the `vault-review` evidence contract
- **Toolkit version:** 12.0.1
- **Coverage:** partial review of shared agent memory only; 496 session notes structurally scanned, the six core files and session/index contracts measured, local Codex and Claude tool logs scanned, and confirmed evidence chains read semantically. Vault-wide artifact areas 14–16 and sensitive-data placement area 18 were deliberately excluded.
- **Safety:** the vault remained read-only during the audit. A concurrent Codex task added one session note between measurement snapshots; the final metrics below use the 14:35 snapshot.

## System Profile

- **Owner / primary user:** Mateusz; the memory is shared across Codex, Claude Code, ChatGPT Work with local access, and OpenClaw.
- **Actual session writers:** Codex 446, Claude 50, OpenClaw 0 in the 496-note corpus.
- **Canonical implementation:** `brain-memory/`, `session-wrap-up/`, `memory-curate/`, `vault-review/`, `brain-memory/setup/`, and the `AI/` manifests.
- **Data model:** six evergreen core files, append-only V2/V3 session receipts, a derived Markdown session index, and an optional semantic MCP index.
- **Authority boundary:** session notes are provenance bridges, not proof of implementation; repository artifacts, Git refs, tests, and live evidence remain authoritative.

## Scoped Inventory

| Surface | Notes / bytes | Writer | Governing source | Rating |
|---|---:|---|---|---|
| `AI/` root | 7 notes | Codex, Claude, OpenClaw, human curation | `AI/__manifest.md`, `brain-memory/SKILL.md` | needs improvement |
| `AI/Sessions/` | 496 receipts + 2 control files; 2,995,751 B receipts | Codex 446, Claude 50 | `AI/Sessions/__manifest.md`, `brain-memory/SKILL.md`, `session-wrap-up/SKILL.md` | problem |
| `AI/Continuations/` | 19 notes | retired continuation lane | historical writer, absent from the current `AI/__manifest.md` taxonomy | needs improvement |
| `AI/Sessions/__index.md` | 213,573 B; 24,898 words; declares 469 notes | `memory-curate` | `memory-curate/SKILL.md` | problem |
| Optional semantic retrieval | client-specific MCP | `openclaw_memory` | `brain-memory/setup/lib.sh`, `doctor.sh` | problem on this host |

## Executive Verdict and ROI

The memory has **positive ROI for complex, multi-session implementation and incident work**, but its current marginal ROI is poor for routine steps. The durable value is real: 257/496 notes cite an earlier session somewhere, 184 do so in frontmatter, 204 claim a canonical update, 183 contain reusable lessons, and 200 record blind alleys. Confirmed DIX and D6 chains show that later agents used earlier notes to preserve safety constraints, locate missing work, and correct an untrustworthy implementation claim.

The cost is concentrated in architecture rather than the raw 3 MB corpus. The default startup pointer asks relevant sessions to load 63,204 B before project context; `Working-Agreement.md` is 39,016 B, only 984 B below the 40,000 B headings-only cliff used by `references/memory-schema.md`. The session index is 213,573 B and already 27 notes behind. The median receipt is 5,421 B / 680 words, p90 is 8,948 B / 1,135 words, and a peak day produced 45 receipts. This is too expensive for a supposedly concise bridge when applied to every intermediate attempt.

The best description is therefore: **valuable memory core, inefficient default read/write policy, incomplete improvement loop**. Removing the memory would lose useful state and safety knowledge. Keeping the current economics unchanged will continue to spend context on stale summaries and procedural receipts faster than future agents can consume them.

| Mechanism | Evidence of value | Current cost / failure | ROI judgement |
|---|---|---|---|
| Canonical routing to Working Agreement / repo procedures | 204 receipts claim a canonical update; the 2026-08-03 graph-bloat retrospective caused an anti-overengineering rule to move into shared memory | monolithic Working Agreement is almost at its reader cliff | positive, at risk |
| Rich V3 receipt for substantial work | 429 post-cutover receipts have strong delivery/provenance structure; later D6 work detected and corrected a false prior state | one current receipt misses a required V3 field; eight frontmatters are invalid YAML; proof refs are not resolved | positive when verified |
| Receipt for every intermediate attempt | preserves exact blocked/partial boundaries | median 680 words, 45/day peak, repeated protected-admission and retry receipts | negative at the margin |
| Selective local retrieval | named sessions were accessed in 263/891 Codex rollouts; explicit local session reads in 331/891 | exact denominators include subagents and this audit | positive |
| Full Markdown index as entrypoint | supplies searchable summaries and topic grouping | 213,573 B, 27-note lag, no active/overdue queue or reverse supersession | negative |
| Semantic MCP | a prior empirical evaluation recovered 4/4 target cases and one vector-only hit | 68/891 Codex rollouts searched, only 5 read a source; live calls in this audit hung for more than 150 seconds | negative today; positive potential |
| Default owner/context bundle | adapts agents to Mateusz | `AI/__manifest.md` + Working Agreement + Owner Profile = 63,204 B even for many repository tasks; access frequencies are almost identical | negative for routine code work |
| Current `vault-review` path for an `AI/` question | supplies a rigorous evidence and lifecycle format | OpenClaw assumptions, all-20 default, full-vault scans, five semantic agents; mandatory instruction path 112,675 B plus 72,195 B of repeated agent prefixes before vault evidence | negative for this scope |

## Findings

| ID | Area | Severity | Class | Location | Problem | Root Cause | Recommendation |
|---|---|---|---|---|---|---|---|
| VAULT-01 | Context loading | medium | [BOT] | `AI/Working-Agreement.md`; `AI/Owner-Profile.md`; `brain-memory/SKILL.md`; `references/memory-schema.md`; setup pointers | The common startup bundle is large and weakly task-selective. Working Agreement is 984 B below a cliff that changes other skills from full rules to headings only. | A monolithic agreement combines universal, code, UI, vault, communication, and OpenClaw rules; pointers routinely pair it with Owner Profile, and the bounded reader fails abruptly instead of selecting relevant sections. | Keep a compact universal agreement with at least 8 KB headroom; move task-specific rules to explicit modules selected by a small routing table. Load Owner Profile only for people/company/communication work. Replace the headings-only cliff with a bounded, section-aware fallback and test deployed bundle bytes. |
| VAULT-02 | Write policy | medium | [BOT] | `brain-memory/SKILL.md`; `session-wrap-up/SKILL.md`; `brain-memory/setup/*`; `AI/__manifest.md`; `AI/Sessions/__manifest.md` | Authoritative-looking surfaces disagree between “exactly one note every session” and “do not record empty/purely executional sessions.” Tests claim to pin all surfaces but omit the vault manifests, README, and other-machine prompt. | The always-write migration changed skills/hooks but not every deployed/documented contract surface or its test sweep. “Session” is also undefined across root tasks and subagents. | Preserve the operator's always-write decision, define one receipt per top-level user task, prohibit child/subagent receipts, permit an empty routing table, and update one contract test to sweep every instruction surface. |
| VAULT-03 | Write economics | medium | [BOT] | `AI/Sessions/__manifest.md`; `brain-memory/SKILL.md`; `session-wrap-up/SKILL.md` | The V3 shape is used as a mini-report for routine retries and checkpoints. There is no routine/thin profile or byte budget, and lifecycle backlog is sometimes copied into receipts. | A single rich template serves decisions, releases, blocked attempts, and trivial execution; the allowed `record_type` vocabulary has no routine record and the linter measures structure rather than proportionality. | Keep exactly one receipt, but add `thin` and `durable` profiles. Thin receipts should contain outcome, boundary, up to three refs, and routing only; durable receipts retain full provenance. Ban full open-finding dumps and set per-profile size warnings. |
| VAULT-04 | Retrieval and lifecycle | medium | [BOT] | `brain-memory/SKILL.md`; `memory-curate/SKILL.md`; `AI/Sessions/__index.md`; `AI/Current-State.md` | The full index is both too large to load and too stale to be authoritative. It lacks reverse supersession, active/overdue views, and read-time freshness checks. Current State is 67,938 B with `snapshot_date: 2026-08-02` despite `updated: 2026-08-29`. | `brain-memory` says to read the whole derived index first; refresh is manual and coupled to semantic curation. The schema records “Supersedes” only from the newer row and does not derive effective state for the older result. | Never load the full index as a default. Use bounded query slices plus a small derived `recent/active/superseded-by` view, check index count/freshness before retrieval, and fall back to local `rg` on any lag. Separate deterministic refresh from judgement-heavy curation without creating a second authority store. |
| VAULT-05 | Trust and provenance | critical | [BOT] | `brain-memory/setup/doctor.sh`; `AI/Sessions/__manifest.md`; V3 session corpus | A structurally valid receipt can assert implementation or verification using an unreachable Git ref or missing report. Eight frontmatters are invalid YAML, and the current regex linter still accepts the corpus. The D6 chain contains at least one confirmed later correction of an untrustworthy delivery claim. | Validation checks strings, required fields, enum pairs, and sections, but does not parse YAML or resolve local Git/report provenance. Session notes are described as an audit trail yet can look more authoritative than their evidence. | Parse YAML in the doctor, use block-style quoted lists in templates, and resolve repository-local provenance when a repo is available. Retrieval UI/index must label unresolved and superseded receipts; agents must re-verify evidence before trusting delivery state. Preserve append-only history through a superseding correction, not silent editing. |
| VAULT-06 | Tools and retrieval | medium | [BOT] | `brain-memory/setup/lib.sh`; `brain-memory/setup/doctor.sh`; client MCP configuration | Bootstrap and diagnostics model only the historical SSH/`executor` profile, while the live same-host configuration uses local stdio and canonical agent `main`. Doctor reports false configuration failures and its network probe tests irrelevant SSH; the live semantic calls were not bounded usefully. | Transport, corpus/agent identity, registration, network, server readiness, and query health are collapsed into one legacy profile. | Implement explicit local-stdio and remote-SSH profiles in shared config, then diagnose registration, transport, readiness, corpus, and query independently with short timeouts. Local lexical retrieval remains the fail-open default; semantic retrieval must never block session startup. |
| VAULT-07 | Audit architecture | medium | [BOT] | `vault-review/SKILL.md` and its five area references | `vault-review` is OpenClaw-centric and expands an `AI/`-only question into a full-vault, all-20-area audit. Its report model assumes a bot workspace, OpenClaw config/cron/watchers, and five protected agents above 500 total vault notes, while the audited lane has 446 Codex and 50 Claude receipts and no OpenClaw receipts. | The skill selects procedure from total vault size and default areas before resolving the user's target lane and actual writer map. There is no `shared-agent-memory` profile. | Add a scope resolver before area/reference loading. Provide `shared-agent-memory`, `openclaw/full-vault`, and explicit-folder profiles. The AI profile must inspect brain-memory/session-wrap-up/setup/memory-curate, context bytes, write/read/reuse economics, provenance, and writer behavior without locating OpenClaw unless an interface actually depends on it. |
| VAULT-08 | Continuous improvement | medium | [BOT] | `AI/Sessions/__manifest.md`; `memory-curate/SKILL.md`; session index/evaluation workflow | The system measures whether fields exist, not whether retrieval changed a later decision, prevented repetition, or promoted a lesson into a procedure. There are 183 lesson sections, 200 blind-alley sections, and 209 overdue `review_after` markers, but no cohort measure closes the loop. | The write contract captures inputs and outputs; index/curation captures summaries and duplicates. Neither owns a lightweight reuse-effect signal or a repeatable retrieval benchmark. | Add optional, evidence-only `reused_refs` and `reuse_effect` when prior memory actually changed work; never require filler. Maintain a fixed set of real “previous mistake/current answer” queries and measure top-k freshness, supersession safety, later-citation rate, promoted lessons, and overdue review closure. |

## Expected Effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/vault-review-report-v1.md#VAULT-01` | startup memory bundle bytes; Working Agreement headroom below the 40,000 B reader cliff | `wc -c "$vault_root/AI/__manifest.md" "$vault_root/AI/Working-Agreement.md" "$vault_root/AI/Owner-Profile.md"`; `wc -c "$vault_root/AI/Working-Agreement.md"` | 63,204 B total; 39,016 B agreement; 984 B headroom |
| `docs/audits/vault-review-report-v1.md#VAULT-02` | contradictory conditional/unconditional note directives across every deployed/documented surface | test/`rg` sweep over both skills, setup block, hooks, README, other-machine prompt, and both vault manifests | two opposite policies remain across at least eight authoritative-looking surfaces |
| `docs/audits/vault-review-report-v1.md#VAULT-03` | receipt size distribution and number of receipts per top-level task/day | structural session scan grouped by root task and record profile | median 5,421 B / 680 words; p90 8,948 B / 1,135 words; peak 45/day; no thin profile |
| `docs/audits/vault-review-report-v1.md#VAULT-04` | index bytes and lag; reverse supersession coverage; Current State freshness | `wc -c AI/Sessions/__index.md`; compare `notes:` with session files; derive inbound `supersedes`; inspect Current State frontmatter | 213,573 B; 27-note lag; no reverse status; 28-day snapshot lag at audit time |
| `docs/audits/vault-review-report-v1.md#VAULT-05` | YAML parse failures and repository-local evidence resolution failures in V3 receipts | parse every frontmatter with a YAML parser; resolve declared local reports and Git refs | 8 YAML failures; at least 1 confirmed D6 false-state correction; no provenance resolver |
| `docs/audits/vault-review-report-v1.md#VAULT-06` | valid local/remote profile fixtures and bounded semantic readiness classification | run setup/doctor contract tests for local stdio `main` and SSH profiles; timed status/query fixture | current doctor rejects the live-shaped local profile; audit semantic calls exceeded 150 s |
| `docs/audits/vault-review-report-v1.md#VAULT-07` | AI-only audit protocol bytes, OpenClaw probes, and semantic agent launches | invoke `vault-review` on an `AI/`-only fixture and sum loaded instructions/prefixes | 112,675 B mandatory instruction path + 72,195 B repeated prefixes; five agents; OpenClaw-specific preparation |
| `docs/audits/vault-review-report-v1.md#VAULT-08` | retrieval benchmark freshness; actual reuse-effect rate; overdue review closure | fixed query suite plus cohort report over receipts with genuine prior-memory use | no benchmark/effect metric; 257 prior-session citations; 183 lessons; 200 blind alleys; 209 overdue `review_after` markers |

## Evidence by Relevant Review Area

| Area | Rating | Evidence and interpretation |
|---|---|---|
| 1. Folder taxonomy and routing | needs improvement | `AI/` is documented and all 648 sampled/resolved AI links were healthy. `AI/Continuations/` has 19 notes but no current manifest lane or active writer. |
| 2. Naming and frontmatter | problem | filenames/tool identity are consistent and 428 original post-cutover V3 notes had every required field, but eight frontmatters do not parse as YAML and one concurrently added receipt omitted `record_type`. |
| 3. Bloat | problem | receipts total 2.996 MB; core files and full index are too large for unconditional reads; 34 receipts exceed 10 KB and 5 exceed 20 KB. |
| 4. Note contract | needs improvement | 482/496 have nonempty retrieval, 481 have Routing, 480 are nonempty, and 403 list canonical files. The same shape is disproportionate for routine/blocked retries. |
| 5. Language and readability | needs improvement | semantic summaries are generally strong entry points; cost is dominated by length and copied lifecycle data, not language inconsistency. |
| 6. Lifecycle | problem | peak 45 notes/day, 27-note index lag, weak supersession visibility, and many overdue review markers make the corpus hard to operate as current state. |
| 7. Fact integrity | problem | D6 proves that a well-formed receipt can be factually unsafe until Git/report evidence is re-resolved. |
| 8. Duplication/entity resolution | needs improvement | there are no exact duplicate semantic summaries, but multiple states of one effort remain searchable without an effective reverse supersession status. |
| 9. Staleness and closure | problem | Current State and index are stale; curation detects a threshold only after writes and does not protect reads. |
| 10. Contradictions/SSOT | problem | the write policy is split across current authoritative surfaces. |
| 11. Briefings/digests | needs improvement | real reuse chains exist, but the 213 KB index is unsuitable as a default digest. |
| 12. Decision queues | problem | blocked/partial/review-after data is not projected into an actionable current queue. |
| 13. Project intelligence | needs improvement | technical project continuity is deep; owner/people knowledge is intentionally sparse and should be loaded only when relevant. |
| 17. Link graph | OK | the AI lane had 648/648 resolved internal links in the mechanical scan. |
| 19. Write protocol and data-loss evidence | problem | direct local append-only writing is reliable, but YAML/provenance validation and root-task ownership are incomplete. |
| 20. Self-monitoring and config drift | problem | doctor catches structural warnings but misses YAML and local-profile drift; retrieval health and outcome reuse have no durable measures. |

## Repair Guide

| Config / source | Findings | Change | Expected effect |
|---|---|---|---|
| `brain-memory/SKILL.md`, setup pointers, `references/memory-schema.md` | VAULT-01, VAULT-04 | task-selective bounded read path; no full index read; safe section fallback | lower startup tokens without losing universal constraints |
| both skills, setup docs/templates, vault manifests, contract tests | VAULT-02, VAULT-03 | one root-task receipt; thin/durable profiles; full-surface drift test | consistent behavior and lower write cost |
| `memory-curate/SKILL.md` and index projection | VAULT-04, VAULT-08 | deterministic fresh active projection, reverse supersession, cohort metrics | current retrieval and observable improvement loop |
| `doctor.sh`, V3 template/manifest | VAULT-05 | YAML parser and local evidence resolver; unresolved-state labels | receipts stop impersonating verified evidence |
| `setup/lib.sh`, `doctor.sh`, setup tests | VAULT-06 | explicit local and remote MCP profiles; layered bounded diagnostics | semantic retrieval becomes optional and predictable |
| `vault-review/SKILL.md` | VAULT-07 | scope-first writer-adaptive profiles | AI audits stop paying full-vault/OpenClaw cost |

Implementation must follow the repository's ordinary lifecycle: create an implementation guide from this report, stage only selected artifacts, run `finding_guard.py`, the lifecycle dispatch gate, focused tests, full quality gates where required, and independent verification. Vault content cleanup requires a backup and a separate explicit implementation decision; no cleanup was performed here.

## Cleanup Plan

No vault cleanup is required to address the root causes first. Existing append-only receipts must not be rewritten in bulk. After validation and index changes are independently verified, a separate approved operation may emit superseding corrections for the eight invalid-YAML records and archive the retired `AI/Continuations/` lane after backing up the vault and confirming no active reader depends on it.

## Development Proposals (Impact × Effort)

| Proposal | Impact | Effort | Priority | Rationale |
|---|---|---|---|---|
| Scope-first `shared-agent-memory` profile in `vault-review` | high | low/medium | P0 | removes the audit's largest avoidable cost and fixes writer attribution |
| Root-task receipt plus thin/durable profile | high | medium | P0 | preserves auditability while cutting routine write/context cost |
| Bounded active index with reverse supersession | high | medium | P0 | improves freshness and prevents stale receipts from looking current |
| YAML + repository provenance validation | high | medium | P0 | protects trust in implementation/verification claims |
| Local/remote MCP profiles and layered doctor | medium/high | medium | P1 | recovers semantic-search value without making it a startup dependency |
| Retrieval-effect benchmark and cohort metrics | high | medium | P1 | makes continuous improvement measurable instead of assumed |

## Quick Wins

1. Stop instructing agents to read `AI/Sessions/__index.md` in full; query it with `rg` and fall back directly to session files when stale.
2. Expand the unconditional-note drift test to the README, other-machine prompt, and vault manifests.
3. Add a real YAML parse to `doctor.sh` and block new invalid receipts.
4. Add the `shared-agent-memory` scope gate before `vault-review` loads all area references or launches agents.
5. Define “session” as the top-level user task and keep subagent results inside the root receipt.

## Strategic Recommendations

Do not add a graph database, receipt registry, transcript summarizer, or another source of truth. Markdown authority is not the defect. The best architecture is a compact universal rule layer, task-selected modules, append-only thin/durable receipts, a small deterministic active projection, local lexical retrieval as the always-available path, and optional semantic search behind a bounded health check. Reusable lessons should move into the procedure that changes behavior; the session receipt should merely point to that promotion.

## Audit Statistics

- Scoped AI notes: 524; session receipts: 496; receipt bytes: 2,995,751.
- Findings: 1 critical, 7 medium, 0 low.
- Class split: [BOT] 8 / [CONTENT] 0 / [HUMAN] 0 / [MIXED] 0.
- Relevant areas OK: 17.
- Relevant areas needing improvement: 1, 4, 5, 8, 11, 13.
- Relevant areas with problems: 2, 3, 6, 7, 9, 10, 12, 19, 20.
- Deliberately out of scope: 14–16, 18, and quality judgements about non-`AI/` vault folders.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **ADD:** shared AI memory has eight open root-cause findings in `docs/audits/vault-review-report-v1.md`; the critical trust boundary is that a structurally valid session receipt is not proof until its repository/local provenance resolves.

### Project Intelligence Additions

- `vault-review` needs a writer-adaptive `shared-agent-memory` profile. User scope must be resolved before its all-20/full-vault/OpenClaw default is loaded.

### Vault Baseline

- AI notes: 524; receipts: 496 / 2,995,751 B; startup bundle: 63,204 B; full index: 213,573 B and 27 notes behind; AI links: 648/648 resolved; invalid YAML: 8.

### Writer Map Corrections

- `AI/Sessions/` is governed by Codex/Claude through `brain-memory`, `session-wrap-up`, and setup/hooks; `memory-curate` owns only the derived index. OpenClaw wrote 0/496 audited receipts.

## Handoff

- Source: `/Users/botmateusz/workspaces/obsidian/brain/AI/`
- Scope: `VAULT-01`, `VAULT-02`, `VAULT-03`, `VAULT-04`, `VAULT-05`, `VAULT-06`, `VAULT-07`, `VAULT-08`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/vault-review-report-v1.md`
