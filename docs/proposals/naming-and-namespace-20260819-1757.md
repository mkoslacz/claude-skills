# Naming and namespace — proposal

**Status:** proposal. Nothing here is adopted, and this document changes no name.
**Written:** 2026-08-19 17:57
**Measured at commit:** `2ca093debc58329f71b62461f7c25396d58be5ce`
**Commissioned by:** card `IMPL-10` of
`docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`,
for finding `OP-10` of `docs/audits/operator-findings-20260819-1515-operator-experience.md`
**Toolkit version:** 9.0.0

## What this document is, and what it is not

It answers four naming questions the operator asked, each with one recommendation, at least one
rejected alternative, and the blast radius of adopting it. Adoption is a separate operator act.

This file lives under `docs/proposals/`, which is outside both pathspecs
`references/finding_guard.py` reads (`docs/audits`, `docs/impl-guides` — the literal argument list
at `references/finding_guard.py:2079` and the directory pair at `:1474`). It therefore creates no
lifecycle state: no findings table, no decision row, no handoff block, and no finding identity. It
is prose the operator reads, not an artifact the graph derives anything from.

That claim was measured rather than asserted, with a control proving the measurement is sensitive:

```console
# this file staged, under docs/proposals/
$ python3 references/finding_guard.py check --root . --base HEAD
finding guard: ok (676 findings, 473 cards, 136 open); 630 artifacts in scope, 630 Git-visible, 0 changed since the base
$ git ls-files docs/audits docs/impl-guides | grep -c '\.md$'
630

# control: the same bytes staged under docs/audits/ instead
$ cp <this file> docs/audits/PROBE-scope-control.md && git add docs/audits/PROBE-scope-control.md
$ python3 references/finding_guard.py check --root . --base HEAD
finding guard: ok (676 findings, 473 cards, 136 open); 631 artifacts in scope, 631 Git-visible, 1 changed since the base
```

The in-scope count equals the tracked `.md` count of those two directories exactly, and moves when
a file enters one of them. The `0 changed` reading above is therefore a real exclusion, not a guard
that saw nothing. The control was removed and the count returned to 630.

Where this document says **unavailable**, it means a change that would break an artifact the
immutability guard forbids repairing. Unavailable options are named and closed here rather than
offered with a caveat.

## The distinction the whole proposal turns on

Not every mention of a name in an immutable document is equal.

- A mention that is a **record** — `**Toolkit version:** 9.0.0`, a sentence describing what
  `/start-impl` did in a past round — stays true after a rename. A historical report that records
  the tool that produced it is *supposed* to keep the old name.
- A mention that is an **instruction to run** — `Next: /impl-guide docs/audits/foo.md low` — names
  a command. After a rename it names a command that does not exist, in a file no one may rewrite.

Only the second kind is breakage, and it is measurable:

```console
$ grep -rlE '^[-*]? ?\*{0,2}Next:?\*{0,2}:? *`?/(impl-guide|start-impl|impl-verify|review-cycle|outcome-review)' docs/audits docs/impl-guides | wc -l
     281
$ grep -rhoE '^[-*]? ?\*{0,2}Next:?\*{0,2}:? *`?/[a-z-]+' docs/audits docs/impl-guides | grep -oE '/[a-z-]+$' | sort | uniq -c | sort -rn
 123 /impl-guide
  86 /start-impl
  67 /impl-verify
   5 /outcome-review
