# Implementation Guide — Lineage Residuals and Version Vocabulary

**Source:** conversation — pipeline lineage audit (2026-07-26), re-checked against the repo after Review Lineage V4 landed
**Generated:** 2026-07-26
**Toolkit version at authoring:** 1.9.0 · **Re-checked and rewritten against:** 1.13.0 (HEAD `0d3d3d9`)
**Severity filter:** low (all surviving findings included)
**Target repo:** this repo (`claude-skills`) — the artifacts changed are SKILL.md procedures, shared references and top-level docs

---

## STATUS — read before running

This guide was originally written against 1.9.0 and proposed a markdown "chain contract". Commit `906c498` then shipped **Review Lineage V4** — a repo-local, content-addressed, append-only event graph (`references/lineage-v4.md`, the `lineage/` package, `.review-lineage/v4/`) — which answers the same problem statement with a stricter design. The original plan is void; its cards are archived at the bottom of this file with the reason each was closed.

**What survives is this guide: fourteen cards that V4 did not touch or that reading it newly exposed.** Eight are defects live in the current repo; six are worth doing while the file is open.

**Do not run `/start-impl` on this file.** It has no V4 artifact ID, no case IDs and no `## V4 lineage` block, so the resolver returns `unavailable` and start-impl blocks by contract ([start-impl/SKILL.md:38-56](../../start-impl/SKILL.md:38)). Execute this guide **directly** instead — see *How to run this in one session* at the end. Every card is a documentation edit with a grep-checkable DoD; none needs the pipeline, and none is allowed to write a graph event.

Two things that block are not the same thing, and this guide fixes only one of them. **This file genuinely has no cases** — no routing can conjure them, and nothing here should try. What is wrong today is that the refusal is a *dead end* rather than a route, and that `start-impl` is the one pipeline skill with no legal graphless destination at all — its INPUT admits a graphless root while its preflight declares the same state BLOCKED. IMPL-20 and IMPL-22 close that. After they land, this same invocation proposes the specific root review that would give it cases, and builds on it once you agree — bootstrapping from the entry point rather than proceeding without a base. The graphless run remains defined, but only as an exception you choose out loud. The guard stays; the wall goes.

**One rule for every agent that touches this guide:** `references/chain-ledger.md` must never be created, and no card may introduce round-suffixed artifact filenames, a written definition of `latest`, or a `Carried-from` field. Those are the filename-derived inferences V4 exists to outlaw.

## What is actually broken

Six unrelated defects, one shared shape — a statement in one file that no other file backs up:

1. **`V4` and `V3` are load-bearing tokens defined nowhere.** 245 uses of `V4` and 23 of `V3` in markdown outside `docs/`, zero definitions; 127 of the `V4` lines sit inside SKILL.md instruction bodies that agents load as contract. The definitional document does not define itself, and it contains a `## V3 vault receipt boundary` heading that every reader parses as V4's predecessor — it is a different subsystem entirely.
2. **A cross-skill reference that points at nothing**, twice over: impl-verify names both a metadata field no skill writes and a filename glob start-impl no longer produces.
3. **A live git-tag collision path** in start-impl that V4 did not address.
4. **Documentation drift** — the skills table in AGENTS.md is a skill behind its own count.
5. **Data in the graph that no skill reads back** — attempts per case, the ingress `match` verdict, first-observed version, prior failed hypotheses. The machine records them; no human or agent is ever shown them.
6. **No skill routes itself onto the right base.** A root review initializes the graph atomically (`lineage/ingress.py:305-313`), so the route is short and always the same: no cases → run a review, then continue on it. But no pipeline skill says it. A session in a fresh repo correctly declines to invent a ledger, prints nothing about what to do instead, and improvises — and the surrounding text is written as prohibitions, which is how an eager agent ends up "helpfully" running `init` first and making the graph stale for the very review it was preparing for. Worse, `start-impl` has no defined graphless state at all, so its INPUT and its preflight describe two different skills. The intended behaviour is that **every entry point bootstraps from where it is and builds up**; graphless is a declined-route exception, not a parallel track. The migrated case — a project full of pre-graph reports and guides — is the least served of all.

## Definition of Done in this repo

There is no test runner, no build and no lint for the markdown layer. "Tests pass" is meaningless here, so every card's DoD uses repo-appropriate checks:

- `./install.sh` runs clean and re-creates every symlink (it is idempotent).
- The stated greps return what the card says they return.
- Shared rules live in exactly one file; other files link rather than restate (`CLAUDE.md` Key Conventions).
- No statement in `CLAUDE.md` / `README.md` / `AGENTS.md` contradicts a `SKILL.md` or `references/*.md` after the change.
- Python under `lineage/` is **read-only for this guide** — several cards read its behaviour to describe it; none may change it. If a card seems to need a code change, stop and report instead.

## Card overview

### Tier 1 — live defects (do these)

| Card | Title | Severity | File(s) | Size |
|------|-------|----------|---------|------|
| IMPL-11 | Define the version vocabulary once | medium | `references/lineage-v4.md` + 4 docs | M |
| IMPL-19 | Say what the thing is, not which generation it is | medium | repo-wide prose sweep | M |
| IMPL-20 | Self-routing bootstrap preflight — every skill, every entry point | medium | `references/lineage-v4.md`, all graph-touching skills | M |
| IMPL-22 | Reconcile the graphless-root admission in start-impl | medium | `start-impl/SKILL.md` | S |
| IMPL-21 | Document the two genesis paths, flag the unconsumed one | low | `references/lineage-v4.md`, `CLAUDE.md` | S |
| IMPL-5 | start-impl tag hardening | medium | `start-impl/SKILL.md` | S |
| IMPL-13 | Repair impl-verify's quality-scope reference | medium | `impl-verify/SKILL.md` | XS |
| IMPL-14 | AGENTS.md skills table drift | low | `AGENTS.md` | XS |

IMPL-11 → IMPL-20 → IMPL-22 → IMPL-21 → IMPL-19 is a chain: define the term, make every skill route onto the right base using it, give start-impl a destination inside that routing, record what the code actually does about genesis, then make the whole repo speak the new vocabulary. The first four are content; the last is mechanical.

### Tier 2 — same session if there is room

| Card | Title | Severity | File(s) | Size |
|------|-------|----------|---------|------|
| IMPL-12 | Session-contract versions in memory-schema | low | `references/memory-schema.md` | S |
| IMPL-15 | goal-loop: case-ID stop branch | medium | `references/goal-loop.md` | S |
| IMPL-16 | impl-verify: surface attempts per case | medium | `impl-verify/SKILL.md` | M |
| IMPL-17 | Render the ingress `Match` verdict into the code-review report | medium | `extended-code-review/SKILL.md` | S |
| IMPL-18 | First-observed column in the three delta reports | low | `redo-code-review`, `ux-review`, `conversion-review` | S |
| IMPL-4 | start-impl: show the agent what already failed | medium | `start-impl/SKILL.md` | M |

Tier 2 is genuinely optional — dropping all of it leaves a coherent change. Tier 1 alone is roughly an hour.

---

### IMPL-11: Define the version vocabulary once, in `references/lineage-v4.md`

**Source:** conversation#terminology
**Severity/Priority:** medium
**Workstream:** A — definition and docs
**Model:** opus

#### Context

`V4` and `V3` are load-bearing in every review and implementation `SKILL.md` and in all four top-level documents, and nothing anywhere says what they version.

The definitional file does not define itself. [references/lineage-v4.md:1](../../references/lineage-v4.md:1) is `# Review Lineage V4 — immutable case graph`; `:3-4` declares it the single source of truth for the anti-loop contract; its only glossary (`## Graph vocabulary`, `:158`) lists node and edge types and carries no version history. The number is never explained. `README.md:9` is the first bare use a human meets, and `README.md:11` immediately offers `### Upgrading a pre-hardening V4 ledger` — a migration procedure for something whose identity has not been given.

Three facts a reader cannot currently obtain and will guess wrong:

1. **There was never a lineage V1, V2 or V3 in this repo.** `git log --diff-filter=A -- 'references/lineage-v*'` returns exactly one commit, `906c498`. The `4` names an internal design generation, not a migration ladder — there is nothing to migrate *from*. The only `V1` outside `docs/` is `CHANGELOG.md:63`, where it means report revisions: an active false trail.
2. **V4 is not the toolkit version** (semver in `version.txt`, currently 1.13.0) and **not a report version** (`code-review-report-v2.md`), which [references/lineage-v4.md:171](../../references/lineage-v4.md:171) deliberately keeps out of lineage identity.
3. **The collision is inside the authority document.** [references/lineage-v4.md:483](../../references/lineage-v4.md:483) is `## V3 vault receipt boundary`, and `:155` says the vault "receives only a V3 receipt/pointer". That `V3` is the brain-memory Obsidian session-note contract (`session_contract: 3`, declared in a vault manifest outside this repo — `brain-memory/SKILL.md:139`), not V4's predecessor. `CHANGELOG.md` compounds it: `:63` uses V1/V2/V3 for report revisions, `:70` uses V3/V4 for two different contracts, `:89` uses V2/V3 for brain-memory — three schemes in one release section, no disambiguator.

Counting siblings, the repo carries six numeric vocabularies: toolkit semver, report `v{N}`, lineage V4, brain-memory V3, the dated profile `v4-pre-hardening-2026-07` ([references/lineage-v4.md:66](../../references/lineage-v4.md:66)), and `schema_version: 1` for the brain-memory config. Two of them mean deliberately opposite things and differ only by capitalisation.

The machine layer is safe — the resolver parses JSON, not prose. Every human and agent entry point is prose.

#### What to do

1. Add a section to `references/lineage-v4.md` immediately after the H1 and before `## Authority and storage`, titled `## What "V4" versions`. State, in this order: what V4 names (this continuity contract and its on-disk format — nothing else); that it is not the toolkit version, cross-linking the versioning policy; that it is not a report version, cross-linking `:171`; that **there was no lineage V1, V2 or V3 in this repo**; that the only sub-generation is the dated profile at `:58`, handled by archive → fresh root and never patched in place; and the disambiguation sentence — where this document says `V3` it means the brain-memory session-note contract. That last sentence is the highest-value line in the card, because the collision is inside the definitional document.
2. Add an inline clarifier to the `## V3 vault receipt boundary` heading at `:483` naming brain-memory, so the section is unambiguous when reached directly.
3. Add a one-line gloss at the first bare use, `README.md:9`, linking to the new section. Do not restate the definition.
4. One Project Intelligence bullet in `CLAUDE.md` beside the existing V4 bullet, one line in `AGENTS.md` beside its V4 paragraph — both pointing at the section, not duplicating it.
5. Add a disambiguating parenthetical to `CHANGELOG.md:63` and `:89` naming which scheme each token belongs to. Do **not** rewrite the entries — Keep a Changelog records what happened.

#### Scope
- Files: `references/lineage-v4.md`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `CHANGELOG.md`
- New files: none

#### Definition of Done
- [ ] `grep -n 'What "V4" versions' references/lineage-v4.md` returns exactly one hit, between the H1 and `## Authority and storage`
- [ ] The section contains `version.txt`, `v{N}`, "no lineage V1", `v4-pre-hardening-2026-07` and `session_contract`
- [ ] Every remaining `V3` hit in `references/lineage-v4.md` is either the disambiguation sentence or under the clarified `## V3 vault receipt boundary` heading
- [ ] `README.md`, `CLAUDE.md` and `AGENTS.md` each link to `references/lineage-v4.md` within two lines of their first `V4` use
- [ ] No file other than `references/lineage-v4.md` restates the definition
- [ ] `./install.sh` runs clean

#### Edge cases
- A reader arriving through a SKILL.md never passes the README gloss — which is why the definition lives in the reference every skill already points at.
- If the section grows past ~25 lines it is drifting into explaining V4 itself; the rest of the document already does that.

#### Test scenarios
- **Manual trace:** `README.md:9` → follow the link → the identity question is answered before the migration heading is reached.
- **Manual trace:** open `references/lineage-v4.md:483` cold — the heading alone must not imply a predecessor of V4.

#### Explicitly not doing
The prose rename is **IMPL-19**, which runs after every content card. This card writes the definition against the current vocabulary; IMPL-19 then makes the vocabulary say what it means. Do not start renaming here — a half-renamed repo is worse than a consistent opaque one.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-19 (the definition is what the rename points at)

---

### IMPL-5: start-impl tag hardening

**Source:** conversation#GAP-8
**Severity/Priority:** medium
**Workstream:** B — start-impl
**Model:** sonnet

#### Context

`git tag impl-save/{workstream-letter} HEAD` is still bare at [start-impl/SKILL.md:144-145](../../start-impl/SKILL.md:144) and [:330](../../start-impl/SKILL.md:330) — no `-f`, no failure handling — while the tag is recovery priority #1 at `:155` and `:162`, and tags are cleaned only after a successful merge at `:194`. An interrupted run leaves `impl-save/A` alive; the next run's workstream A tags the same name, the command fails uncovered, and recovery cherry-picks the previous iteration's commit into this one. Silent, and it corrupts the merge.

V4 mildly reinforces the third item: [references/lineage-v4.md:149-150](../../references/lineage-v4.md:149) makes a tag "a locator at most — never authority", which is exactly the argument for verifying a commit before trusting a tag that may predate this run.

#### What to do

1. Use `git tag -f impl-save/{workstream-letter} HEAD` at both sites (`:144-145` and `:330`) so a stale tag cannot make the command fail.
2. Add a stale-tag sweep at run start: list `impl-save/*`, report any survivors from a previous run to the user, and clear them before agents launch.
3. Add one line to the recovery priority list at `:155` noting that a tag is trustworthy only when the sweep ran — otherwise verify the commit's date and parentage before cherry-picking, per the locator-not-authority rule.

#### Scope
- Files: `start-impl/SKILL.md`
- New files: none

#### Definition of Done
- [ ] `grep -n 'git tag' start-impl/SKILL.md` shows `-f` at both creation sites
- [ ] A stale-tag sweep step exists before agents launch and reports what it cleared
- [ ] The recovery list states the trust condition and cites the locator-not-authority rule
- [ ] `./install.sh` runs clean

#### Edge cases
- The sweep finds tags whose commits are ahead of `main` → do not delete silently; report and ask. That is unrecovered work from a crashed run.

#### Test scenarios
- **Manual trace:** a leftover `impl-save/A` from an aborted run is surfaced and cleared, not silently reused.

#### Explicitly not doing
Namespacing tags per guide, attempt or round. The sweep plus `-f` is the whole fix, and V4 already forbids treating a tag as identity — a naming scheme would imply the opposite.

#### Dependencies
- Blocked by: none
- Blocks: nothing (IMPL-4 shares the file — same workstream)

---

### IMPL-13: Repair impl-verify's quality-scope reference

**Source:** conversation#GAP-8, re-confirmed against 1.13.0
**Severity/Priority:** medium
**Workstream:** C — impl-verify
**Model:** sonnet

#### Context

[impl-verify/SKILL.md:252](../../impl-verify/SKILL.md:252) instructs: get the changed-file list from `docs/impl-guides/*-impl-report.md` > Results table, "or fall back to `git diff {pre-impl-commit}..HEAD --name-only` (the pre-impl commit SHA is in the impl-report metadata)".

Both halves are wrong against the current repo:

- **The glob is stale.** start-impl now writes `docs/impl-guides/{guide-name}-impl-report-{artifact_id}.md` and explicitly creates a new immutable artifact per run ([start-impl/SKILL.md:427-429](../../start-impl/SKILL.md:427)). The old pattern still matches by luck of the suffix, but it matches *every* run's report with no rule for choosing among them.
- **The field never existed.** No skill writes a `pre-impl commit SHA`. What exists is the attempt's `base_ref_set` and the report's `**Base / expected / result refs:**` line ([start-impl/SKILL.md:440](../../start-impl/SKILL.md:440)).

