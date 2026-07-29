# Integration receipt — repository language and prototype scaffolding

- **Guide:** `art_lang_proto_plan_20260729` at `sha256:920d83bf3bbda1e54175633a7424046845a6b41ae7f88da00be0f08e0a7627f2`, producing `run_lang_proto_plan_20260729`
- **Run:** `run_lang_proto_integration_20260729` (`integration`)
- **Artifact:** `art_lang_proto_integration_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix`
- **Expected head:** `sha256:6b40d9b8e1780f1c27c241a7d47fe0bb29ace112aa33f8ed1dc963841f17dd65`
- **Result head:** `sha256:5ce24dace6b263766be8c348ab90ff4ce4b73fa8fc1076bcf826ffc3e89faff9`
- **Manifest:** `.review-lineage/pending/run_lang_proto_round1_integration_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Release:** 1.28.0, annotated tag `v1.28.0` on
  `1f1ac13f2853991d6767f1d67a6d9e61649fb053`

## Case scope — computed before this receipt was written

The two attached attempts cover the exact two-case union of this guide. Both
are `kind: capability`, so their starts contain `approach_digest`; neither
event claims a root cause or closes a case.

| Attempt | Card | Case | Workstream commit | Integrated commit |
|---|---|---|---|---|
| `attempt_lp_d_language_policy` | IMPL-7 | `case_5331e5b9e2f7b87c1dac2f87` | direct orchestrator work after recovery | `8ae85ee40b9ecf54c315ea1eb90870905ca2c00c` |
| `attempt_lp_e_prototype_scaffold` | IMPL-8 | `case_5b9e9be425ef575d6ff60255` | `d6f796ecdf0649be167fe969bc7949a9016da3f3` | `80817ede113d5fb5945287e6b9a87d1ec6a97d42` |

## Orchestrator-owned evidence

- **IMPL-7:** `references/repo-language-policy.md` makes English the default
  for repository-facing material, preserves product-language output and exact
  fixtures, decides six ambiguous cases, and states a prospective-only
  migration boundary. The filesystem-derived guard requires the citation in
  every repository-writing/auditing skill: 17 current skills. `brain-memory`
  is the only exception because it explicitly operates on a configured
  Obsidian vault rather than a repository artifact. The shared review areas
  carry the same check. The exact default-rule mutation failed before
  restoration.
- **IMPL-8:** Phase 0 classifies `build`, `scaffold`, and `complete` from
  disk. Scaffold reads the host project first and writes only a dedicated
  prototype directory; complete inventories only missing contract pieces and
  reports what was preserved. It refuses to regenerate existing token styles,
  screens, or panels and separates completion from workshop mode.
  `design-prototype/SKILL.md` is 29,155 B, below its 88,000 B cap; a temporary
  refusal mutation failed.
- **Release gates:** 707 tests passing; ruff clean; mypy clean over 14 source
  files; branch coverage 78.6% against `fail_under=73`; `lint --root .`
  remains complete with only historical unadmitted-findings warnings.
- **Postflight:** both explicit `start-impl` resume requests returned
  `complete` before this integration.

## Integration operation and deviation

E was isolated and cherry-picked normally. D's prior isolated workstream did
not write a patch, so the orchestrator completed the documented card directly
on the protected integration branch, committed it as `8ae85ee…`, and recorded
this round as `manual_hotfix` rather than inventing a cherry-pick provenance.
The code remained inside the registered attempt and snapshot workflow; there
was no out-of-pipeline movement.

The guide's Scope names nine skills while its execution plan says eleven, and
its DoD requires a set derived from repository writing/auditing duties. The
actual source-derived set is 17, with only the explicit vault-only
`brain-memory` exception. The required test file was also absent from Scope,
and `design-prototype` belongs to E while it is a writer under D's policy.
Those necessary ownership/scope extensions are reported as findings rather
than hidden in a card-level file list.

## Boundary

This receipt binds code movement and unverified implementation evidence only.
It is not verification, deployment, or closure: both cases remain open until
`/impl-verify` records `verified_delivered`.