```

**281 immutable documents carry an executable next step naming one of four skills.** The pattern
searched for five; `review-cycle` returned zero, so the exposed set is exactly `impl-guide`,
`start-impl`, `impl-verify` and `outcome-review`. Renaming any of those four turns 281 committed
resumption points into dead ends, permanently. That is the number to reason with, not the 552 that
merely mention an invocation somewhere.

## Method

Every figure below was re-measured at the commit named above. The source report's own numbers were
re-run rather than copied; two came out different and are corrected in place.

| Claim | Command | Output |
|---|---|---|
| skills installed | `ls */SKILL.md \| wc -l` | `21` (20 at the report's commit, plus `toolkit-help`) |
| immutable corpus | `git ls-files docs/audits \| wc -l`; `git ls-files docs/impl-guides \| wc -l` | `128`; `505` — 633 files |
| files naming a delivery invocation | `git grep -l -E '/(impl-guide\|start-impl\|impl-verify)' -- docs/` | `553` (report said 545; the corpus grew) |
| …of those, immutable | same, `-- docs/audits docs/impl-guides` | `552` |
| executable `Next:` steps | see block above | `281` |
| `references` symlinks | `git ls-files -s \| grep 'references$'` | 21 entries, all blob `3dc6b5c60a06a7d1da28119999ea8f7b3d828aef` |
| allowlist naming a skill | `ls */SKILL.md \| sed 's#/SKILL.md##' \| paste -sd'\|' - > /tmp/n.txt; grep -nEf /tmp/n.txt .claude/settings.json` | **one hit** — `56:      "Bash(bash brain-memory/setup/doctor.sh*)",` |
| plugin manifest present | `find . -maxdepth 3 -name plugin.json` | no output |
| publish workflow | `ls .github/workflows/`; `grep -rln 'pypi\|twine\|npm publish' .github/` | `tests.yml`; no output |

The report's claim that "the settings allowlist names no skill" is **wrong at this commit**: the
allowlist grants `bash brain-memory/setup/doctor.sh*`. Renaming `brain-memory` silently revokes that
grant — the entry keeps pointing at a path that no longer exists, and the operator meets a
permission prompt with no explanation. It is one line, but it is a real touchpoint and it was
recorded as zero.

---

## Axis A — invocation namespace and discoverability

### What is true today

`install.sh` links every directory containing a `SKILL.md` by `basename` into two flat targets,
`$HOME/.claude/skills` and `$HOME/.codex/skills`. The invocation name is the directory name,
unprefixed. There is no `.claude-plugin/plugin.json` anywhere in the repository.

Both runtimes do support namespacing that this repository uses for neither:

- **Claude Code** (primary source: `https://code.claude.com/docs/en/plugins`, read 2026-08-19). The
  manifest's `name` field is the "Unique identifier and skill namespace. Skills are prefixed with
  this (e.g., `/my-first-plugin:hello`)." Skills must sit at `skills/<name>/SKILL.md` under the
  plugin root. The same page states the coexistence rule that matters here: "Plugin skills are
  namespaced as `/plugin-name:skill-name`, so the original `/skill-name` and the plugin copy both
  remain available rather than one overriding the other."
- **Codex** (primary source: `https://learn.chatgpt.com/docs/build-skills`, read 2026-08-19). The
  directory name is the invocation identifier and **there is no namespace or prefix system for
  direct skill folders**. Distribution is via plugins, and that page documents no namespace for
  them either. It does document the collision behaviour: "If two skills share the same name, Codex
  doesn't merge them; both can appear in skill selectors."

### Recommendation A1 — keep flat, unprefixed directory basenames

Adopt: no prefix, no rename. Treat the `description:` frontmatter as the discovery surface and
`toolkit-help` plus README's per-skill table as the index.

Three reasons, in order of weight.

1. **The name is not how a skill is found.** The repository's own routing contract measures
   selection by "inverse-description-frequency token overlap over the `description:` frontmatter of
   every installed skill" (`tests/fixtures/skill-behaviour/routing-briefs.json`, key `matcher`),
   across 48 briefs of which 47 resolve to a single owner. A prefix shared by all 21 skills has a
   document frequency of 21/21, so an IDF-weighted matcher gives it a weight of zero. It would add
   literally nothing to the mechanism that actually routes work, while costing the operator four or
   five keystrokes on every manual invocation forever.
2. **It cannot be applied to the corpus.** 281 immutable documents name a skill as an executable
   next step. See "unavailable", below.
3. **The gap the operator felt is being closed by other means.** `toolkit-help` landed in this same
   round and answers "which skill do I use for X"; README's `## Skills` region became one row per
   skill with its purpose. Both address discoverability without touching a name. (Neither is
   finished: at this commit `toolkit-help` is still absent from all three inventory regions, which
   is a wave-4 integration item, not a naming question.)

