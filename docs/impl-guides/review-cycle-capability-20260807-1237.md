# Cycle plan — delivery — capability entry for review-cycle

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 12:37:00
**Repaired:** 2026-08-07 15:10:41 +0200
**Commit:** `68150b917ac0b767bd5708cc3a797f6da8996de7` — docs: combine review cycle and comment controls
**Commit validation:** `git cat-file -t 68150b917ac0b767bd5708cc3a797f6da8996de7` returned `commit`
**Branch:** `main`
**Target artifact:** `review-cycle/SKILL.md`
**Reference evidence:** operator request to create source findings before the standard implementation loop
**Entry artifact:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md`
**Current guide at repair:** `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
**Goal loop available:** yes — the complete Review Cycle Delivery handoff is recorded below
**Status:** planned; implementation and independent verification remain external to this plan

## Scope

The exact target set at emission is:

```text
T(0) = {
  docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-01,
  docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-02,
  docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-03
}
```

These findings require `review-cycle` to create source-backed change findings, preserve target
lineage and the scope gate, emit a complete Goal handoff, and use only the standard
`/impl-guide` → `/start-impl` → `/impl-verify` → `/outcome-review` chain. They introduce no
executor, state model, card type, or closure rule.

The later operator request explicitly selected the current combined guide named above. That guide
may carry other scopes, but they do not silently join this plan's target set. Only a future `IV-nn`
whose named card has an exact `Source:` trace to a member of `T(0)` enters this target lineage.

## Open-set baseline and exact deltas

At repair, this command returned `214 / 484` and its complete stdout had SHA-256
`0df5382e91b71c3dc8738d72c212aeee8afa32662249a741396ef9b3a25d4432`:

```bash
python3 references/finding_guard.py open --root .
```

The exact `O(0)` identities at repair are:

```text
- docs/audits/code-review-report-v11.md#CR-11
- docs/audits/code-review-report-v11.md#CR-13
- docs/audits/code-review-report-v11.md#CR-14
- docs/audits/code-review-report-v11.md#CR-15
- docs/audits/code-review-report-v11.md#CR-16
- docs/audits/code-review-report-v11.md#CR-17
- docs/audits/code-review-report-v11.md#CR-18
- docs/audits/code-review-report-v11.md#CR-20
- docs/audits/code-review-report-v11.md#CR-21
- docs/audits/code-review-report-v11.md#CR-23
- docs/audits/code-review-report-v11.md#CR-27
- docs/audits/code-review-report-v11.md#CR-28
- docs/audits/code-review-report-v11.md#CR-29
- docs/audits/code-review-report-v11.md#CR-32
- docs/audits/code-review-report-v11.md#CR-33
- docs/audits/code-review-report-v11.md#CR-35
- docs/audits/code-review-report-v11.md#CR-36
- docs/audits/code-review-report-v11.md#CR-37
- docs/audits/code-review-report-v11.md#CR-39
- docs/audits/code-review-report-v11.md#CR-40
- docs/audits/code-review-report-v11.md#CR-41
- docs/audits/code-review-report-v11.md#CR-42
- docs/audits/code-review-report-v11.md#CR-43
- docs/audits/code-review-report-v11.md#CR-44
- docs/audits/code-review-report-v11.md#CR-45
- docs/audits/code-review-report-v11.md#CR-46
- docs/audits/code-review-report-v11.md#CR-47
- docs/audits/code-review-report-v11.md#CR-48
- docs/audits/code-review-report-v11.md#CR-49
- docs/audits/code-review-report-v11.md#CR-50
- docs/audits/code-review-report-v11.md#CR-51
- docs/audits/code-review-report-v11.md#CR-52
- docs/audits/code-review-report-v11.md#CR-53
- docs/audits/code-review-report-v11.md#CR-54
- docs/audits/code-review-report-v11.md#CR-55
- docs/audits/code-review-report-v11.md#CR-56
- docs/audits/code-review-report-v11.md#CR-57
- docs/audits/code-review-report-v11.md#CR-58
- docs/audits/code-review-report-v11.md#CR-59
- docs/audits/code-review-report-v11.md#CR-60
- docs/audits/code-review-report-v11.md#CR-61
- docs/audits/code-review-report-v11.md#CR-62
- docs/audits/code-review-report-v11.md#CR-65
- docs/audits/code-review-report-v11.md#CR-66
- docs/audits/code-review-report-v11.md#CR-67
- docs/audits/code-review-report-v11.md#CR-69
- docs/audits/code-review-report-v11.md#CR-70
- docs/audits/code-review-report-v11.md#CR-71
- docs/audits/code-review-report-v11.md#CR-72
- docs/audits/code-review-report-v11.md#CR-73
- docs/audits/code-review-report-v11.md#CR-74
- docs/audits/code-review-report-v11.md#CR-75
- docs/audits/code-review-report-v11.md#CR-76
- docs/audits/code-review-report-v11.md#CR-77
- docs/audits/code-review-report-v11.md#CR-78
- docs/audits/code-review-report-v11.md#CR-79
- docs/audits/code-review-report-v12.md#CR-07
- docs/audits/code-review-report-v12.md#CR-08
- docs/audits/code-review-report-v12.md#CR-09
- docs/audits/code-review-report-v12.md#CR-10
- docs/audits/code-review-report-v12.md#CR-11
- docs/audits/code-review-report-v12.md#CR-12
- docs/audits/code-review-report-v12.md#CR-13
- docs/audits/code-review-report-v12.md#CR-14
- docs/audits/code-review-report-v12.md#CR-16
- docs/audits/code-review-report-v12.md#CR-17
- docs/audits/code-review-report-v12.md#CR-18
- docs/audits/code-review-report-v12.md#CR-19
- docs/audits/code-review-report-v12.md#CR-20
- docs/audits/code-review-report-v12.md#CR-21
- docs/audits/code-review-report-v12.md#CR-22
- docs/audits/code-review-report-v12.md#CR-23
- docs/audits/code-review-report-v12.md#CR-24
- docs/audits/code-review-report-v12.md#CR-25
- docs/audits/code-review-report-v12.md#CR-26
- docs/audits/code-review-report-v12.md#CR-27
- docs/audits/code-review-report-v12.md#CR-28
- docs/audits/code-review-report-v12.md#CR-29
- docs/audits/code-review-report-v12.md#CR-30
- docs/audits/code-review-report-v12.md#CR-31
- docs/audits/code-review-report-v12.md#CR-32
- docs/audits/code-review-report-v12.md#CR-33
- docs/audits/code-review-report-v12.md#CR-34
- docs/audits/code-review-report-v12.md#CR-35
- docs/audits/code-review-report-v12.md#CR-36
- docs/audits/code-review-report-v12.md#CR-37
- docs/audits/code-review-report-v12.md#CR-38
- docs/audits/code-review-report-v12.md#CR-39
- docs/audits/code-review-report-v12.md#CR-40
- docs/audits/code-review-report-v12.md#CR-41
- docs/audits/latest-changes-review-20260807-1305.md#LCR-01
- docs/audits/latest-changes-review-20260807-1305.md#LCR-02
- docs/audits/latest-changes-review-20260807-1305.md#LCR-03
- docs/audits/latest-changes-review-20260807-1305.md#LCR-04
- docs/audits/latest-changes-review-20260807-1305.md#LCR-05
- docs/audits/latest-changes-review-20260807-1305.md#LCR-06
- docs/audits/latest-changes-review-20260807-1305.md#LCR-07
- docs/audits/latest-changes-review-20260807-1305.md#LCR-08
- docs/audits/operator-findings-20260806-1238.md#OP-01
- docs/audits/operator-findings-20260806-1238.md#OP-02
- docs/audits/operator-findings-20260806-1238.md#OP-03
- docs/audits/operator-findings-20260806-2119.md#OP-04
- docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-01
- docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-02
- docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-03
- docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-01
- docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-02
- docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-03
- docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-01
- docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md#OP-02
- docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md#EFF-01
- docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-01
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-03
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-04
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-06
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-07
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-08
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-09
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-13
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-19
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-20
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-21
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-24
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-25
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-02
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-13
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-03
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-04
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-08
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-10
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-11
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-12
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-13
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-14
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-15
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-07
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-08
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-09
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-10
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-11
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-12
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-13
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-14
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-15
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-16
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-17
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-18
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-19
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-20
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-21
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-22
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-25
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-26
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-27
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-01
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-02
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-03
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-05
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-06
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-07
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-08
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-09
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-11
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-14
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-15
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-16
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-01
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-02
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-03
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-04
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-05
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-06
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-01
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-02
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-03
- docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-05
- docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-01
- docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-02
- docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-03
- docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-04
```

The list above, not its count or digest, is the baseline set.
Every turn must print all exact identities in the following sets:

- `O(n)` — the complete current open-ref set from the command;
- `left(n) = O(n-1) \ O(n)`;
- `entered(n) = O(n) \ O(n-1)`;
- `target(n)` — exact members of `O(n)` rooted in `T(0)` through exact card `Source:` lineage.

At emission, `left(0) = {}` and `entered(0) = {}` because no delivery iteration precedes the
baseline. `target(0)` is exactly the three refs in `T(0)`. A row such as “214 refs” is invalid:
counts accompany the sets but never replace their identities. Equal counts with different
`entered(n)` identities still trigger the scope check.

## Steps and current-guide transition

