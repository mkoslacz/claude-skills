# Operator findings — the three naming changes the operator adopted

**Generated:** 2026-08-19 22:33:00
**Source:** operator decision of 2026-08-19 on `docs/proposals/naming-and-namespace-20260819-1757.md`, the proposal `IMPL-10` emitted. Of its four axes the operator adopted three — the package name, the `PROD-nn` finding class, and one source for the group labels — and declined the fourth, the frozen rule for future skill names.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Route:** `direct-change` (reference-free change to a standard delivery entry)

## How this was measured

The proposal is analysis, not a lifecycle source: it mints no finding identity, and its own counts
were taken mid-round against 21 installed skills where there are now 27. Every figure below was
therefore re-derived against `9db541b` rather than copied, and each claim names the command that
produced it. Nothing here was implemented.

Two axes of the proposal are deliberately absent. **Axis A — a shared invocation prefix — is not a
finding, because the proposal measured that it would not work**: the routing matcher weighs tokens
by inverse document frequency, so a prefix present in every skill has a document frequency of 27/27
and contributes zero to any score. It would lengthen every name and move no ranking. **Axis B1 — a
frozen naming rule for future skills — the operator declined**, and that is recorded as a decision
rather than carried as an open finding.

## Research evidence

| Evidence ID | Kind | Exact source | Reading | Status | Supports |
|---|---|---|---|---|---|
| E-01 | local | `head -1 README.md AGENTS.md CLAUDE.md`; `grep '^name' pyproject.toml` | four different self-names: `# Claude Code & Codex Review Toolkit`, `# Codex Skills`, `# Claude Code & Codex Skills`, `name = "claude-skills"` | observed | `OP-01` |
| E-02 | local | `references/finding_guard.py:78` | `FINDING_TOKEN = r"(?:CR&#124;LCR&#124;PR&#124;UX&#124;CONV&#124;LEG&#124;VAULT&#124;IV&#124;OP&#124;EFF)-\d+"`; `grep -c 'PROD' references/finding_guard.py` → `0` | observed | `OP-02` |
| E-03 | local | `references/review-lifecycle.md:31` and `references/conversion-review-modes.md:16` | two files enumerate the accepted prefixes for a reader, and `tests/test_skill_behaviour.py` derives the set from `FINDING_TOKEN` and asserts both enumerations equal it — so the vocabulary has one machine source and two guarded copies | observed | `OP-02` |
| E-04 | local | the `Group` column of `README.md`'s `## Skills` table, against `tests/fixtures/skill-behaviour/families.json` | README carries **8** hand-written labels — `Project setup`, `Code review`, `Product review`, `Design`, `Consolidation`, `Delivery`, `Operator`, `Context` — while the fixture enforces **5** families: `review`, `delivery`, `experience`, `design`, `memory`. Exactly **2** overlap, `delivery` and `design` | observed | `OP-03` |
| E-05 | local | `docs/proposals/naming-and-namespace-20260819-1757.md`, Axis A | the routing matcher weighs tokens by inverse document frequency; a prefix shared by every installed skill therefore contributes zero to every score | reported | boundary |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ med. | package identity | **The repository calls itself four different things, and none of them is a name.** `README.md` says "Claude Code & Codex Review Toolkit", `AGENTS.md` says "Codex Skills", `CLAUDE.md` says "Claude Code & Codex Skills", and `pyproject.toml` says `claude-skills` (`E-01`). Three of the four name a vendor for a toolkit that also runs under Codex, which is the operator's stated objection; the fourth is a directory name doing duty as an identity. There is no string a person or a document can use to refer to the thing. | Adopt the proposal's Axis D: one name, `plumbrule`, as the H1 of all three documents, as `[project] name` in `pyproject.toml`, and in the version-display string of the skills that print one. A plumb rule is the mason's weighted line checked against a fixed independent reference rather than against the wall itself, which is what this toolkit is; it names no vendor and no runtime. Rename no skill, no directory and no finding class — this is the package's own name and nothing else. |
| OP-02 | ⚠️ med. | finding vocabulary | **`PR-nn` reads as "pull request" and means "product review".** The alternation at `references/finding_guard.py:78` carries `PR` and nothing else claims that space (`E-02`). Every reader of a `PR-03` row has to know the toolkit's private vocabulary to avoid the obvious wrong reading, and the obvious wrong reading is the single most common two-letter abbreviation in this domain. | Add `PROD` to the alternation and have `product-review` emit `PROD-nn` in new reports. **Keep `PR` in the alternation permanently**, and say why in the same place: `product-review` runs against target repositories that may hold real `PR-nn` rows this repository has never seen, and `FINDING_TOKEN` is the vocabulary those repositories are parsed with, so the alternation must stay a superset of every class ever emitted rather than of every class visible here. The blast radius is small and fully guarded: one alternation, one glossary row in `references/review-lifecycle.md`, the `stable ID:` sentence that a test requires to equal the derived set, the tracked-vocabulary list in `references/conversion-review-modes.md` under the same requirement, and one line in `product-review/SKILL.md` (`E-03`). |
| OP-03 | 💡 low | documentation grouping | **The grouping a reader sees has never been checked, and the grouping the tests enforce is invisible to a reader.** `README.md`'s `## Skills` table groups the toolkit under 8 hand-written labels; `families.json` enforces 5; exactly 2 of them coincide (`E-04`). So a newcomer learns a taxonomy no guard has ever validated, while the taxonomy that decides context budgets, routing families and evidence obligations appears nowhere they will look. Nothing is wrong today because nothing connects them — which is also why nothing would notice if they drifted further. | Make `families.json` the single source of the group labels and have `README.md`, `AGENTS.md` and `CLAUDE.md` use those five plus one for `unassigned`. No skill is renamed and no fixture key changes; the enforced grouping simply stops being the one grouping a reader never sees. If a label reads badly in prose, change it in the fixture so both move together — that is the point of having one source. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-01` | the distinct self-names the repository presents | `python3 -c "import pathlib,re; names=[pathlib.Path(f).read_text().splitlines()[0].lstrip('# ').strip() for f in ('README.md','AGENTS.md','CLAUDE.md')]; names.append(re.search(r'^name = \"(.+)\"', pathlib.Path('pyproject.toml').read_text(), re.M).group(1)); print(sorted(set(names)))"` | four distinct strings: `Claude Code & Codex Review Toolkit`, `Claude Code & Codex Skills`, `Codex Skills`, `claude-skills` |
| `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-02` | whether the finding vocabulary offers a product-review class that does not read as "pull request", while still accepting the old one | `python3 -c "import sys;sys.path.insert(0,'tests');from test_skill_behaviour import guard_finding_prefixes as g; p=g(); print(sorted(p), 'PROD' in p, 'PR' in p)"` | the ten current prefixes, `False`, `True` |
| `docs/audits/operator-findings-20260819-2233-naming-adoption.md#OP-03` | the group labels a reader is shown, against the families the tests enforce | `python3 -c "import json,pathlib; s=pathlib.Path('README.md').read_text().split('## Skills')[1].split(chr(10)+'## ')[0]; g=[l.split('&#124;')[1].strip() for l in s.splitlines() if l.startswith('&#124; ') and not l.startswith('&#124;---') and not l.startswith('&#124; Group')]; f=list(json.load(open('tests/fixtures/skill-behaviour/families.json'))['families']); print(len(dict.fromkeys(g)), len(f), sorted({x.lower() for x in g} &amp; set(f)))"` | `8`, `5`, and only `['delivery', 'design']` in common |

## Boundary

Nothing here renames a skill, a directory or an existing finding class, and `PR-nn` is kept
permanently rather than migrated. The operator adopted three of the proposal's four axes; the
declined one — a frozen rule for future skill names — is a recorded decision, not an open finding,
and its consequence is accepted: the nine directories created this week keep their provisional names
and the next word-order argument will have no written rule to settle it.

`OP-01` and `OP-02` both touch `references/review-lifecycle.md`, which is on four families'
mandatory invocation paths and whose growth has moved a family ceiling twice this week. Size each
addition live rather than against a recorded figure.

## Handoff
- Source: `docs/proposals/naming-and-namespace-20260819-1757.md`, adopted by operator decision of 2026-08-19
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: `reviewed`
- Evidence: `9db541b`; every figure re-derived rather than copied from the proposal, whose own counts were taken against 21 installed skills where there are now 27 — four self-names read from the four files, `grep -c 'PROD' references/finding_guard.py` → `0`, and README's 8 hand-written group labels measured against the fixture's 5 families with 2 in common
- Next: `/impl-guide docs/audits/operator-findings-20260819-2233-naming-adoption.md low`