### Recommendation A2 — a plugin manifest, only if and when the toolkit is distributed

If the toolkit is ever published for other people to install, add `.claude-plugin/plugin.json` at
the repository root with `name` set to the package name chosen in Axis D. That yields
`/{package}:impl-guide` on Claude Code **in addition to** the flat `/impl-guide` a local
`install.sh` gives, per the coexistence rule quoted above. It is a distribution decision, not a
naming decision, and it should be taken when distribution starts and not before.

Its real cost is structural, not nominal, and is worth recording now so it is not discovered later:
the plugin layout requires `skills/<name>/SKILL.md`, so all 21 directories move one level down. That
moves six `*/SKILL.md` glob sites (`tests/test_lightweight_contract.py:930`,
`tests/test_skill_behaviour.py:237` and `:1967`, `tests/test_version_consistency.py:135`,
`tools/skill_payload_budget.py:65`), both `$REPO_DIR/*/` loops in `install.sh`, `uninstall.sh`, and
the 21 `references` symlinks, whose relative target becomes `../../references` — still one shared
blob, just a different one. No invocation name changes, so no immutable document breaks.

### Rejected alternative — a universal directory prefix (`rd-`, `rdt-`, `plumb-`)

This is the shape the operator's brief floated ("perhaps a common prefix"), and it is
**unavailable**, not merely unattractive. Every one of the 20 pre-existing skills is named by
immutable documents; four of them appear in 281 executable next steps. A prefix renames all 21
directories at once, so it maximises exactly the damage the corpus cannot absorb.

The obvious escape — keep the old directory as a compatibility shim — was weighed and rejected. A
shim is a full skill slot: `install.sh` refuses to install any directory without a resolving
`references` symlink, `tools/skill_payload_budget.py` measures it, the routing fixture needs a brief
for it, and the three inventory regions need a row. Two directories with the same description also
collide in exactly the way the Codex documentation describes ("both can appear in skill selectors").
Twenty-one shims to preserve twenty-one names is a worse repository than the one that has no prefix.

### Rejected alternative — repackage as a plugin now, and drop the flat install

Rejected because it converts every invocation to `/{package}:{skill}` and therefore breaks the same
281 next steps a prefix would, while also paying the structural cost of A2 immediately for a
distribution that has not started. The `[project]` table exists so `pip install -e .` works locally;
nothing in the repository publishes anything (`ls .github/workflows/` is `tests.yml` alone).

### What happens to a Codex install under any prefix scheme

Required by this card's edge case, and it is the strongest single argument against A2-as-a-rename:
**a Claude plugin namespace does not reach Codex at all.** Codex's own documentation gives direct
skill folders no namespace, and gives plugin-packaged skills no documented namespace either. So a
namespace adopted through `plugin.json` would exist on one runtime and not the other, and the
operator would type two different things for the same skill depending on which agent they were in.
The only namespace form that is genuinely cross-runtime is a prefix baked into the directory name,
which is the option ruled unavailable above. That asymmetry is why A1 recommends no namespace at
all rather than a Claude-only one.

### Blast radius, Axis A

| Change | Cost |
|---|---|
| Adopt A1 (no prefix) | zero — it is the status quo, made explicit |
| Adopt A2 later (plugin manifest) | 6 glob sites, 2 install scripts, 21 symlink targets, 1 new manifest; **0 invocation names, 0 immutable documents** |
| Any universal prefix | 21 directories; 11–60 live tracked files each; **281 immutable executable next steps dead** — unavailable |

---

## Axis B — family and word-order consistency

### What is true today

Word order is genuinely inconsistent, and the inconsistency is load-bearing in exactly one place —
the delivery family, where `impl` leads twice (`impl-guide`, `impl-verify`) and trails once
(`start-impl`). `review` is a suffix in nine skills, a prefix in one (`review-cycle`), and the
toolkit's only plural in one (`merge-reviews`).

Four groupings of the same skills exist and three of them disagree:

| Source | Groups | Enforced |
|---|---|---|
| `tests/fixtures/skill-behaviour/families.json` | `review`, `delivery`, `experience`, `design`, `memory`, plus `unassigned` | **yes** — `tests/test_skill_behaviour.py` fails when a new skill is in neither |
| `AGENTS.md` `## Skills` | Setup, Review, Design, Consolidation, Delivery, Context | no |
| `README.md` `## Skills` | Project setup, Code review, Product review, Design, Consolidation, Delivery, Context | no |
| `CLAUDE.md` `## Skill map` | no group column at all — 14 ad-hoc clusters | no |

The disagreements are not cosmetic. `vault-review` is in `memory` in the fixture, under "Review" in
`AGENTS.md`, and under "Product review" in `README.md`. `merge-reviews` and `open-threads` are in
`review` in the fixture and in a separate "Consolidation" group in both prose files. The fixture's
`experience` family has no counterpart name anywhere in prose.

### Recommendation B1 — freeze two rules, and apply them to new names only

- **Rule 1 (review family).** A skill that emits a review report is `{subject}-review`, singular.
  Nine skills already comply.
- **Rule 2 (action skills).** A skill that performs an act is `{verb}-{object}` in English
  imperative order: `start-impl`, not `impl-start`.

Both rules are stated for names not yet fixed. The existing violations are unavailable to repair:
`merge-reviews` is named by 5 immutable documents, `impl-guide` by 222, `impl-verify` by 242. Under
Rule 2, `impl-guide` and `impl-verify` are the outliers and `start-impl` is the compliant one —
which is the opposite of what a majority vote would conclude, and is a good reason to write the rule
down rather than let the next name be argued from the two loudest examples.

Applying the rules to the nine names this round introduces is the whole point of stating them; that
is the table further down.

### Recommendation B2 — collapse the four groupings to one derived source

Make `families.json` the single source of group names and have `README.md`, `AGENTS.md` and
`CLAUDE.md` use those five labels plus one for `unassigned`. No skill is renamed, no fixture key
changes, and the enforced grouping stops being the one grouping a reader never sees.

With Recommendation D, this is one of only two changes in this document that is available today,
cheap, and fixes a live inconsistency rather than merely preventing a future one. It is the cheaper
of the two, which is why the adoption order puts it first.

### Rejected alternative — make the prose the source and rewrite the fixture

Rejected because the fixture's family keys are not just labels: they are the keys of
`tests/fixtures/skill-behaviour/context-budget.json`, each with a recorded ceiling, a measured
maximum and a remeasurement history whose arithmetic a test checks. Renaming `experience` to
"Product review" to match README would move budget keys and invalidate a history that exists to be
auditable, in exchange for a nicer word.

### Rejected alternative — rename the three word-order outliers

`impl-guide` → `guide-impl`, `impl-verify` → `verify-impl`, `merge-reviews` → `merge-review`.
**Unavailable**: 222, 242 and 5 immutable documents respectively, and `impl-guide` and `impl-verify`
together account for 190 of the 281 executable next steps.

### Blast radius, Axis B

| Change | Cost |
|---|---|
| Adopt B1 (rules for new names) | zero for existing names; constrains future ones |
| Adopt B2 (one grouping) | three prose regions in three files; no fixture, no rename, no test |
| Rename any word-order outlier | unavailable |

---

## Axis C — finding classes

### What is true today

`FINDING_TOKEN` at `references/finding_guard.py:78` is a single regex alternation:

```text
(?:CR|LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d+
```

Live first-cell rows in this repository's own corpus, counted with
`grep -rhoE "^\| (CR|LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-[0-9]+" docs/`:

| Class | First-cell rows here | Any mention here |
|---|---|---|
| `IV-nn` | 252 | — |
| `CR-nn` | 249 | — |
| `OP-nn` | 224 | — |
| `LCR-nn` | 56 | — |
| `EFF-nn` | 12 | — |
| `UX-nn` | 0 | 2 |
| `PR-nn` | 0 | 1 |
| `CONV-nn`, `LEG-nn` | 0 | 0 |
| `VAULT-nn` | 0 | **0** |

The five silent classes are not dead: they fire in *target* repositories, which this corpus is not.
`VAULT-nn` is the exception — it has zero occurrences of any kind, anywhere.