| # | Step | Invocation | Fresh session | Checkpoint |
|---|---|---|---|---|
| 1 | plan | `/impl-guide docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md medium` | no | historical first plan; the current guide is now the exact repaired metadata path above |
| 2 | implement | `/start-impl {current guide}` | no | print the exact current guide and resolved cost before starting |
| 3 | verify | `/impl-verify {current guide}` | yes | print the exact newly emitted `*-verify-report-*.md` path |
| 4 | measure | `/outcome-review docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md {closing verification report}` | yes | print the exact outcome-report path |
| 5 | re-plan when target work remains | `/impl-guide {newest exact *-verify-report-*.md} medium` | no | the emitted guide replaces `{current guide}`; continue at step 2 |

Step 5 is mandatory when target work remains after a fresh verification, except when every
remaining target ref qualifies for the existing convergent-`partial` re-measurement branch. Never
re-run `/impl-guide` on the original source merely because it is familiar. Resolve exact paths as
they appear: source report and baseline now; current guide after every plan; verification report
after step 3; outcome report after step 4. A value is deferred only while its producing artifact
does not yet exist.

Goal mode and manual mode use this same complete sequence. In manual mode, execute one row per
operator turn, print the same checkpoints and exact sets, and apply the same re-plan and scope gate.

## Scope gate

Before step 5 can turn any new finding into a card, compute exact `entered(n)` and target lineage.
If any entered ref is outside `target(n)`, stop and print the ref, its source, `O(n)`, `left(n)`,
`entered(n)`, and `target(n)`. Ask whether to add that identity to scope. Until the operator answers,
it remains integrity evidence and cannot become a card. Existing legacy refs in `O(n)` follow the
same rule.

## Terminators and closing report

- **Success:** all target refs are independently `verified`, no target critical or medium ref
  remains, and the acceptance checks pass.
- **Stall:** `left(n)` is empty for two consecutive iterations.
- **Bound:** four delivery iterations have completed.
- **Recurrence or operator gate:** the subject-recurrence, rejection, version, scope, or
  guide-decision gate fires.

Every terminator writes an explicit minute-stamped
`docs/impl-guides/review-cycle-capability-20260807-1237-ledger-YYYYMMDD-HHMM.md` report containing
the accumulated rows, exact final sets, current guide, latest verification report, cost, and the
reason the cycle stopped. No terminator ends silently and this plan is never appended to.

## Cost

Resolve the current guide's real implementation-agent count before step 2. Print
`4 + agents` sessions per iteration and `4 × (4 + agents)` as the four-iteration upper bound.

## Iteration ledger — print one complete row in every reply

| Iter | Exact `O(n)` | Exact `left(n)` | Exact `entered(n)` | Exact `target(n)` | Current guide | Latest verification | Cost | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|

The exact emission baseline is recorded above. Starting with iteration 1, every set cell contains
its full ref identities, not a count, summary, or link. Each row also
records the entering subjects and their prior-cycle counts from `impl-guide` Step 1.

## Goal handoff

```text
Pracuj wyłącznie w `/Users/mkoslacz/Workspaces/claude/claude-skills` i prowadź pełny Review Cycle Delivery z `docs/impl-guides/review-cycle-capability-20260807-1237.md`. Raportem źródłowym jest `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md`, a początkowym bieżącym przewodnikiem `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`. W każdej iteracji wypisz dokładne tożsamości `O(n)`, `left(n)`, `entered(n)` i podzbioru docelowego oraz bieżący przewodnik, najnowszy raport weryfikacyjny i koszt. Uruchom `/start-impl` na bieżącym przewodniku, w świeżej sesji `/impl-verify` na tym samym przewodniku, a następnie w świeżej sesji `/outcome-review` na raporcie źródłowym i raporcie zamykającym. Jeśli po weryfikacji pozostaje praca docelowa, uruchom zwykły `/impl-guide` na najnowszym `*-verify-report-*.md`; jego wynik staje się bieżącym przewodnikiem następnej iteracji. Wyjątkiem jest wyłącznie istniejąca ścieżka ponownego pomiaru zbieżnych kart `partial`. Zanim nowe ustalenie stanie się kartą, sprawdź `entered(n)`: każde ustalenie bez dokładnej linii `Source:` prowadzącej do OP-01–03 z raportu źródłowego zatrzymuje cykl na bramce zakresu i wymaga decyzji operatora. Sukces oznacza niezależny status `verified` dla całego zakresu docelowego, brak otwartego ustalenia krytycznego lub średniego oraz spełnione kryteria akceptacji. Zatrzymaj także po dwóch kolejnych iteracjach z pustym `left(n)`, po czterech iteracjach albo po uruchomieniu dowolnej bramki operatora lub powtarzalności tematu. Każde zakończenie zapisuje i pokazuje osobny raport rejestru z dokładnymi zbiorami oraz powodem; nic nie kończy się bez raportu. Nie usuwaj ani nie osłabiaj testów, reguł cyklu życia ani bramek zakresu. Nie uruchamiaj ponownie planowania z pierwotnego raportu, gdy istnieje nowszy raport weryfikacyjny.
```
