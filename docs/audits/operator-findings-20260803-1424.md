# Operator findings — unowned warnings from the v10 medium implementation round

*claude-skills v5.6.0*

Four items from the Warnings section of
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-impl-report-20260803-1330.md`
that the implementer flagged honestly but that never received a finding identity. The other
warnings in that section are already carried by `IV-01`..`IV-05` in
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`,
or are deliberate design decisions recorded in place (the 2-occurrence duplication left standing by
the Rule-of-Three, the coverage-table parser's harmless directory rows). These four are actionable
and unowned, so they get identities here rather than being planned against an untracked warning.

Each row was re-measured against the tree at `3413e00` before being written down.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | 💡 | `uninstall.sh:26-31` | `uninstall.sh` removes a skill link only when `readlink` still starts with the current `$REPO_DIR`. After the repository moves, every installed link points at the old path, so the prefix test fails and `uninstall.sh` reports `0 skill(s) unlinked` while 18 dangling links remain in `~/.claude/skills` and `~/.codex/skills`. `install.sh:67-75` gained exactly the missing branch in IMPL-18 ("a dangling symlink protects nothing, so it is safely replaceable"), so the two halves of the same remedy now disagree: install recovers a moved repo, uninstall cannot clean one. Re-measured: the dangling-link branch exists in `install.sh` and has no counterpart in `uninstall.sh`. | Mirror the install-side reasoning in `uninstall.sh`: a link at a managed skill name that no longer resolves is removable. Decide and state the one genuine judgment install did not have to make — whether a dangling link whose dead target never pointed into this repository is this script's to remove (the conservative answer is to report it by name and leave it, which is still better than today's silent `0`). Extend `tests/test_install_contract.py` with the moved-repo uninstall case beside the existing moved-repo install case. |
| OP-02 | 💡 | `impl-verify/SKILL.md:8-9` | The skill description lists the English trigger `"check implementation"` twice, in two adjacent lines of the same sentence. Descriptions are the routing corpus (`tests/fixtures/skill-behaviour/routing-briefs.json` scores against them) and they count against the payload budget, so a duplicated token is a small, visible defect in a shipped surface. Pre-existing — not introduced by IMPL-13, which only added Polish triggers. | Delete the second occurrence. Re-run the routing behaviour suite and the payload budget; neither should move materially, and the all-skills false-positive sweep must stay green. |
| OP-03 | 💡 | `design-prototype/SKILL.md` (39,579 B); `tools/skill_payload_budget.py` target 30,000 B | The largest skill payload sits 9,579 B over the repository's own 30,000 B per-file target and has done so across several rounds, each of which noted it and moved on (IMPL-20 added the manual-acceptance bullets on top). The budget tool reports `over-target` and does not fail, so the state is stable but undecided: CLAUDE.md documents design-prototype as "intentionally richer" while the same file states a 30 KB target with no waiver mechanism. `context-budget.json`'s design-family rationale already says the ceiling exists to catch this file growing further. | Resolve the ambiguity in one direction. Either move the on-demand-only material off the mandatory path into `references/design-prototype-*.md` files the skill loads when it needs them (the mechanism the review skills already use), or record an explicit, measured exemption for this one skill in the budget tool and in CLAUDE.md's Quality-gates section, naming why its mandatory path is genuinely 40 kB. What is not acceptable is a third round that measures it and leaves it undecided. |
| OP-04 | 💡 | `.github/workflows/tests.yml:26-31`; `CLAUDE.md`, `AGENTS.md`, `README.md` gate blocks | The two Python coverage floors added by IMPL-15 are line-based (`coverage run` without `--branch`), so a fully-covered line holding an uncovered branch counts as covered. The implementation report records the measured branch figures — `references/finding_guard.py` 83%, `tools/` 47% against the shipped line floors of 85% and 54% — so the stricter measurement already exists and only the flag and the two numbers are missing. Branch coverage is the meaningful measure for the integrity gate specifically, whose logic is almost entirely conditional. | Add `--branch` to the coverage run and re-floor both reports at the measured branch values. The command appears in four places kept byte-identical by `tests/test_version_consistency.py` (the workflow plus the three entry-point gate lists), so the edit must move all four together. |

## Boundary

None of these four is a defect in a verified card, and none downgrades a verification outcome.
OP-01 and OP-04 are follow-ups the previous round's cards deliberately scoped out; OP-02 is
pre-existing; OP-03 is a standing measurement the repository has declined to decide three times.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-impl-report-20260803-1330.md`
- Scope: `OP-01, OP-02, OP-03, OP-04`
- State: `reviewed`
- Evidence: `re-measured at 3413e00: install.sh dangling branch present with no uninstall counterpart; impl-verify/SKILL.md:8-9 duplicate trigger; skill_payload_budget.py reports design-prototype 39,579 B over-target; impl report records branch coverage 83%/47% against line floors 85%/54%`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1424.md`