### The asymmetry that decides this axis

Adding a class to the alternation is backward compatible and position independent. Removing one is
**silent**: an unmatched prefix is not an error, it is simply not an identity. Measured directly
against the literal read from disk:

```console
$ python3 -c "<read FINDING_TOKEN from references/finding_guard.py, rebuild FINDING_ID and ANY_ID>"
FINDING_TOKEN literal read from disk: (?:CR|LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d+
  CR-01    FINDING_ID=True  ANY_CASE=True  ANY_ID=True
  PROD-01  FINDING_ID=False ANY_CASE=False ANY_ID=False

alternation with CR removed: (?:LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d+
  CR-01    matches=False
  LCR-01   matches=True
```

Adding `PROD` in either position leaves every existing token matching:

```text
append   PR-01:F=1,A=1 PROD-01:F=1,A=1 CR-01:F=1,A=1 LCR-01:F=1,A=1
prepend  PR-01:F=1,A=1 PROD-01:F=1,A=1 CR-01:F=1,A=1 LCR-01:F=1,A=1
```

So: **no finding class may ever be renamed or removed**, and any change to this vocabulary is an
addition. Everything below follows from that.

### Recommendation C1 — `PR-nn` collides with "pull request"; add `PROD-nn` beside it

Add `PROD` to the alternation, have `product-review` emit `PROD-nn` in new reports, and keep `PR` in
the alternation permanently. Cost: one alternation edit, one glossary row in
`references/review-lifecycle.md`, one line in `product-review/SKILL.md`.

Keeping `PR` matters more than this corpus shows. The single `PR-` occurrence here is prose inside a
verification report listing example IDs, not a row — so nothing in *this* repository would break.
But `product-review` runs against target repositories, and any of them may hold real `PR-nn` rows
this repository has never seen. `FINDING_TOKEN` is the vocabulary those repositories are parsed
with, so the alternation must stay a superset of every class ever emitted, not of every class
visible here.

Rejected alternative: rename `PR` to `PROD` by dropping `PR` from the alternation. **Unavailable** —
demonstrated above, the drop is silent rather than loud.

### Recommendation C2 — keep `CR-nn` and `LCR-nn` separate

The split is real, not accidental: `extended-code-review` and `redo-code-review` share a corpus by
design (a delta re-audit reuses the IDs it is comparing against), while `latest-changes-review`
reviews a diff and cannot reuse them. Merging them is also unavailable — 56 first-cell `LCR-` rows
would stop being identities silently.

Rejected alternative: fold `LCR-nn` into `CR-nn` because "all three are code reviews". Rejected on
both counts above.

### Recommendation C3 — keep `VAULT-nn`

It is the only class removable at zero *measured* cost today: zero occurrences anywhere. Keep it
anyway. Removal buys nothing — the alternation is one line and the glossary row already states the
emptiness — while re-adding it later costs a round, and a `vault-review` run in a real vault is
exactly when someone would discover it had been deleted.

Rejected alternative: delete it as dead vocabulary. Rejected because emptiness in *this* repository
is not evidence about the repositories the class exists for.

### Recommendation C4 — a written rule for any future class

A new prefix is 2–5 uppercase A–Z characters, carries no digits, and must not be a common
industry acronym with a competing reading. `PR` is the one existing violation and C1 is its remedy.
The length bound is descriptive of what already exists (`CR` at 2, `VAULT` at 5) rather than a new
constraint, which is why it can be adopted without touching anything.

### Recommendation C5 — leave `design-prototype` without a class

It emits a prototype package, not findings; routing its review output through the review skills'
classes is correct, not laundering. A `PROTO-nn` class would create identities in a package the
lifecycle explicitly treats as evidence and never as an effect source.

Rejected alternative: mint `PROTO-nn` so every skill owns a class. Rejected — symmetry is not a
reason to create lifecycle identity for an artifact the contract keeps outside it.

### Blast radius, Axis C

| Change | Cost |
|---|---|
| Add `PROD` (C1) | 1 regex line, 1 glossary row, 1 skill line; backward compatible, demonstrated |
| Adopt C4's rule | prose only |
| Rename or remove **any** live class | unavailable — silent unparse of up to 252 rows |

