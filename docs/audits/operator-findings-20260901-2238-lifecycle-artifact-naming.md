*plumbrule v12.0.1*

# Operator findings — lifecycle artifact names chain a lineage nothing reads

**Generated:** 2026-09-01 22:38:47 CEST
**Toolkit version:** 12.0.1
**Source:** operator decision to stop chaining lifecycle artifact names, taken after a delivery reached a 150-byte guide name in four rounds and two older lineages were measured with 18 and 20 bytes of headroom against a 255-byte filesystem limit
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader was authored from the three prescribing documents and the code that consumes their
output, run at `362e13e`, and proved to discriminate. It is pipe-free by construction.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `impl-guide/SKILL.md` Step 6.2, `impl-verify/SKILL.md` and `start-impl/SKILL.md` save steps — against the lineage readers in `references/finding_guard.py` and `references/review-cycle-phase-contract.py` | **Three documents prescribe a filename that prepends its predecessor's entire name, and zero readers ever parse that chain — so every round pays bytes toward a hard filesystem limit to encode a lineage the toolkit reads somewhere else.** Measured: **3** documents prescribe a chained stem — `impl-guide/SKILL.md` writes `{report-name-without-extension}-impl-guide-YYYYMMDD-HHMM.md`, `impl-verify/SKILL.md` writes `{guide-name}-verify-report-YYYYMMDD-HHMM.md`, `start-impl/SKILL.md` writes `{guide-name}-impl-report-YYYYMMDD-HHMM.md` — and **0** code sites in `references/*.py` or `tools/*.py` derive lineage from a filename. What the code does read from a path is a role marker: `review-cycle-phase-contract.py` passes `marker="-verify-report-"` and `marker="-impl-report-"` to `_exact_markdown_path`, which asserts the substring is present, never that a predecessor's name precedes it. Lineage itself is carried by `**Source:**` and Handoff refs, which is what `finding_guard.py` actually parses, so a short stem loses nothing the graph uses. The cost is already terminal for two lineages: the longest tracked basename is **237 bytes** and the second **235**, against `getconf NAME_MAX` of **255**, while one further link costs 25 to 28 bytes — so neither can take another round, and the artifact would fail at `open()` with `ENAMETOOLONG` after the work is done, under an immutability guard that forbids renaming what is already committed. The longest chain carries **8** links. This session added a fourth link to a live lineage in a single day and reached 150 bytes. This finding is the operator's decision to remove the cause rather than to instrument it, and it is deliberately distinct from `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-08`, whose card `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39` states the ceiling and the hop arithmetic in those same documents: documenting a wall two lineages have already reached does not let either take another round. Outcome: the three save steps prescribe a name built from the artifact's own short scope, its role marker and its minute stamp rather than from its predecessor's name; lineage stays in `**Source:**` and Handoff where it is already read; the `-impl-guide-`, `-impl-report-` and `-verify-report-` role markers and the `YYYYMMDD-HHMM` stamp survive unchanged, so every existing marker check and stamp reader keeps working; and already-committed names are left exactly as they are, because they are immutable. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md#OP-01` | documents prescribing a filename stem built from the predecessor's whole name, against code sites that derive lineage from a filename rather than from `**Source:**` | `python3 -c "import glob,re;P=chr(124);d=sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md')+['CLAUDE.md']);c=sorted(glob.glob('references/*.py')+glob.glob('tools/*.py'));p=re.compile(P.join([r'\{report-name-without-extension\}-impl-guide',r'\{guide-name\}-verify-report',r'\{guide-name\}-impl-report',r'\{name\}-impl-report']),re.I);l=re.compile(P.join([r'split\(.-impl-guide-',r'rsplit\(.-verify-report-',r'parent_guide_from_name',r'chain_from_path',r'lineage.*basename']),re.I);print({'docs_prescribing_a_chained_stem':sum(1 for f in d if p.search(open(f,encoding='utf-8').read())),'code_sites_deriving_lineage_from_a_filename':sum(1 for f in c if l.search(open(f,encoding='utf-8').read()))})"` | `{'docs_prescribing_a_chained_stem': 3, 'code_sites_deriving_lineage_from_a_filename': 0}` |

## Handoff
- Source: `operator request` — stop chaining lifecycle artifact names rather than documenting the ceiling they are approaching
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `362e13e` — reader run at that commit, exit `0`; discrimination proved by rewriting one of the three prescriptions in memory, moving the count `3` to `2`. Supporting measurements taken read-only at the same commit: longest tracked basename 237 B and second 235 B against `getconf NAME_MAX` 255, one link 25 to 28 B, 8 links in the longest chain, and `marker=` sites in `references/review-cycle-phase-contract.py` confirmed to be substring role checks rather than lineage parsers
- Next: `/impl-guide docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md low`