The original audit flagged this defect against 1.9.0; it survived the entire V4 rewrite untouched. This is the cheapest card in the guide and the clearest instance of the shape the guide is about.

#### What to do

1. Repoint the fallback at the attempt's `base_ref_set` / the report's `**Base / expected / result refs:**` line. Name the field exactly as start-impl writes it.
2. Replace the bare glob with the report identified by the attempt under verification, so the correct report is chosen rather than whichever sorts last.
3. State what to do when neither is available: say so and skip scoped metrics, rather than silently falling through to an unscoped diff.

#### Scope
- Files: `impl-verify/SKILL.md`
- New files: none

#### Definition of Done
- [ ] `grep -n 'pre-impl commit SHA' impl-verify/SKILL.md` returns nothing
- [ ] Every field and filename `impl-verify/SKILL.md:252` names is one `start-impl/SKILL.md` actually writes — check each against `:427-440`
- [ ] The unavailable path is explicit, not a silent fallthrough
- [ ] `./install.sh` runs clean

#### Edge cases
- A legacy detached verification (`impl-verify`'s read-only assessment path) has no attempt — the instruction must not assume one.

#### Test scenarios
- **Cross-skill grep:** for each identifier named at `:252`, confirm a writer exists in `start-impl/SKILL.md`.

#### Dependencies
- Blocked by: none
- Blocks: nothing (IMPL-16 shares the file — same workstream)

---

### IMPL-14: AGENTS.md skills table drift

**Source:** conversation#doc drift
**Severity/Priority:** low
**Workstream:** A — definition and docs
**Model:** sonnet

#### Context

[AGENTS.md:45](../../AGENTS.md:45) lists "product-review / ux-review / conversion-review / vault-review" and omits `legal-review`, while `:5` and `:90` both claim 16 skills and `:94` discusses legal-review by name. `CLAUDE.md:49` and `README.md` are already correct — this is the only file behind.

#### What to do

Add legal-review to the skills table row (or its own row, matching how the table groups reviews), and check the surrounding counts and groupings in the same pass — `merge-reviews` now consolidates five report types, not four, so any nearby "four review types" wording is stale too.

#### Scope
- Files: `AGENTS.md`
- New files: none

#### Definition of Done
- [ ] `grep -n 'legal-review' AGENTS.md` shows it in the skills table, not only in prose
- [ ] Every skill-count and review-type-count statement in `AGENTS.md` matches the directory listing and `merge-reviews/SKILL.md`
- [ ] `./install.sh` runs clean

#### Test scenarios
- **Count check:** number of skill directories vs. every count claimed in `AGENTS.md`.

#### Dependencies
- Blocked by: none (shares `AGENTS.md` with IMPL-11 — same workstream, sequence within it)
- Blocks: nothing

---

### IMPL-12: Session-contract versions in `references/memory-schema.md`

**Source:** conversation#terminology
**Severity/Priority:** low
**Workstream:** D — memory schema
**Model:** sonnet

#### Context

`CLAUDE.md` names `references/memory-schema.md` the centralized authority for memory — "all skills reference it, no inline instructions" — yet grepping it returns zero hits for `V3`, `session_contract` or `V2`. The V3 field list lives only in `brain-memory/SKILL.md:144-146`, its real authority is a vault file outside this repo (`brain-memory/SKILL.md:139`), and `brain-memory/setup/doctor.sh:402` still accepts `2|3)` for a V2 described nowhere.

#### What to do

Add a short `## Session-note contract versions` block stating: what V3 requires (the frontmatter fields plus a non-empty `## Routing pamięci` table); that V2 remains machine-legal for historical append-only notes and what it lacked; that the authoritative declaration is `session_contract:` in the vault's `AI/Sessions/__manifest.md`, not in this repo; that `schema_version: 1` in `~/.config/brain-memory/config.json` is a third, unrelated counter; and that this V3 is unrelated to lineage V4.

#### Scope
- Files: `references/memory-schema.md`
- New files: none

#### Definition of Done
- [ ] `grep -n 'session_contract' references/memory-schema.md` returns hits
- [ ] The block names `schema_version`, `AI/Sessions/__manifest.md`, and states the V4 non-relationship in one sentence
- [ ] `brain-memory/SKILL.md:144-146` either references the new block or stays unchanged and non-contradictory — the field list is not duplicated in a third place
- [ ] `./install.sh` runs clean

#### Edge cases
- The vault manifest is machine-local and may be absent — describe the contract; do not instruct anyone to read a path that may not exist.

#### Test scenarios
- **Manual trace:** a reader hitting `V3` in `session-wrap-up/SKILL.md` reaches a definition through `references/memory-schema.md` without opening the vault.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-15: goal-loop — add a case-ID stop branch

**Source:** conversation#GAP-5, re-checked
**Severity/Priority:** medium
**Workstream:** E — goal loop
**Model:** sonnet

#### Context

The identity-keyed rule landed: [references/goal-loop.md:83](../../references/goal-loop.md:83) has "Same-hypothesis retry: the same case/head/RCA failed twice → stop until a new hypothesis", and the condition string carries it as a directive at `:109-111` ("po drugim niepowodzeniu tego samego case'a nowy attempt wymaga nowej hipotezy… nie rób trzeciego identycznego fixa").

But it is a *directive*, not a *terminating branch*. The `WARUNEK SPEŁNIONY … ALBO (stop)` list at `:112-117` still ends the loop only on: iteration cap, weighted-count plateau, or zero cards implemented. A single critical case migrating file to file while lows close keeps the weighted count strictly decreasing, so the plateau branch never fires and the run reaches the cap. `/goal` is binary — a rule that is not in the condition does not end anything.

#### What to do

1. Add a stop branch to the condition-string template's `ALBO (stop)` list, phrased on V4 case IDs: the same scoped case has failed N attempts without reaching `verified_resolved`. Keep the "condition met = success OR provably stuck" framing so `/goal` terminates cleanly with a `BLOCKED` summary.
2. Mirror it in `## Guardrails` beside `:83` so the guardrail list and the condition agree.
3. Note the `--resume` limitation accurately in this file — it currently exists only at `CLAUDE.md:144`: the graph restores case and attempt state across a resume; the evaluator still reads only the transcript.

#### Scope
- Files: `references/goal-loop.md`
- New files: none

#### Definition of Done
- [ ] The `ALBO (stop)` list contains a case-ID branch, and `## Guardrails` states the same rule
- [ ] The condition string stays under 4000 characters (it is ~1700 today — length is not a constraint)
- [ ] The `--resume` note distinguishes what the graph restores from what the evaluator can see
- [ ] `./install.sh` runs clean

#### Edge cases
- A case legitimately needing three attempts (genuinely new hypothesis each time) must not be stopped by attempt count alone — key the branch on repeated failure without a new hypothesis, matching the guard at `lineage/model.py:1020-1031`.

#### Test scenarios
- **Manual trace:** one critical case moving between files while two lows close each iteration — weighted count 9 → 7 → 6 — must now hit the stop branch instead of running to the cap.

#### Explicitly not doing
Reintroducing a mutable iteration ledger. [references/goal-loop.md:33](../../references/goal-loop.md:33) forbids it and the graph already holds the per-iteration record.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-16: impl-verify — surface attempts per case

**Source:** conversation#GAP-1
**Severity/Priority:** medium
**Workstream:** C — impl-verify
**Model:** opus

#### Context

The attempt history exists in the graph — `cases[case_id]["attempts"]`, each carrying its hypothesis and root-cause digests and its evidence state — and `lineage/model.py:1020-1031` already refuses a blind retry on the same hypothesis. But nothing renders it. The `## V4 case outcomes` table at [impl-verify/SKILL.md:403](../../impl-verify/SKILL.md:403) reports outcomes without ever saying how many attempts a case has consumed, so a case on its fourth attempt looks exactly like a case on its first, and the report cannot say the one thing that matters: this is no longer a card, it is a scoping problem.

Separately, Step 1 ([:44](../../impl-verify/SKILL.md:44)) does not read the prior implementation report's `## Deviations from plan` / `## Failed / skipped cards — what and why` sections, so "implemented differently" is judged without knowing what the implementer actually hit.

#### What to do

1. Add an attempts count per case to the `## V4 case outcomes` table, read from the graph (`cases[case_id]["attempts"]`) — keyed on case ID, never on a card number or filename.
2. Add an escalation line: a case at 3+ attempts without `verified_resolved` is reported as a scoping problem, with the distinct hypotheses already tried, instead of producing another card. State the number and why it is 3 — two failures can be one hard problem; a third means the framing is wrong.
3. Add the prior implementation report's Deviations / Failed-skipped sections to Step 1's materials, resolved through the attempt under verification (not a glob).

#### Scope
- Files: `impl-verify/SKILL.md`
- New files: none
- Read-only: `lineage/model.py`, `lineage/resolver.py` — to describe the available fields accurately. Do not change them.

#### Definition of Done
- [ ] `## V4 case outcomes` carries an attempts column sourced from the graph
- [ ] The 3+-attempt escalation is stated with its rationale and lists the distinct hypotheses tried
- [ ] Step 1 reads the prior report's Deviations / Failed-skipped sections
- [ ] Every graph field named in the new text exists — verify against `lineage/model.py`
- [ ] `./install.sh` runs clean

#### Edge cases
- First verification of a case → attempts = 1, no escalation, no prompt for a missing prior report.
- A legacy detached assessment has no graph access — the new instructions must be skipped there, consistent with `impl-verify/SKILL.md:147`.

#### Test scenarios
- **Manual trace:** a case verified three times with three failed attempts must produce the scoping escalation rather than a fourth card.

#### Dependencies
- Blocked by: none (shares the file with IMPL-13 — same workstream, sequence within it)
- Blocks: nothing

---

### IMPL-17: Render the ingress `Match` verdict into the code-review report

**Source:** conversation#GAP-2 residual
**Severity/Priority:** medium
**Workstream:** F — code review report
**Model:** sonnet

#### Context

Recurrence detection already works, in code: `lineage/ingress.py:87-125` classifies every producer key against the whole case set as `new`, `exact`, `related` or `regression`, and `:140` puts it in `case_mapping`. `extended-code-review/SKILL.md:139` prints it in the detached CLI receipt table (`| Producer key | Canonical case | Observation | Match |`).

It never reaches the report a human reads. The findings table at [extended-code-review/SKILL.md:211](../../extended-code-review/SKILL.md:211) is `| # | Area | Severity | Location | Problem | Recommendation |` — no recurrence column. So the fact that finding #7 is a *regression* of a case closed two audits ago lives only in a receipt, and the reader of the report cannot see it.

#### What to do

Add a `Match` column to the report's findings table, populated from the receipt's `case_mapping` after ingress. Rules: the value comes from `case_mapping` only — never from a filename glob, never from comparing report versions. Rendering the verdict must not close, resolve or reopen anything: a review may not emit RESOLVED/Fixed/Shipped, per `product-review/SKILL.md:365` and the same boundary in the code-review lane.

If ingress has not run or returned non-`complete`, the column is empty and the report says why — an unlabelled row must never read as `new`.

#### Scope
- Files: `extended-code-review/SKILL.md`
- New files: none
- Read-only: `lineage/ingress.py`

#### Definition of Done
- [ ] The findings table has a `Match` column whose only stated source is `case_mapping`
- [ ] The four values match what `lineage/ingress.py` actually emits — verify against `:95-125`
- [ ] The no-ingress path leaves the column empty with a stated reason, and no row defaults to `new`
- [ ] No closure vocabulary (RESOLVED / Fixed / Shipped) is introduced anywhere in the change
- [ ] `./install.sh` runs clean

#### Edge cases
- A pre-ingress draft report has no mapping — the column exists but is unpopulated, and the report says so.

#### Test scenarios
- **Manual trace:** a finding classified `regression` by ingress is visible as such to someone reading only the markdown report.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-18: First-observed column in the three delta reports

**Source:** conversation#GAP-2 residual
**Severity/Priority:** low
**Workstream:** G — delta reports
**Model:** sonnet

#### Context

The recurrence half of the original card is dead — matching now runs against the whole case set rather than the previous report, and no review may close a case, so an intervening absence can no longer erase history. What was never built is the display: a reader of a delta report still cannot see how long a finding has been around.

Findings tables: [redo-code-review/SKILL.md:182](../../redo-code-review/SKILL.md:182), [ux-review/SKILL.md:599](../../ux-review/SKILL.md:599), [conversion-review/SKILL.md:901](../../conversion-review/SKILL.md:901).

#### What to do

Add a first-observed column to each of the three findings tables, filled from the resolver receipt's earliest observation for that case via `case_mapping`. Two hard rules, stated in each skill: the value is never produced by copying a `v{X}` forward from a previous report, and no "fixed in v{Y}" cell is added — that vocabulary is closure and belongs to impl-verify alone.

Keep it to a column and its sourcing rule. If wiring it in a given skill takes more than a few lines, drop that skill and note it in the DoD rather than inventing a mechanism.

#### Scope
- Files: `redo-code-review/SKILL.md`, `ux-review/SKILL.md`, `conversion-review/SKILL.md`
- New files: none

#### Definition of Done
- [ ] Each of the three findings tables has the column with its sourcing rule stated once per skill
- [ ] No skill instructs copying a version forward from a previous report
- [ ] No "fixed in" cell exists in any of the three
- [ ] Any skill skipped for cost is named explicitly, with the reason
- [ ] `./install.sh` runs clean

#### Edge cases
- A case observed for the first time in this run → the current run's own identifier, not a blank.

#### Test scenarios
- **Manual trace:** a finding present across three audits reads its true first-observed value without any skill reading an older report.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: start-impl — show the agent what already failed

**Source:** conversation#GAP-1, GAP-4, re-specified in V4 terms
**Severity/Priority:** medium
**Workstream:** B — start-impl
**Model:** opus

#### Context

`lineage/model.py:1020-1031` refuses an attempt whose hypothesis and root-cause digests match a prior failed attempt on the same guide and cases. That is half a mechanism: it forces the agent to be different without telling it what it is being different *from*. The agent proposes, gets rejected, and guesses again.

Meanwhile the implementing agent's briefing at [start-impl/SKILL.md:111](../../start-impl/SKILL.md:111) passes the card, the source report, CLAUDE.md and the quality reference — and no attempt history, no prior failed hypotheses, and no memory. `verify-report` has zero occurrences in the file. The evidence is recorded and never retrieved.

There is a second, quieter leak: worktree agents run at a different absolute path, and `references/memory-schema.md` keys the memory directory to the project path — so a worktree agent resolves an empty memory directory. Even a harvested anti-pattern cannot reach the agent that would repeat the mistake.

#### What to do

1. Before launching agents, collect for each scoped case the prior attempts from the graph: their hypothesis and root-cause digests, their work and evidence states, and the attempt count.
2. Add a **known dead ends** block to the agent briefing at `:111` — what was tried on this case, what state it ended in, and that a repeat of the same hypothesis will be rejected at the graph boundary. Reference the guard by name (`BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`) so the agent recognizes the error if it hits it.
3. Include applicable `feedback`-type anti-pattern memories inline in the briefing text, because worktree agents cannot resolve the memory directory themselves. State that limitation once, with the workaround, rather than silently working around it.
4. Tell the agent the attempt count for its case — an agent that knows it is the third attempt behaves differently from one that thinks it is the first.

#### Scope
- Files: `start-impl/SKILL.md`
- New files: none
- Read-only: `lineage/model.py` — to name fields and the guard accurately.

#### Definition of Done
- [ ] The briefing at `:111` includes prior attempts, their states, and the attempt count for the scoped cases
- [ ] The dead-ends block names the `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` guard
- [ ] Anti-pattern memories are passed inline, and the worktree memory-path limitation is stated once
- [ ] Every graph field named exists — verify against `lineage/model.py`
- [ ] Round 1 of a fresh case is a no-op: no prompt for missing history
- [ ] `./install.sh` runs clean

#### Edge cases
- A graphless legacy root has no attempts — the block must be skipped, not filled with apologies.
- A case with many prior attempts could flood the briefing; cap at the most recent few plus the count.

#### Test scenarios
- **Manual trace:** a card whose case failed twice reaches its agent with both prior hypotheses and an attempt count of 2.

#### Dependencies
- Blocked by: none (shares the file with IMPL-5 — same workstream, sequence within it)
- Blocks: nothing

---

### IMPL-19: Say what the thing is, not which generation it is

**Source:** conversation — naming
**Severity/Priority:** medium
**Workstream:** H — cross-cutting sweep (runs after every content card)
**Model:** opus

#### Context

`V4` is used as the *name of the concept* throughout the instruction text agents load. It is not a name — it is a generation counter for a generation series that does not exist (`git log --diff-filter=A -- 'references/lineage-v*'` returns one commit). A reader who meets "a V4 continuation requires the exact guide artifact ID" learns nothing about what V4 is, and the number implies a V3 they should look for.

The thing has a perfectly good descriptive name already sitting in the document's own subtitle: an immutable **case graph** — the **review lineage graph**. IMPL-11 defines the term; this card makes the text use it.

The distinction that makes this safe: **`v4` is legitimate as an on-disk format version and illegitimate as the name of the idea.** `.review-lineage/v4/` means "graph format, version 4" — that is exactly what format versions are for, existing graphs live at that path, and renaming it would invalidate them. Prose that says "the V4 preflight" means "the lineage preflight" and should say so.

Scale: roughly 155 prose occurrences across 16 markdown files. Mechanical, but the fence below is what makes it safe rather than a broken sweep.

#### What to do

1. Establish the term from IMPL-11's definition: **review lineage graph** (short forms: *the lineage graph*, *the graph*). Use it wherever the prose currently says "V4" to mean the mechanism, its authority, or a flow governed by it — "V4 lineage preflight" → "lineage preflight", "a V4 continuation" → "a continued flow on the lineage graph", "V4 authority" → "graph authority", "## V4 case outcomes" → "## Case outcomes".
2. **Keep `v4` untouched wherever it is the format version or an identifier:** the `.review-lineage/v4/` path, the `references/lineage-v4.md` and `lineage-v4.py` filenames and every reference to them, code identifiers (`legacy_v4_`, `ARCHIVE_ONLY_NOT_V4_AUTHORITY`, `v4_writes`, `v4_directory`, `v4_authority`), event schema fields, the dated profile `v4-pre-hardening-2026-07`, and `tests/fixtures/v4/`.
3. **Do not touch `docs/audits/` or `docs/impl-guides/`.** Those are finalized artifacts; the contract forbids amending a report after it is hashed. The one exception is this guide, which is not a lineage artifact.
4. **Do not rewrite `CHANGELOG.md` history.** Keep a Changelog records what happened; IMPL-11's disambiguating parentheticals are the only change there.
5. Where the format version genuinely matters to the reader — the cutover section, the dated profile — keep it and say *format version*, so the one legitimate use is visible as such.

#### Scope
- Files: every `*.md` outside `docs/` that carries prose `V4` — `references/lineage-v4.md`, all `*/SKILL.md`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `references/goal-loop.md`
- New files: none
- Read-only: everything under `lineage/`, `tests/`, `.review-lineage/`

#### Definition of Done
- [ ] `grep -rn '\bV4\b' --include='*.md' . | grep -v '^./docs/'` — every remaining hit is reviewed line by line and is one of: a quoted path/filename/identifier, the format-version discussion, IMPL-11's definition section, or a CHANGELOG history entry
- [ ] No occurrence of `.review-lineage/v4/`, `lineage-v4.md`, `lineage-v4.py` or any `v4_*` identifier was altered
- [ ] `grep -rn 'review lineage graph' --include='*.md' .` shows the term is used, and defined in exactly one place
- [ ] Nothing under `docs/audits/` or `docs/impl-guides/` changed except this guide — check `git diff --stat`
- [ ] `./install.sh` runs clean

#### Edge cases
- A sentence where both senses appear ("the V4 graph lives in `.review-lineage/v4/`") — rename the first, keep the second, and let the sentence show the distinction.
- Section headings that other files link to by name — update the link with the heading.

#### Test scenarios
- **Manual trace:** open `impl-verify/SKILL.md` cold; the preflight section must be intelligible without knowing what a version number refers to.
- **Regression:** `python3 references/lineage-v4.py lint --root .` still runs — proof no path was renamed out from under the tooling.

#### Dependencies
- Blocked by: IMPL-11, and every content card (a half-renamed repo is worse than a consistent opaque one — this runs last)
- Blocks: nothing

---

### IMPL-20: Self-routing bootstrap preflight — every skill, every entry point

**Source:** conversation — observed in a fresh repo: *"Brak `.review-lineage/v4/` i brak `version.txt` — to nowy, bezgrafowy root, więc zgodnie ze skillem nie inicjalizuję ledgera ani nie wymyślam ID zdarzeń. Najpierw mierzę, z czego składa się snapshot."*
**Severity/Priority:** medium
**Workstream:** H — cross-cutting sweep
**Model:** opus

#### Context

The requirement is not a better refusal message. It is that **whichever skill the operator happens to invoke, at whatever point, routes itself onto the correct base** — instead of continuing sideways because the session started with the wrong command or at the wrong moment.

Three facts from the code decide what that routing may and may not do. Verify each before writing; the previous version of this card got the first one backwards.

1. **A root review initializes the graph itself, atomically.** `lineage/ingress.py:305-313` — when `graph_heads` is `GENESIS`, `ingest_review` calls `init_ledger` and then appends the ingest in the same operation. So the graph is born by *running a review*. Nothing else is required of the operator.
2. **Therefore a skill must never run `init` on its own initiative before a review.** `init` moves the graph off `GENESIS`; the root-review preflight at `lineage/ingress.py:187-190` compares heads against the caller's expectation and a mismatch returns `stale` / `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH`. Helpfully pre-initializing would break the very review it was trying to prepare for. `init` belongs to the fresh-root cutover and recovery paths, driven by `bootstrap-legacy-ledger`, and nowhere else.
3. **The model enforces the order.** `lineage/model.py:321-324` raises `PROJECT_REGISTERED_FIRST` unless the first event is `project_registered`, and `:1998` shows the initialization batch is exactly `["project_registered", "repository_registered"]`. There is exactly one legal genesis, and `ingest_review` performs it.

So the routing has one destination and it is not a side path: **no cases → run a review; the review creates the graph.** What is missing today is that no pipeline skill says this, and the operator is left with a refusal and a blank space where the next step should be.

`version.txt` compounds it. It is the *toolkit's own* version file, resolved through the skill's real path (`impl-guide/SKILL.md:20`), and says nothing about the target project or its graph. Its absence in a target repo is normal. It was cited in that session as evidence about lineage state — a category error the skill invites by never saying whose file it is, and the rule ends "if missing, skip silently", so a genuinely broken symlink resolution is invisible too.

#### What to do

1. Add a **routing preflight** to `references/lineage-v4.md`, immediately after `## Authority and storage`, as a named procedure every skill invokes by name rather than restating. It detects the state and names the single correct next action:

   | Detected state | Correct action |
   |---|---|
   | No graph (`GENESIS`), invoked skill **is** a root review | proceed — the ingest initializes atomically |
   | No graph, invoked skill is `impl-guide` / `start-impl` / `impl-verify` | **bootstrap from here:** walk this skill's prerequisite chain up to the root review, run it, then return and do what was asked — on a real base |
   | Graph exists, no cases matching this request | same: run the review that would observe them, then continue |
   | Graph and cases exist | continue normally — resolver preflight as today |
   | Incompatible pre-hardening ledger | archive → fresh root (`:58`) |
   | Nothing to review yet (empty greenfield repo) | the one irreducible exception — see step 5 |

   **The default is to bootstrap and build up, not to run in a graphless mode.** Whatever the operator invoked is the point the routing starts from, not a reason to proceed without a base.

2. **State the anti-helpfulness rule explicitly**, because it is counter-intuitive and an eager agent will get it wrong: *no skill runs `init`, `snapshot` or any graph write on its own initiative in order to "prepare" for a review.* The review does it atomically; anything done in advance makes the graph stale for that review. Cite `lineage/ingress.py:187-190` and `:305-313` so the reader can check rather than trust.

3. **Give every skill an explicit prerequisite chain**, so "bootstrap from this entry point" is mechanical rather than improvised: `impl-verify` ← an attempt ← `start-impl` ← a guide ← `impl-guide` ← cases ← a root review ← a verified snapshot. On a missing base the skill walks that chain to the highest missing link, names the **specific command** — which review, with which arguments — and proposes running it, then returns to the original request. "Run a review first" is what the text effectively says today and it is not a route.

   **Confirm before running the root review, and only that.** A full audit is a large, expensive action and the operator asked for something else; proposing it with a one-line reason and waiting for a yes is right. Do not turn every link of the chain into a separate question — one confirmation for the bootstrap, then proceed. Respect the toolkit's one-skill-per-session rule: where the prerequisite deserves its own session, the route is a handoff with the exact command, not an in-session chain.

4. **Demote the graphless mode to a declined-route exception.** It must remain *defined* — an undefined state is the dead end this whole card exists to remove — but it is never the default and never what a skill drifts into. It is entered only when the operator has been shown the bootstrap route and declined it, and the skill then states in one line what it costs: no cases, no closure, not an input to planning. Write it so that arriving there is always a recorded choice, never an accident. Concretely: the graphless-root plan for `impl-guide`, the graphless root run for `start-impl` (IMPL-22), the detached read-only assessment via `legacy-detached-verify-preflight` for `impl-verify` (`references/lineage-v4.md:98-132`).

5. **Name the one case that cannot be routed away:** a greenfield repo with nothing to review yet. No review can observe what does not exist, so no chain reaches a root. Say so explicitly, point at `/kickstart`, and make clear this is the *only* state where proceeding without a base is the normal answer rather than a declined route.

6. Wire the identical invocation into every skill that touches the graph — the three pipeline skills, every review skill, and `merge-reviews` — so the behaviour cannot drift file by file. One procedure, one name, one line per skill. `latest-changes-review` is deliberately outside: it writes no artifact and is not a node.

7. Add one clause to the version-display rule in the skills: `version.txt` is the toolkit's own file, resolved through this skill's real path — never a signal about the target project, its maturity, or its graph. Where the resolution fails, say so once rather than skipping silently.

#### Scope
- Files: `references/lineage-v4.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, every review skill's preflight section, plus the version-display line in every `*/SKILL.md`
- New files: none
- Read-only: `lineage/` — read `ingress.py`, `model.py` and `cli.py` to state the behaviour exactly. Do not change them.

#### Definition of Done
- [ ] `references/lineage-v4.md` carries a named routing preflight covering all six states, positioned before the existing mechanics section
- [ ] The default on a missing base is **bootstrap and build up**; the text says so in one sentence a skimming agent cannot miss
- [ ] Every skill has an explicit prerequisite chain, and a pipeline skill on an empty graph names a **specific** review command, not a category
- [ ] Exactly one confirmation is required for the bootstrap — the chain is not turned into a questionnaire
- [ ] The anti-helpfulness rule is explicit, with both code citations
- [ ] Graphless mode is defined but reachable only by an operator declining the route, and its cost is stated where it is entered
- [ ] The greenfield exception is named as the only state where proceeding without a base is normal
- [ ] Every skill that touches the graph invokes the procedure by name; no skill restates it
- [ ] No skill instructs running `init`, `snapshot` or any graph write to "prepare" for a review
- [ ] Every command and error name used exists — verify each against `lineage/cli.py` and `lineage/model.py`
- [ ] The version-display rule states whose file `version.txt` is
- [ ] `./install.sh` runs clean and `python3 references/lineage-v4.py lint --root .` still runs

#### Edge cases
- Repo with a graph *and* stale pre-graph artifacts in `docs/` — the graph is authority; the old files are history. Routing must not offer them as a source.
- Monorepo where one component has a graph and another does not — state which identifier decides, or say explicitly that it is out of scope rather than leaving it to inference.
- The operator invoked a review skill but the repo has nothing worth reviewing yet — routing must be able to answer "nothing to do yet", not force a ceremonial audit.

#### Test scenarios
- **Manual trace, empty repo, `/impl-guide`:** the output proposes the specific root review, and after a yes the graph exists and the guide is built on it — not a graphless plan.
- **Manual trace, empty repo, `/extended-code-review`:** proceeds straight through; nothing pre-initializes; the ingest is the genesis.
- **Manual trace, migrated repo, `/start-impl`:** old reports present, no graph — the route reaches a root review, and the old artifacts are never offered as a source.
- **Manual trace, declined:** the operator says no to the bootstrap — the graphless path is entered explicitly, with its cost stated, and the transcript shows it was a choice.
- **Anti-test:** confirm no instruction anywhere tells a skill to run `init` before a root review.
- **Anti-test:** confirm no skill can reach the graphless path without having offered the route first.

#### Dependencies
- Blocked by: none (sequence after the content cards — it edits files those cards touch)
- Blocks: nothing

---

### IMPL-22: Reconcile the graphless-root admission — start-impl contradicts itself

**Source:** conversation — *"czy po tym impl guide będzie tak, że cokolwiek wywołam, skille same się zroutują?"*
**Severity/Priority:** medium
**Workstream:** H — cross-cutting sweep
**Model:** opus

#### Context

Routing only works if every skill has a legal destination for the state it detects. Two of the three pipeline skills do; the third contradicts itself, and it is the one where an operator most wants to make progress.

| Skill | Preflight scope | Graphless escape |
|---|---|---|
| `impl-guide` | [`:57`](../../impl-guide/SKILL.md:57) — "mandatory for every **continued flow**" | conditional by construction: a graphless root is not a continued flow |
| `impl-verify` | [`:60-68`](../../impl-verify/SKILL.md:60) — BLOCKED "unless the explicit detached-legacy" branch | named, with its own command |
| `start-impl` | [`:38`](../../start-impl/SKILL.md:38) — "**do this before reading or changing code**", unconditional | **none stated** |

`start-impl`'s INPUT admits the case at [`:26`](../../start-impl/SKILL.md:26): "For a graphless legacy root, list candidates only to ask for an exact path." Its preflight then requires an exact `guide_artifact_id`, `case_ids` and `attempt_id`, and declares `unavailable` to be BLOCKED with no exception. A graphless root cannot produce those IDs by definition. So the two sections describe different skills, nothing says which wins, and the resolution depends on which text the agent weighs more — in practice, BLOCKED.

This is the concrete reason a reader concludes that entering mid-pipeline is a dead end. The block itself is right whenever a *continuation* is claimed without evidence. What is wrong is that a run which never claimed to be a continuation is treated as a failed one.

#### What to do

1. Make `start-impl`'s preflight heading and opening sentence scope-explicit, matching `impl-guide/SKILL.md:57`: it governs **continuations**. A graphless root run is a different mode, not a failed continuation.
2. State what a graphless root run may and may not do, in one short block: it may read the guide and implement its cards; it produces no attempt, appends no event, binds no case, and its result is not verification input. Say that plainly rather than leaving it to be inferred from silence.
   **Define it, but do not make it attractive.** Per IMPL-20 the default on a missing base is to bootstrap from the entry point and build up; this mode exists so the state is *defined* rather than a dead end, and is entered only after the operator has been shown the route and declined it. The block must say that in its first sentence, or this card will have replaced a wall with a slide.
3. Keep every BLOCKED branch that applies to a real continuation exactly as it is. This card removes no guard — it separates two situations the text currently merges.
4. Check the same asymmetry in the review skills' preflight sections while you are here, and make their scoping sentence read the same way. One phrasing, used identically.

#### Scope
- Files: `start-impl/SKILL.md`, plus the scoping sentence in any review skill that shows the same merge
- New files: none
- Read-only: `lineage/`

#### Definition of Done
- [ ] `start-impl/SKILL.md:38`'s heading and opening sentence name the flow they govern
- [ ] A graphless root run has an explicit, findable description of what it may do and what it does not produce
- [ ] That description opens by naming itself a declined-route exception, not a co-equal mode
- [ ] `grep -n 'graphless' start-impl/SKILL.md` shows INPUT and the preflight agreeing rather than contradicting
- [ ] No BLOCKED branch that applies to a continuation was weakened — diff-check each one
- [ ] The three pipeline skills use one phrasing for the same distinction
- [ ] `./install.sh` runs clean

#### Edge cases
- An operator claims a continuation but supplies partial IDs — still BLOCKED. The graphless mode is for runs that never claimed one, not a way to downgrade out of a failed check.
- A repo that has a graph, where the *guide* is graphless — the run is a graphless root run against a repo that also has real cases; say which applies rather than leaving it ambiguous.

#### Test scenarios
- **Manual trace:** `/start-impl` on this very guide, in this repo, after the card lands — the output must state which mode it is in and proceed or route, never dead-end.
- **Anti-test:** a continuation with a missing `attempt_id` must still be BLOCKED.

#### Dependencies
- Blocked by: IMPL-20 (it defines the routing this card gives start-impl a destination in)
- Blocks: nothing

---

### IMPL-21: Document the two genesis paths, and flag the unconsumed one

**Source:** conversation — code reading during the routing design
**Severity/Priority:** low
**Workstream:** H — cross-cutting sweep
**Model:** opus

#### Context

There are two ways a graph can be initialized and the documentation describes neither clearly:

- **Inside `ingest_review`** — `lineage/ingress.py:305-313` calls `init_ledger` when heads are `GENESIS`. This is the path every normal project takes, and no SKILL.md mentions that it happens.
- **The standalone `init` command** — `lineage/cli.py:55-62`, documented at `references/lineage-v4.md:51-56` as a "checked two-event bootstrap batch". Grepping every SKILL.md for `lineage-v4.py init` returns **nothing**. No skill invokes it; it is reachable only by hand or through the legacy cutover.

Separately, `lineage/ingress.py:195` returns `"action": "initialize_and_ingest_review"` from the root-review preflight. That exact string appears **once in the whole repository** — nothing in `lineage/`, `tests/` or any skill consumes it. It is either informational by design or a half-wired hand-off, and a reader cannot tell which.

None of this is broken — the atomic path works. It is undocumented surface that invites exactly the wrong guess, which is how the previous version of IMPL-20 came to recommend running `init` first.

#### What to do

1. In `references/lineage-v4.md`, state plainly which genesis path is the normal one (inside the root-review ingest) and what `init` is actually for (fresh-root cutover and recovery). Two sentences, next to the existing `init` paragraph.
2. Record the unconsumed `initialize_and_ingest_review` action key as a **finding for a code review**, not a fix — this guide does not change `lineage/`. Put it where the next reviewer will see it: CLAUDE.md Known Issues, one line, naming the file and line.
3. Do not remove, rename or wire the action key. Deciding its fate is a code change with test implications and belongs to a review with the graph as its subject.

#### Scope
- Files: `references/lineage-v4.md`, `CLAUDE.md`
- New files: none
- Read-only: `lineage/`

#### Definition of Done
- [ ] The reference says which genesis path is normal and what `init` is for
- [ ] No text anywhere implies an operator should run `init` before a root review
- [ ] The unconsumed action key is recorded in Known Issues with `lineage/ingress.py:195`
- [ ] Nothing under `lineage/` or `tests/` changed
- [ ] `./install.sh` runs clean

#### Test scenarios
- **Grep:** `grep -rn "initialize_and_ingest_review" .` still returns exactly one hit in `lineage/ingress.py`, plus the new Known Issues line.

#### Dependencies
- Blocked by: none (sequence with IMPL-20 — same files)
- Blocks: nothing

---

## Execution plan

Every workstream owns its files exclusively, so all seven run in one parallel round. Cards within a workstream are sequential.

### Round 1 (parallel)
- **Agent 1 — Workstream A: definition and docs** — IMPL-11, IMPL-14 — files: `references/lineage-v4.md`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `CHANGELOG.md` — complexity: M — model: opus
- **Agent 2 — Workstream B: start-impl** — IMPL-5, IMPL-4 — files: `start-impl/SKILL.md` — complexity: M — model: opus
- **Agent 3 — Workstream C: impl-verify** — IMPL-13, IMPL-16 — files: `impl-verify/SKILL.md` — complexity: M — model: opus
- **Agent 4 — Workstream D: memory schema** — IMPL-12 — files: `references/memory-schema.md` — complexity: S — model: sonnet
- **Agent 5 — Workstream E: goal loop** — IMPL-15 — files: `references/goal-loop.md` — complexity: S — model: sonnet
- **Agent 6 — Workstream F: code review report** — IMPL-17 — files: `extended-code-review/SKILL.md` — complexity: S — model: sonnet
- **Agent 7 — Workstream G: delta reports** — IMPL-18 — files: `redo-code-review/SKILL.md`, `ux-review/SKILL.md`, `conversion-review/SKILL.md` — complexity: S — model: sonnet

Tier-1-only run: agents 1, 2 (IMPL-5 alone) and 3 (IMPL-13 alone), then round 2 in full.

### Round 2 (sequential, one agent) — cross-cutting sweeps
These edit files round 1 owns, so they cannot be parallel with it, and their order between themselves matters.

1. **IMPL-20** — self-routing preflight — files: `references/lineage-v4.md`, the three pipeline skills, every review skill's preflight, version-display line in every skill — complexity: M — model: opus
2. **IMPL-22** — graphless-root admission in start-impl — files: `start-impl/SKILL.md` — complexity: S — model: opus
3. **IMPL-21** — genesis paths — files: `references/lineage-v4.md`, `CLAUDE.md` — complexity: S — model: opus
4. **IMPL-19** — prose rename — repo-wide — complexity: M — model: opus

Order matters. IMPL-20 defines the routing, IMPL-22 gives start-impl a destination inside it, IMPL-21 records what the code does about genesis — all three write new prose, and IMPL-19 must rename that prose too. Running the sweep first would leave the newest text as the only place still speaking the old vocabulary.

### Round 3 (sequential) — integration
- Consistency sweep: every identifier one skill names is written by another; every rule lives in exactly one place; no top-level document contradicts a SKILL.md
- `./install.sh` clean, and `python3 references/lineage-v4.py lint --root .` still runs
- `git diff --stat` review — nothing under `lineage/`, `tests/` or `.review-lineage/` may appear, and nothing under `docs/` except this guide
- Changelog entry and version-bump proposal to the user (do not bump silently — the repo's policy is to ask)

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 7 parallel | 10 | M | opus, sonnet | none |
| 2 | 1 sequential | 4 | M | opus | Round 1 |
| 3 | 1 sequential | integration | S | opus | Round 2 |

## What this guide deliberately does not fix

- **Anything from the closed cards below.** In particular `references/chain-ledger.md` must never exist, and no card may add round-suffixed filenames, a written `latest` rule, or a `Carried-from` field.
- **Defect-class matching across locations.** The graph counts attempts per case; it cannot know that two findings in different files are one defect. The real defence is `start-impl/SKILL.md`'s root-cause rule — grep the class, warn at 2, stop and extract a shared mechanism at 3+ — which acts at fix time.
- **Any change under `lineage/` or `tests/`.** Several cards read that code to describe it accurately. If a card appears to need a code change, stop and report.

## Closed cards from the 1.9.0 plan

Kept as a record of what was proposed and why it was closed. Do not implement any of them.

| Card | Original proposal | Why closed |
|------|-------------------|------------|
| IMPL-1 | `references/chain-ledger.md`: round-suffixed filenames, markdown ledger, `latest` rule, reconstruct-never-refuse compat ladder, `Carried-from` | **now-wrong** — all five forbidden by `references/lineage-v4.md:15-31, :33-38, :149-150, :307-309`. Its one durable idea (the append is a numbered save step, not a template parenthetical) landed at `impl-guide/SKILL.md:145-151`, `start-impl/SKILL.md:427-434`, `impl-verify/SKILL.md:165-176` |
| IMPL-2 | impl-guide chain-aware input resolution, report-type whitelist, card `ID` + `Carried-from` | superseded — bare `docs/audits/*-v{N}.md` selection is no longer legal (`impl-guide/SKILL.md:48-55`), a resolver preflight must return `complete` (`:57-90`), cards carry Case ID / Hypothesis ID / Source artifact (`:177-180`) |
| IMPL-3 | start-impl round-suffixed report, pre-impl SHA, recorded card filter | superseded — immutable per-run reports (`start-impl/SKILL.md:427-429`), hard V4 preflight (`:38-56`), outstanding-case tracking (`:46-48`); the code anchor became the attempt's `base_ref_set`. Its one live residual is IMPL-13 |
| IMPL-6 | impl-verify chain adoption + cross-round status | mostly superseded — resolver adoption (`:44-62`), immutable verify reports (`:273-275`), unexecuted-guide detection in `lineage/resolver.py:420-433`, case-outcome vocabulary (`:405-407`), generalized source loading (`:38-41`). Residuals became IMPL-13 and IMPL-16 |
| IMPL-7 | extended-code-review delta routing; product-review RESOLVED branch | **now-wrong** — review-side closure is banned (`product-review/SKILL.md:365, :182-183`) and a filename-derived delta trigger is banned (`extended-code-review/SKILL.md:60-62`). The substance exists as fingerprint matching in `lineage/ingress.py:87-101`. Display residual became IMPL-17 |
| IMPL-8 | `First seen in v{X}` with fixed-in tracking | premise dead — matching is against the whole case set and no review may close a case. Display residual became IMPL-18 |
| IMPL-9 | goal-loop mutable ledger + identity-keyed stall | **now-wrong** — the ledger is banned (`references/goal-loop.md:33`); the identity rule landed at `:83`. The missing stop branch became IMPL-15 |
| IMPL-10 | CLAUDE.md / README / AGENTS.md sync | done by the 1.11.0–1.13.0 commits, except the `AGENTS.md:45` drift, which became IMPL-14 |

## How to run this in one session

`/start-impl` will refuse this file, correctly. Run it directly instead — paste this into a fresh session:

```text
Wykonaj docs/impl-guides/chain-lineage-tracking-impl-guide.md w repo
/Users/mkoslacz/Workspaces/claude/claude-skills.

NIE używaj /start-impl — ten guide nie ma lineage w grafie i resolver go
zablokuje, słusznie. Przeczytaj sekcję STATUS, potem wykonaj karty bezpośrednio
zgodnie z planem wykonania: runda 1 to siedem workstreamów równolegle (każdy ma
wyłączność na swoje pliki), runda 2 to JEDEN agent sekwencyjnie w kolejności
IMPL-20 → IMPL-22 → IMPL-21 → IMPL-19, a runda 3 to sweep i housekeeping.

Kolejność w rundzie 2 jest istotna: IMPL-20, IMPL-22 i IMPL-21 dopisują nową
prozę, a IMPL-19 ma ją też przemianować. Odwrotna kolejność zostawi
najnowszy tekst jako jedyny mówiący starym słownictwem.

Zakres: Tier 1 obowiązkowo (IMPL-11, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-5,
IMPL-13, IMPL-14), Tier 2 jeśli starczy kontekstu. Tier 2 jest naprawdę opcjonalny —
wycięcie go zostawia spójną całość, więc nie kombinuj z obchodzeniem trudności,
tylko raportuj i tnij.

NAJWAŻNIEJSZA REGUŁA, kontrintuicyjna, sprawdź ją w kodzie zanim cokolwiek
napiszesz w IMPL-20: root review sam inicjalizuje graf, atomowo
(lineage/ingress.py:305-313 — ingest_review woła init_ledger, gdy heads ==
GENESIS). Dlatego ŻADEN skill nie może z własnej inicjatywy odpalić `init`,
`snapshot` ani żadnego zapisu do grafu "w ramach przygotowania" do review —
`init` przesuwa graf z GENESIS, a root-review preflight
(lineage/ingress.py:187-190) zwróci wtedy `stale` /
ROOT_REVIEW_EXPECTS_EXISTING_GRAPH i zepsuje dokładnie to review, któremu
chciał pomóc. Routing ma jeden cel: brak case'ów → odpal review, review tworzy
graf. `init` należy wyłącznie do cutoveru fresh-root i recovery.

DOMYŚLNA ŚCIEŻKA w IMPL-20 i IMPL-22, nie odwróć jej: przy każdym wejściu skill
ma zbootstrapować od punktu wejścia i nadbudowywać dalej — czyli przejść łańcuch
wymagań w górę do root review, zaproponować je konkretnie (jedno potwierdzenie,
nie ankieta), a po zgodzie wrócić i zrobić to, o co poproszono, już na realnej
bazie. Tryb graphless ma być ZDEFINIOWANY (bo niezdefiniowany stan to ślepy
zaułek, który tu naprawiamy), ale osiągalny wyłącznie wtedy, gdy operator zobaczy
trasę i ją odrzuci. Nie jest równoległym trybem pracy i żaden skill nie może w
niego wpaść przez przypadek. Jedyny stan, którego nie da się wyroutować, to puste
repo greenfield — tam nie ma czego zrecenzować; nazwij to wprost i wskaż
/kickstart.

Twarde ograniczenia:
- references/chain-ledger.md NIE MOŻE powstać. Żadna karta nie wprowadza sufiksów
  -r{N}, spisanej reguły "latest" ani pola Carried-from — to są dokładnie te
  wnioskowania z nazw plików, które graf delegalizuje.
- IMPL-19 zmienia TYLKO prozę. Nie ruszaj ścieżki .review-lineage/v4/, nazw
  plików lineage-v4.md / lineage-v4.py ani identyfikatorów v4_* w kodzie — tam
  "v4" znaczy wersję formatu na dysku i jest poprawne. Po sweepie
  `python3 references/lineage-v4.py lint --root .` musi nadal działać.
- Żaden skill nie dostaje nowej możliwości tworzenia case'ów, obserwacji ani
  zamknięć. IMPL-20 dodaje routing, nie uprawnienia.
- Nie zmieniaj niczego pod lineage/, tests/ ani .review-lineage/. Kilka kart
  czyta ten kod, żeby go poprawnie opisać — każda nazwa komendy, pola i błędu
  ma być zweryfikowana w lineage/cli.py i lineage/model.py, nie zgadnięta.
  Jeśli karta wygląda, jakby wymagała zmiany w kodzie — zatrzymaj się i zgłoś
  (IMPL-21 jest właśnie takim przypadkiem: rejestruje znalezisko, nie naprawia).
- Nie ruszaj docs/audits/ ani docs/impl-guides/ poza tym jednym plikiem — to są
  sfinalizowane, zahashowane artefakty.
- Ten przebieg nie zapisuje żadnego zdarzenia w grafie.

Nie ma tu test runnera, builda ani lintera. DoD każdej karty to grepy i spójność
międzyplikowa — wykonaj je dosłownie. Na koniec: sweep spójności, ./install.sh,
git diff --stat, wpis do CHANGELOG i propozycja bumpa wersji do zatwierdzenia
(nie bumpuj po cichu).
```