---

## Axis D — package identity

### What is true today

Four front pages give four different self-names, and the only Python package is `tools`:

```console
$ head -1 README.md AGENTS.md CLAUDE.md; grep -n '^name' pyproject.toml
# Claude Code & Codex Review Toolkit
# Codex Skills
# Claude Code & Codex Skills
6:name = "claude-skills"
```

`claude-skills` is also operator-visible at runtime. Five skills print it on every run:

```console
$ grep -rn "display target" */SKILL.md | grep claude-skills
brain-memory/SKILL.md, learn-project/SKILL.md, kickstart/SKILL.md,
latest-changes-review/SKILL.md, session-wrap-up/SKILL.md
    -> `*claude-skills v{version}*` at the start of output
```

The other fifteen display `**Toolkit version:**`, which is name-neutral. Nothing publishes the
package: the only workflow is `tests.yml`, and no file mentions `twine`, PyPI or `npm publish`.

### Recommendation D — adopt one name: `plumbrule`

Use it as the H1 of `README.md`, `AGENTS.md` and `CLAUDE.md`, as `[project] name` in
`pyproject.toml`, and as the version-display string in the five skills that print one.

**Why the word.** A plumb rule is the mason's tool: a weighted line hung against a fixed straight
board, used to check that a wall is true against an independent reference rather than against
itself. That is precisely what this toolkit is — a fixed contract, an independently measured
verification, and a refusal to let the thing being checked grade itself. It names no vendor and no
runtime, which is the operator's stated objection to `claude-skills`: the toolkit runs in Codex too.
It is one word, pronounceable, and typeable without a hyphen decision.

**Availability, checked 2026-08-19 against primary sources.** Recorded so no one re-checks:

| Namespace | Source | Reading |
|---|---|---|
| PyPI | `https://pypi.org/pypi/plumbrule/json` | `HTTP 404 Not Found` — free |
| npm | `https://registry.npmjs.org/plumbrule` | `HTTP 404 Not Found` — free |
| GitHub owner | `https://github.com/plumbrule` | `HTTP 404 Not Found` — free |
| Claude official marketplace | local `~/.claude/plugins/marketplaces/claude-plugins-official/.claude-plugin/marketplace.json`, 203 plugins | not present — free |
| Web / trademark | search for `"plumbrule" software OR company OR trademark` | no exact match; nearest neighbours are `Plumbr` (APM, acquired by Splunk) and `Plumbata` — neither is a collision |

Names checked and **taken**, recorded so they are not proposed again:

| Candidate | Where it is taken |
|---|---|
| `plumbline` | PyPI 0.0.6 ("Python for comparing EPT and DEM data"); npm 10.0.9 (Angular testing utility) |
| `straightedge` | PyPI 0.2.0 (deterministic SVG/Manim diagrams) |
| `assayer` | PyPI 1.0.1 (multi-LLM prompt comparison) |

The pattern is worth stating: the single-word English-noun namespace on PyPI is effectively
exhausted, and a name that survives the check will be a compound, a coinage, or an archaism. All
three of the above were plausible and all three were gone.

**A caution on the strength of this check.** A 404 on PyPI, npm and a GitHub handle establishes that
the name is unregistered today. It is not a trademark clearance. If the toolkit is ever published
commercially, a real search is a separate step this document does not substitute for.

### Rejected alternative — keep `claude-skills`

Rejected on the operator's own ground: it names one of the two runtimes the toolkit serves, and it
describes the repository's contents rather than what it does. Its apparent availability on the
official marketplace is an accident of nobody having claimed a generic string, not evidence of a
good name.

### Rejected alternative — rename the checkout directory too

The repository currently lives at `/Users/botmateusz/workspaces/claude/claude-skills`, and that
absolute path is a key in `~/.codex/config.toml` (`[projects."/Users/.../claude-skills"]`) and the
target of all 21 symlinks in `~/.claude/skills` and `~/.codex/skills`. Renaming the *name* and
renaming the *checkout path* are independent decisions; only the first is proposed. If the path
moves, `./install.sh` must be rerun — it replaces dangling links — and the Codex project key must be
updated by hand.

