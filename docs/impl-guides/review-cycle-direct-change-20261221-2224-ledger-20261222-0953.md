# Review Cycle — B-21 terminal ledger

**Live register:** `docs/cycle-state/review-cycle-direct-change-20261221-2224-ledger-20261221-2248.md`

- **Terminator:** success (`cycle_complete` true)
- **Branch:** `claude/b21-claude-alias-envelope-20261221`
- **Pre-ledger HEAD:** `5d0bf726d68bb6aa00a54ad49e2dd21a24f43328`
- **Mode:** direct-change run · medium · default · Guardian off (toolkit target) · blocker mode (G-426)
- **Scope:** local branch. No merge, push, tag, release, `version.txt` or `CHANGELOG.md` change.
- **Delivery rounds:** 1 of 5
- **Target findings:** 3 (OP-01, OP-02 and the same-subject `docs/audits/pragmatic-review-report-v175.md#CR-01`); 3 closed, 0 open; 78 globally open outside the cycle.

## Phase snapshot

```json
{
  "entry_projection": "none",
  "root_sources": [
    "docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md"
  ],
  "work_source": "docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md",
  "effect_source": "none",
  "outcome_pending": [],
  "effect_queue": [],
  "current_effect_source": "none",
  "closure_guide": "docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md",
  "current_guide": "docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md",
  "pending_implementation_attempt": "none",
  "latest_impl_report": "docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md",
  "verification_chain_head": "docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-verify-report-20261222-0932.md",
  "repair_cards": [],
  "invocation_interface_cards": [],
  "target_open_refs": [],
  "O(n)": {
    "sha256": "206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089",
    "cardinality": 78
  },
  "left(n)": [],
  "entered(n)": [],
  "target_subset": [],
  "entering_ref_accounting": [],
  "severity_floor": "medium",
  "delivery_round": "1/5"
}
```

## Iteration ledger

| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator | Round bound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | package | `3e8eee21afecd5654558cbab6ac7299f7b849713e4bdc3416a6d5378be787db8` · 81 | — (first observation) | — (first observation) | `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-01`, `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-02`, `docs/audits/pragmatic-review-report-v175.md#CR-01` | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md` | 0 | **ELI5:** cycle ledger opened; delivery round 1 of 5 not launched | none | none | 5 |
| 1 | 1 | verify clean | `206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089` · 78 | `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-01`, `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-02`, `docs/audits/pragmatic-review-report-v175.md#CR-01` | **empty** | **empty** | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md` | 1 implementation attempt: 1 writer, 1 signer, 1 fresh protected verifier (first verifier lost to a host crash, relaunched) | **ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running | full regression, quality and consistency passed | none | 5 |
| 2 | 1 | outcome | `206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089` · 78 | **empty** | **empty** | **empty** | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md` | 0 rounds, one fresh protected outcome | **ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running | full regression, quality and consistency passed; BC-1..BC-4 pass | success | 5 |

## Internal dispatch cost

| Guide | Feedback | Limit | Cycle | Kind | Wave | Agents | Dispatch | Cost event |
|---|---|---|---|---|---|---|---|---|
| docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md | initial | 1 | 0 | planned | 1 | Agent 1 | b21-r1-w1 | launch:485c135fd31be94e56875dede47567babab3fdec14948cdcc3ded7f23a82b637 |

## Business acceptance

Results from the fresh closing measurement in `docs/audits/outcome-review-operator-findings-20261221-2229-b21-claude-alias-envelope-20261222-0950.md`.

| ID | Pass/fail | Reading or evidence |
|---|---|---|
| BC-1 | PASS | The OP-01 reading printed its target, envelope and `agent()` both `claude-opus-5-6`/`high`. The real new-admission check admitted native `claude-opus-5-6` and still refused `claude-opus-5-5`. |
| BC-2 | PASS | The OP-02 reading printed its target, resolved and `agent()` both `claude-opus-5-6`/`xhigh`. `validate_verify_call` admitted the resolved ID and refused `opus`, `claude-opus-5-5` and `claude-sonnet-5-5`. |
| BC-3 | PASS | The CR-01 class sweep printed no line at the closing head (4 at `b48f4d4c`), and found a sibling planted in a managed probe worktree. |
| BC-4 | PASS | Both launches refused a canonical `--model` with exit 2. The three protection modules, `version.txt` and `CHANGELOG.md` are unchanged; `tools/wave_driver.py` is the only product file changed (6 lines added, 7 removed). |

## Global gates

| Gate | Result | Exact evidence |
|---|---|---|
| Full regression | pass | Ran 7628 tests in 496.1 s across 196 modules (0 failed) at `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b`, fresh in the verifier's clone. Log SHA-256 `61dc511b9a2fad42e530dee216adcd0f22b88503006b57a406a0f47f31eb6109`. Close-round run at `fdc042088d5d51f00097b166fe2a8cd1583a941d`: 7628 tests in 634.0 s, 0 failed. |
| Quality | pass | 11 of 11 stages; coverage 94%, 88%, 88%, 88%, 98% against unchanged 91%, 83%, 83%, 85%, 95% floors. Log SHA-256 `1046b9ff3885786c3cd8ebd322d489471e5786c0b9cd3808c6ebf0703b4c8975`. |
| Consistency | pass | The verifier's holistic audit emitted no new finding. |

## Exact artifacts

| Role | Artifact | Commit | SHA-256 |
|---|---|---|---|
| Scoped pragmatic review | `docs/audits/pragmatic-review-report-v175.md` | `b48f4d4c73580d787d94a6a23f4e3057104fa0e0` | `e767d5ec32295125f654c995b77c24dd1814793430528fb3f05f1bf6d5b213fa` |
| Committed source | `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md` | `e10360fbd743e071d0f170f0202be84156071bbe` | `7633012c9be011a7ab1e243d3d56654a2b1de5441e683a7ba4cd5cfed8a32d2f` |
| Cycle plan | `docs/impl-guides/review-cycle-direct-change-20261221-2224.md` | `104bcda62a222992a20bac01c4bbe70662ae5dc2` | `4f57c152cdb29c92dde3a999e75c5f712d4d7fd37c985bf7475be0f7db8ae72a` |
| Goal | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-goal.md` | `104bcda62a222992a20bac01c4bbe70662ae5dc2` | `7d4a7a09a6d5736a1fef21bf01bf2d96d0145401c8437a4c00ac5d805043d6d2` |
| First guide | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md` | `104bcda62a222992a20bac01c4bbe70662ae5dc2` | `88294763d13fe3bb335bd426881c5d6b170dc6fbb8b488afcb470ced8d1f9836` |
| Live register | `docs/cycle-state/review-cycle-direct-change-20261221-2224-ledger-20261221-2248.md` | `5d0bf726d68bb6aa00a54ad49e2dd21a24f43328` | `65288931ee113c16df98ea14393d14a4aae58bc350a14f1af3730d694f8536ee` |
| Stage register | `docs/cycle-state/review-cycle-direct-change-20261221-2224-stages-20261221-2248.md` | `5d0bf726d68bb6aa00a54ad49e2dd21a24f43328` | `6ddfd6dffbd848312981f966e2c99ed70695e17e3dbaf60382596cf85a27235f` |
| Round 1 implementation | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-impl-report-20261221-2321.md` | `16a46a1102f0267f581fe208c7c9c18eaa7f3b4b` | `ef76637ec1ba2cf6653a35f314efecd6fd964ec7778b066d23049b157d259abd` |
| Closing independent verification | `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-verify-report-20261222-0932.md` | `753f4a132b44771823e6a963126b06502f3065ce` | `aa801679a2c779f5e6975c69784144267a2338e4e2423875c004048c37487836` |
| Closing outcome | `docs/audits/outcome-review-operator-findings-20261221-2229-b21-claude-alias-envelope-20261222-0950.md` | `9cadb11e85c9f0b777889b8cabdec4590da5f20f` | `a591a444331caf65afdaa3e163d16dd1b212a1a0a1488fc245360f59bf5eff77` |
| O(0) snapshot | `docs/cycle-state/evidence/round-0/review-cycle-direct-change-20261221-2224-ledger-20261221-2248-open-refs-0.json` | `104bcda62a222992a20bac01c4bbe70662ae5dc2` | `48de565d5880490b9014a96ec1e93856c6f87aead5816bc855d7da758d1d6311` |
| O(1) snapshot | `docs/cycle-state/evidence/round-1/review-cycle-direct-change-20261221-2224-ledger-20261221-2248-open-refs-1.json` | `eb14bb04561b40ddc80aad4a7434af1818738931` | `b4408ec54c7e825aa49f0960f2d9543a3bff9bb61be6f1e1f243acc53386bede` |
| O(2) snapshot | `docs/cycle-state/evidence/round-1/review-cycle-direct-change-20261221-2224-ledger-20261221-2248-open-refs-2.json` | `5d0bf726d68bb6aa00a54ad49e2dd21a24f43328` | `2fd18d39271c7557465ec7f311c93d2dcfb096ed218c0cdf53ff89ef530d7750` |

## Routing and cost

- Native models read from each transcript. Pragmatic review, source authoring and planning ran on `claude-opus-5-5`, because the Agent tool takes only the family alias. The writer and signer ran on `claude-sonnet-5-6`, and both protected verifier launches and the outcome owner on `claude-opus-5-6`, each by canonical ID.
- The first protected verifier (`launch-verify`) was lost when the host ran out of file descriptors and restarted. Its admission had been accepted at `claude-opus-5-6`/`high`. Its whole-tree run counted 7628 tests with 0 failed but exited 1 with `OSError: [Errno 23] Too many open files in system`, so it is not used as evidence. It wrote no report. A fresh launch with a new nonce and output directory (`launch-verify-2`) produced the closing verification; it belongs to the same delivery round.
- Critical path: planner 14.2m · wave-1 max 13.7m · full-gate 10.6m
- Sessions: 1 pragmatic reviewer, 1 source author, 1 planner, 1 writer, 1 signer, 2 protected verifiers (1 lost), 1 protected outcome. Runtime-only spend is unavailable.