### Blast radius, Axis D

| Touchpoint | Count | Kind |
|---|---|---|
| `pyproject.toml` `[project] name` | 1 | free — `packages = ["tools"]` is the import name and does not change |
| Front-page H1s | 3 | prose |
| Version-display targets | 5 skill files, 1 line each | operator-visible |
| `brain-memory/setup/README.md` | 1 | prose (Polish) |
| `README.md` clone instructions | 2 lines | tied to the GitHub repository name, not to this decision |
| Immutable documents naming `claude-skills` | 234 total tracked hits, the great majority under `docs/` | **not breakage** — a report recording the tool that produced it is a true historical record |

Axis D is the cheapest of the four and the only one where the mentions in immutable documents cost
nothing at all.

---

## The nine provisional names

Seven come from the guide that commissioned this proposal (`operator-brief`, `toolkit-help`,
`guide-me`, `handover`, `pragmatic-review`, `progress-status`, `memory-curate`); two come from
`docs/impl-guides/session-learnings-impl-guide-20260819-1620.md` (`session-learnings`,
`ingest-learnings`). Measured footprint at this commit:

| Provisional name | On disk | Tracked files naming it | …immutable | …live wiring | Rename cost **now** |
|---|---|---|---|---|---|
| `operator-brief` | no | 1 | 1 | 0 | free |
| `toolkit-help` | **yes** | 3 | 1 | 2 | one directory + 1 line in `review-cycle/SKILL.md` |
| `guide-me` | no | 3 | 3 | 0 | free |
| `handover` | no | 27 | 19 | **8** | free — but the hits are a word collision, not planning; see below |
| `pragmatic-review` | no | 3 | 3 | 0 | free |
| `progress-status` | no | 3 | 3 | 0 | free |
| `memory-curate` | no | 1 | 1 | 0 | free |
| `session-learnings` | no | 6 | 5 | 1 | free |
| `ingest-learnings` | no | 3 | 3 | 0 | free |

The counts are occurrences of the *string*, so they measure two different things and the difference
matters. For eight of the nine the hits are guides and reports *planning* the skill — naming it as
future work, never as an executable next step — so none of those eight is yet a resumption point
and the window to rename is open. It closes the moment the first report writes `Next: /{name} …`.

`handover` is the ninth, and its 27 hits are not planning references at all.

### `handover` is the one name with a real collision, and it should change

They are the word already meaning something else in this toolkit.
`BlockedHandover` is a live class in `references/review-cycle-phase-contract.py:1973`, with
its own evidence invariants; `references/goal-loop.md` calls the iteration ledger an "immutable
handover artifact on stop"; `references/prototype-delivery-phase-machine.md` and
`impl-verify/SKILL.md` both use "handover" for a terminal blocked state; and
`docs/impl-guides/handover-20260819-1630.md` is a lifecycle artifact whose filename is the word.

Naming a skill `handover` makes "the handover" ambiguous between a terminal blocked state the phase
machine produces and a skill an operator invokes — in a toolkit where the phase machine's blocked
handover is a load-bearing concept. Suggested instead: **`wip-handoff`** or **`park-work`**. It is
free to change today and expensive once the first `Next:` field names it.

### The other eight, against the Axis B rules

| Name | Rule | Verdict |
|---|---|---|
| `pragmatic-review` | Rule 1, `{subject}-review` | complies |
| `toolkit-help` | neither — noun-noun | acceptable; it is not an action and not a review. Already landed |
| `operator-brief` | neither — noun-noun | acceptable, same reason; it names the artifact it produces |
| `progress-status` | neither — noun-noun, and both nouns say the same thing | suggest `show-progress` (Rule 2) |
| `guide-me` | Rule 2, but the object is the operator | suggest `next-steps` or `what-now`; `guide-me` also reads as a near-synonym of `impl-guide`, which is a routing hazard on a description matcher that already competes on the token *guide* |
| `memory-curate` | Rule 2 inverted | suggest `curate-memory` |
| `session-learnings` | noun-noun, names the artifact | acceptable |
| `ingest-learnings` | Rule 2 | complies |

Every suggestion above is free today. None is proposed as a change to make now: the operator has
fixed this round's scope at proposal-only, and adoption is a separate act.

---

## Consolidated blast radius

**Free — no artifact, immutable or live, is affected.**

- All 21 `references` symlinks share one blob (`3dc6b5c60a06a7d1da28119999ea8f7b3d828aef`), and its
  content is the relative string `../references`. A rename of any skill does not touch it.
- `docs/proposals/` is outside both of the guard's pathspecs, so this document adds no lifecycle
  state and needs no closure.
- Renaming any of the nine provisional names, today.
- The 234 `claude-skills` mentions in committed reports: records, not instructions.

**Cheap — a bounded number of live tracked files.**

- Renaming one of the 20 pre-existing skills touches 11–60 live tracked files plus its own
  directory — `merge-reviews` 11, `brain-memory` 18, `impl-guide` 60. `AGENTS.md`, `CHANGELOG.md`,
  `CLAUDE.md` and `README.md` are in every one of those sets. `toolkit-help`, added this round, is
  the outlier at 1.
- One entry in `.claude/settings.json` names `brain-memory/setup/doctor.sh`. **The source report
  recorded this as zero.**
- `TARGET_EXEMPTIONS` in `tools/skill_payload_budget.py` is keyed by skill directory name (today,
  only `design-prototype`).
- Six `*/SKILL.md` glob sites derive the skill inventory; they are name-blind but depth-sensitive,
  so a rename is free to them and a `skills/` level is not.

**Expensive but possible.**

- Adopting the plugin layout (A2): 6 glob sites, 2 install scripts, 21 symlink targets, 1 manifest.

**Unavailable — would break an artifact the immutability guard forbids repairing.**

- Renaming any of the 20 pre-existing skills. Four of them (`impl-guide`, `start-impl`,
  `impl-verify`, `outcome-review`) appear in **281 immutable executable next steps**.
- Any universal directory prefix, which is that rename twenty-one times over.
- Renaming or removing any finding class in `FINDING_TOKEN`. The failure is silent, not loud: an
  unmatched prefix stops being an identity rather than raising an error, so up to 252 rows would
  quietly cease to exist as findings.

---

## Two things this proposal deliberately does not resolve

**1. The Codex install path may have moved.** `install.sh` links into `$HOME/.codex/skills`, and
that directory exists on this machine holding this repository's 21 symlinks plus a `.system/`
directory of OpenAI-bundled skills — evidence the path is live for the installed version. But the
current primary source (`https://learn.chatgpt.com/docs/build-skills`, read 2026-08-19) lists the
scanned directories as `$CWD/.agents/skills`, its parents, `$REPO_ROOT/.agents/skills`,
`$HOME/.agents/skills`, `/etc/codex/skills`, and bundled skills — with no mention of
`~/.codex/skills`. `ls -d ~/.agents/skills` returns `No such file or directory`. Whether the install
target is legacy-but-supported or silently dead cannot be settled from here; it is an install
correctness question, not a naming one, and it wants its own measurement.

**2. The allowlist correction.** `.claude/settings.json` grants
`Bash(bash brain-memory/setup/doctor.sh*)`. This contradicts the source report's "the settings
allowlist names no skill" and interacts with `CLAUDE.md`'s existing rule about pruning an allowlist
entry once the file it names retires. It is recorded here because it is a rename touchpoint; acting
on it is not this document's business.

## If the operator adopts, a suggested order

1. **B2** — one grouping, three prose regions. Cheapest, fixes a live disagreement, no risk.
2. **D** — one package name. Cheap, and every day it waits adds reports carrying a fifth self-name.
3. **The provisional names**, `handover` first, while all nine are still free.
4. **C1 and C4** — `PROD` beside `PR`, and the written rule for future classes. Additive and
   demonstrated safe.
5. **A1** — record "no prefix" as a decision rather than an accident, so the question stops
   being reopened.
6. **A2** — only if and when the toolkit is distributed.

Steps 1–5 rename nothing that any immutable document names, and none of them requires the other.
