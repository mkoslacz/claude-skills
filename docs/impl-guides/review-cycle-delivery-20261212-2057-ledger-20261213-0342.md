# Delivery cycle ledger — B11 Pareto routing and Codex ergonomics


**Live register:** `docs/cycle-state/review-cycle-delivery-20261212-2057-ledger-20261212-2113.md`

**Stage table:** `docs/cycle-state/review-cycle-delivery-20261212-2057-stages-20261212-2113.md`

**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261212-2057.md`

**Goal doc:** `docs/impl-guides/b11-impl-guide-20261212-2058-goal.md`

**First guide:** `docs/impl-guides/b11-impl-guide-20261212-2058.md`

**Current guide:** `docs/impl-guides/b11-swift-impl-guide-20261213-0209.md`

**Root report:** `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md`

**Verification chain head:** `docs/impl-guides/b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md`

**Closing outcome:** `docs/audits/outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md`

**Close input:** `6ed66205cf631ea6368ce009aabfcacd28e3c59d`

**Result:** SUCCESS · floor met · delivery · run · low/default · 3 of 5 rounds · K=2 · Plumbrule 16.12.86

All eight target effects were achieved. The remaining 78 open references are the unchanged outside-cycle set. The closing measurement completed the single root. The direct IV-01 replan closed the sole new target in round 3. No EFF, new audit or operator decision was needed. No optional terminal attestation was requested. The cycle closes on the replayed resume result below.

## Observations and exact target movement

| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | package | `276b4e4a5b1c2efb7d8e84bbfecb4e4ba997e3dc9f3bf2e054523fb7df308c43` · 86 | — (first observation) | — (first observation) | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-01`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-02`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-03`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-04`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-05`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-06`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-07`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-08` | `docs/impl-guides/b11-impl-guide-20261212-2058.md` | 0 | **ELI5:** cycle ledger opened; delivery round 1 of 5 not launched | none | none |
| 1 | 1 | verify dirty | `9f902c9a87f2e1fa122637d7412a608eaa218d6a3242ba971202213f90ca6ed6` · 82 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-03`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-05`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-06`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-08` | **empty** | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-01`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-02`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-04`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-07` | `docs/impl-guides/b11-impl-guide-20261212-2058.md` | 7 | **ELI5:** wave 1 of 1, 4 of 8 cards independently verified; 8 attempted; no round is running | PASS | none |
| 2 | 2 | verify dirty | `8c4ca328dccaf3466606d6e1ea7f87da6d56c67799f4e3aff0fa74d73b639ffc` · 79 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-01`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-02`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-04`, `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-07` | `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01` | `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01` | `docs/impl-guides/b11-impl-guide-20261212-2058.md` | 5 | **ELI5:** wave 1 of 1, 8 of 8 cards independently verified; 8 attempted; no round is running | PASS | none |
| 3 | 3 | verify clean | `206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089` · 78 | `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01` | **empty** | **empty** | `docs/impl-guides/b11-swift-impl-guide-20261213-0209.md` | 4 | **ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running | PASS | none |
| 4 | 3 | outcome | `206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089` · 78 | **empty** | **empty** | **empty** | `docs/impl-guides/b11-swift-impl-guide-20261213-0209.md` | 1 | **ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running | PASS | floor met |

## Scope and acceptance

| Criterion | Root | Independent verification | Effect | Result and discriminator |
|---|---|---|---|---|
| BC-1 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-01` | `b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IMPL-1` | achieved | PASS · Calibrated Codex and Claude pairs, immediate retry, promotion limits, signer and historical replay. |
| BC-2 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-02` | `b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IMPL-2` | achieved | PASS · Both consumer triggers, read-only Python identity and three prelaunch host bindings. |
| BC-3 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-03` | `b11-impl-guide-20261212-2058-verify-report-20261213-0020.md#IMPL-3` | achieved | PASS · Padded and unpadded IDs join while ambiguous guide headings refuse. |
| BC-4 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-04` | `b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IMPL-4` | achieved | PASS · Committed recovery content and valid source refs pass. Worktree and staged additions refuse. |
| BC-5 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-05` | `b11-impl-guide-20261212-2058-verify-report-20261213-0020.md#IMPL-5` | achieved | PASS · Both verify prefixes enter the test census. Production controls remain distinct. |
| BC-6 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-06` | `b11-impl-guide-20261212-2058-verify-report-20261213-0020.md#IMPL-6` | achieved | PASS · Foreign close requires a project gate. Signer decisions feed the existing report-author reader. |
| BC-7 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-07` | `b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IMPL-7` | achieved | PASS · XCTest execution and case identity survive comparison and baseline reuse. Clean merged checkouts were removed. |
| BC-8 | `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-08` | `b11-impl-guide-20261212-2058-verify-report-20261213-0020.md#IMPL-8` | achieved | PASS · Declared supported shapes and controls govern the heuristic verdict. Synthetic extras stay advisory. |

## Routing and admission

The original guide used an isolated gpt-6.2-sol ultra planner. Each attempt received begin_implementation_attempt admission. The first two used that guide. Round 1 admitted all eight cards. Round 2 admitted IMPL-1, IMPL-2, IMPL-4 and IMPL-7 against the exact first verification. The other four cards retained their independent round 1 results. With eight cards cumulatively verified and IV-01 open against IMPL-7, the cycle admitted a direct single-card replan by a fresh gpt-6.3-astra xhigh planner. Round 3 used the new guide and exact round 2 verification as feedback. The initial wave used five gpt-6-luna max writers. The later waves used three then one gpt-6.2-sol low writers. All four signing sessions used gpt-6.1-terra low. All independent verifications used gpt-6.3-astra high with fresh sessions. Each native receipt binds the UTF-8 prompt, original sources, exact checkout and protected envelope. The corresponding committed reports carry the full admission and audit evidence.

| Guide | Feedback | Limit | Cycle | Kind | Wave | Agents | Dispatch | Cost event |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docs/impl-guides/b11-impl-guide-20261212-2058.md | initial | 1 | 0 | planned | 1 | Agent 1,Agent 2,Agent 3,Agent 4,Agent 5 | b11-r1-w1 | launch:a940839fbdaf1edbe9d903c607f7662bbd6843b9da8284bc9dbbce2b1299e4f4 |
| docs/impl-guides/b11-impl-guide-20261212-2058.md | docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0020.md | 1 | 0 | planned | 1 | Agent 1,Agent 3,Agent 4 | b11-r2-w1 | launch:b59a63ebc5b2ede2ec57b2d1ab74f2bed77538c6d13633b037d33188966554d5 |
| docs/impl-guides/b11-impl-guide-20261212-2058.md | docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0020.md | 1 | 1 | repair | 1 | Agent 1,Agent 3,Agent 4 | b11-r2-host-w1 | launch:2708dce2dca110aac798597e1bf59cc874eb6c2524be99de138f0e1f7dfc023d |
| docs/impl-guides/b11-swift-impl-guide-20261213-0209.md | docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md | 1 | 0 | planned | 1 | Agent 1 | b11-r3-w1 | launch:5e88221fb298e51788f7225fce9ac2d6b8f7ae4138b6e5efb249b3dd680ada50 |

Round 2 spent the first dispatch on three stalled connections before any model turn. Its one internal retry used an isolated local app-server. No whole-scope hunt or second retry occurred. All nine completed writer checkouts lived under .plumbrule/tmp.noindex/waves/. The integrator refreshed retained-clean evidence after the verbatim commits, checked clean state and merged contents, and removed the exact checkouts. The three unused initial checkouts had no threads, edits or unmerged commits.

```json
[
  {
    "round": 1,
    "direct_launch_receipt": {
      "accepted_effort": "high",
      "accepted_model": "gpt-6.3-astra",
      "admitted_writer_owners": [
        "01a26be6-7510-77f0-a0b2-edd30d1e4626",
        "01a26be6-7511-7d51-9506-2a53b6066dc2",
        "01a26be6-7516-7b53-9697-5ecea2667730",
        "01a26be6-7516-7b53-9697-5edc41b8c892",
        "01a26be6-7517-7713-845a-dda3f4477755",
        "orchestrator:integration-w1"
      ],
      "execution_owner": "01a26c84-b5e1-7303-817f-de94865e7472",
      "expected_base": "b7da286adb0b76d53bf25dabde28ec3d91ac6683",
      "issued_at": "2026-12-12T23:09:29.523Z",
      "no_history_run_id": "01a26c84-b5e1-7303-817f-de94865e7472",
      "verdict_owner": "01a26c84-b5e1-7303-817f-de94865e7472"
    },
    "dispatch_payload_binding": {
      "envelope_sha256": "1bebbd0c16e96f2272468e2e9708d6ba38edabea7115847e7f7f98d05f1a2839",
      "expected_base": "b7da286adb0b76d53bf25dabde28ec3d91ac6683",
      "instruction_sha256": "e8445ddcb6754a791bb3aa51d014dd2f562ecc74086ab9d2941c40d7a33d9465",
      "native_message": "opaque",
      "payload_bytes": 46167,
      "payload_encoding": "plaintext-utf8",
      "payload_sha256": "5cf391f319e6a9ecf9602cb10b842a137a605351845cedf5a923e96b6d7fadba",
      "protocol_sha256": "eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9",
      "schema": "protected-payload-binding-v1",
      "source_tuple": [
        {
          "bytes": 73242,
          "path": "docs/impl-guides/b11-impl-guide-20261212-2058.md",
          "sha256": "9217f8584c31de4b80e68ceba55c214a0e336ba0c20604bf29b7848aacb81357"
        },
        {
          "bytes": 104354,
          "path": "docs/impl-guides/b11-impl-guide-20261212-2058-impl-report-20261212-2326.md",
          "sha256": "64a26b9e8ba343769e37ce81daad538b5b549abdf780a5e2a0a1bb9104dff336"
        },
        {
          "bytes": 36664,
          "path": "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md",
          "sha256": "306a9668cc19838b201a8b677529bda5d2e144906b9faab004119a3b53760802"
        }
      ],
      "toolkit_root": "/Users/botmateusz/workspaces/claude/claude-skills-b11/.plumbrule/tmp.noindex/b11/r1/host/checkout"
    },
    "gate_descriptor_sha256": "a37e0b3ea14f29f1824b26993c6d32ce4e605df366d4a2853bc3f559226a885c",
    "host_log_sha256": "7398743285e548afc857a2d95b0b29dc873ae099c32b86d63c07c0c98202ea2d",
    "preflight": "ready",
    "same_head_gate_reads": [
      "full regression",
      "quality gates"
    ]
  },
  {
    "round": 2,
    "direct_launch_receipt": {
      "accepted_effort": "high",
      "accepted_model": "gpt-6.3-astra",
      "admitted_writer_owners": [
        "01a26ca1-bf53-7e50-a356-dcb983af92a9",
        "01a26ca1-bf53-7e50-a356-dcc043e9aa3c",
        "01a26ca1-bf53-7e50-a356-dcd3e97629b6",
        "orchestrator:integration-w1"
      ],
      "execution_owner": "01a26cdd-aea6-7b33-9f0f-12e7d081fa75",
      "expected_base": "6291190e667f34bc165e94ef9acfeb92a02e689d",
      "issued_at": "2026-12-13T00:46:42.324Z",
      "no_history_run_id": "01a26cdd-aea6-7b33-9f0f-12e7d081fa75",
      "verdict_owner": "01a26cdd-aea6-7b33-9f0f-12e7d081fa75"
    },
    "dispatch_payload_binding": {
      "envelope_sha256": "62523a841f76ae19aa37113c50b59fd1dbdc03a5468e490af190240edd9de3ee",
      "expected_base": "6291190e667f34bc165e94ef9acfeb92a02e689d",
      "instruction_sha256": "74b410db228bbbb61f56522883343ccd997623daf71a754cd034c1defc3819ce",
      "native_message": "opaque",
      "payload_bytes": 42892,
      "payload_encoding": "plaintext-utf8",
      "payload_sha256": "a9216ed95a8fbda92be19e60e7edf2aa2b9ba370b326e4ccca81010092a81cd5",
      "protocol_sha256": "eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9",
      "schema": "protected-payload-binding-v1",
      "source_tuple": [
        {
          "bytes": 73242,
          "path": "docs/impl-guides/b11-impl-guide-20261212-2058.md",
          "sha256": "9217f8584c31de4b80e68ceba55c214a0e336ba0c20604bf29b7848aacb81357"
        },
        {
          "bytes": 61677,
          "path": "docs/impl-guides/b11-impl-guide-20261212-2058-impl-report-20261213-0124.md",
          "sha256": "877983f22964e4e19078442af3e74a6ff09251308b03e6a21267c6f34984eda6"
        },
        {
          "bytes": 151762,
          "path": "docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0020.md",
          "sha256": "3adb7037a41648d2d40d3382557378b09bb00630261f78b3f7ba517e0ce0ff83"
        },
        {
          "bytes": 36664,
          "path": "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md",
          "sha256": "306a9668cc19838b201a8b677529bda5d2e144906b9faab004119a3b53760802"
        }
      ],
      "toolkit_root": "/Users/botmateusz/workspaces/claude/claude-skills-b11/.plumbrule/tmp.noindex/b11/r2host/host/checkout"
    },
    "gate_descriptor_sha256": "bcb1e36eb7e5a422d93ede7ea25eac9821a8cbdf6699798345428184db7ff359",
    "host_log_sha256": "26f0ac8193a1e56c19e0c5e2e70482131a41397fdcf0a64c5d14d51c8a05446f",
    "preflight": "ready",
    "same_head_gate_reads": [
      "full regression",
      "quality gates"
    ]
  },
  {
    "round": 3,
    "direct_launch_receipt": {
      "accepted_effort": "high",
      "accepted_model": "gpt-6.3-astra",
      "admitted_writer_owners": [
        "01a26cfa-d02d-74f1-993f-63b764bdb3e6",
        "orchestrator:integration-w1",
        "orchestrator:outcome-gap-2-d351d5a72f93"
      ],
      "execution_owner": "01a26d35-5743-7da1-91c4-117a25bfd31f",
      "expected_base": "d351d5a72f933ebccf0cb54d2a82f054172b1fc5",
      "issued_at": "2026-12-13T02:22:23.967Z",
      "no_history_run_id": "01a26d35-5743-7da1-91c4-117a25bfd31f",
      "verdict_owner": "01a26d35-5743-7da1-91c4-117a25bfd31f"
    },
    "dispatch_payload_binding": {
      "envelope_sha256": "ef34bf3cde9b14c3326e4f5a812ec1a31701429158dfeb735ea1d1ef62a7c8b5",
      "expected_base": "d351d5a72f933ebccf0cb54d2a82f054172b1fc5",
      "instruction_sha256": "5c1ed9990f8a2415a3c4eb134e1756776f50f0c7915fcb6c07c219954fde8df2",
      "native_message": "opaque",
      "payload_bytes": 41555,
      "payload_encoding": "plaintext-utf8",
      "payload_sha256": "2ff484c688ff884a256c328590f508deee10d92f95b8a971d3c9c594027ea8ee",
      "protocol_sha256": "eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9",
      "schema": "protected-payload-binding-v1",
      "source_tuple": [
        {
          "bytes": 10868,
          "path": "docs/impl-guides/b11-swift-impl-guide-20261213-0209.md",
          "sha256": "e3671ba16beff165f7fc556576a2ab38063c9c49e91d3fb4c94e100c29125220"
        },
        {
          "bytes": 42663,
          "path": "docs/impl-guides/b11-swift-impl-guide-20261213-0209-impl-report-20261213-0300.md",
          "sha256": "f43b7009c22b4653da3f6367623ef162847983dd7fb112af6274793bab31ed76"
        },
        {
          "bytes": 82699,
          "path": "docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md",
          "sha256": "e18a232b9deb561320ba427e8b766b242a1c2926039d26b4a5685b54d9ac608d"
        }
      ],
      "toolkit_root": "/Users/botmateusz/workspaces/claude/claude-skills-b11/.plumbrule/tmp.noindex/b11/r3/host/checkout"
    },
    "gate_descriptor_sha256": "d149ecf904a7a3e5f1a9eb8bf69a1f7ccb14335da207bc34bb7a4fb0fe487373",
    "host_log_sha256": "a1001783b5eaa34a08bd3e80f7e7f5dd5a1b888851c83dbc204c6166f5cbba8f",
    "preflight": "ready",
    "same_head_gate_reads": [
      "full regression",
      "quality gates"
    ]
  },
  {
    "stage": "outcome-review",
    "direct_launch_receipt": {
      "accepted_effort": "high",
      "accepted_model": "gpt-6.3-astra",
      "admitted_writer_owners": [
        "01a26cfa-d02d-74f1-993f-63b764bdb3e6",
        "orchestrator:integration-w1",
        "orchestrator:outcome-b11-outcome-d0ce33757",
        "orchestrator:outcome-gap-2-d0ce33757a98"
      ],
      "execution_owner": "01a26d40-3379-7fc1-87ac-d8b0319d9b05",
      "expected_base": "d0ce33757a98ba7f54faecbb81832f6f531499a5",
      "issued_at": "2026-12-13T02:34:15.493Z",
      "no_history_run_id": "01a26d40-3379-7fc1-87ac-d8b0319d9b05",
      "verdict_owner": "01a26d40-3379-7fc1-87ac-d8b0319d9b05"
    },
    "dispatch_payload_binding": {
      "envelope_sha256": "d16222141d25412eaa8e17fc86c54994d42e5186145e55efa2db2f39e8b5bbba",
      "expected_base": "d0ce33757a98ba7f54faecbb81832f6f531499a5",
      "instruction_sha256": "c29d19be5bf707f7c2b4e356e7465317f2cf9a807fefb94e365d374941af7395",
      "native_message": "opaque",
      "payload_bytes": 37522,
      "payload_encoding": "plaintext-utf8",
      "payload_sha256": "8a2f7d0b0a68c5a68ca148553907b0db40569a8a87a79f4458cd6c7c8f2cc982",
      "protocol_sha256": "eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9",
      "schema": "protected-payload-binding-v1",
      "source_tuple": [
        {
          "bytes": 36664,
          "path": "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md",
          "sha256": "306a9668cc19838b201a8b677529bda5d2e144906b9faab004119a3b53760802"
        },
        {
          "bytes": 45589,
          "path": "docs/impl-guides/b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md",
          "sha256": "6e56fa39c76662a565ecbcfec7cce79c26d5a2d2889467756fc59755d5a9abbb"
        },
        {
          "bytes": 10868,
          "path": "docs/impl-guides/b11-swift-impl-guide-20261213-0209.md",
          "sha256": "e3671ba16beff165f7fc556576a2ab38063c9c49e91d3fb4c94e100c29125220"
        }
      ],
      "toolkit_root": "/Users/botmateusz/workspaces/claude/claude-skills-b11/.plumbrule/tmp.noindex/b11/r3/outcome/checkout"
    },
    "preflight": "ready"
  }
]
```

## Closing review

The independent outcome owner checked all eight effects at `d0ce33757a98ba7f54faecbb81832f6f531499a5` against `docs/impl-guides/b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md`. Fresh readings covered OP-01, OP-02, OP-04 and OP-07. The staged reader could not reuse the three round 2 readings and Swift changed after that verification. The remaining four effects reused matching round 1 evidence after a scope comparison. No effects were excluded. The last two stage rows close both guides on the same measurement. The Swift tests use contained XCTest fixtures. A live Xcode project and installation were outside this run.

## Full regression and holistic review

| Round | Run | HEAD | Tests | Seconds | Coverage | Log SHA-256 |
|---|---|---|---|---|---|---|
| 1 | implementation | `c0d28686286c7843d35a3f525a568827cd0fad70` | 7259 | 638.2 | 94%, 88%, 88%, 88%, 98% | `8245058ea91906c1eb61014bedffad049c9eae3ca26c986c2c5f47e9e8a3ba15` |
| 1 | pre-verifier | `b7da286adb0b76d53bf25dabde28ec3d91ac6683` | 7259 | 662.4 | 94%, 88%, 88%, 88%, 98% | `7398743285e548afc857a2d95b0b29dc873ae099c32b86d63c07c0c98202ea2d` |
| 2 | implementation | `819c419c8090c074caf5089650115f3346056d3e` | 7265 | 687.2 | 94%, 88%, 88%, 88%, 98% | `3360bbca2eb907c68267bcbf050e7e34a5fe3168a74721fc860ea7a905f834a9` |
| 2 | pre-verifier | `6291190e667f34bc165e94ef9acfeb92a02e689d` | 7265 | 659.2 | 94%, 88%, 88%, 88%, 98% | `26f0ac8193a1e56c19e0c5e2e70482131a41397fdcf0a64c5d14d51c8a05446f` |
| 3 | implementation | `5c64a682d22d0f538025c0126e4b4563603ade13` | 7267 | 565.3 | 94%, 88%, 88%, 88%, 98% | `b149a31f7d279a24c796d00fa306fb2e01932067fc2260310590781685db6a49` |
| 3 | pre-verifier | `d351d5a72f933ebccf0cb54d2a82f054172b1fc5` | 7267 | 589.6 | 94%, 88%, 88%, 88%, 98% | `a1001783b5eaa34a08bd3e80f7e7f5dd5a1b888851c83dbc204c6166f5cbba8f` |

All three rounds passed regression, the holistic diff audit and the published gates. The 193-module suite increased from 7,215 to 7,267 tests. Existing test identities are preserved. The 11-module differential lane is clean. Coverage is shown in published order against 91%, 83%, 83%, 85% and 95%. Lossless lifecycle validation, payload, Ruff format and lint, mypy and ShellCheck all exited zero. Scope, command, byte count and hash live in the implementation and verification reports. No host evidence substituted for independent review.

The first baseline ran concurrently with drafts and was repeated cleanly. One round 1 host run encountered a transient SIGTERM test failure. Binding refused. The test passed in isolation and a new snapshot, full run and binding passed at the unchanged HEAD. Round 2 first caught a raw history lookup at 78b18db2. The integration repair at 819c419c reused the existing history reader. The repeated whole block passed, followed by a new snapshot, whole host run and binding after the report and stage commits. The separate forced-layout diagnostic outside the published lane reproduced the 11 known baseline exceptions in nine modules recorded in the first implementation report. Each failure matched the baseline. The three affected modules passed 189 forced-layout checks after the history repair.

The final orchestration total is 4,322,056 B of 4,324,000 B, leaving 1,944 B. Growth of 7,124 B exceeded the planning aim by 624 B. The largest skill is 46,918 B of 48,000 B. Family ceilings were unchanged and context provenance checked cleanly. This delivery is local to the B11 branch. It includes no installation, release-file change, push or tag.

Round 3 retained the wrapper assertion and added the required historical replay in tests/test_probe_runner.py. The replay recovered all three source positions at 01bafe43, and the final scan returned no sites. The signed implementation report includes the class sweep table. Recollecting the writer after publication refused to reconstruct a first attempt that was already committed. The runtime round_gaps and merge_collections readers joined the validated result collection to the committed report and stage span. The combined provenance passed admitted_probe and before-verifier preflight at d351d5a7. The host queued for the shared measurement slot after the snapshot.

## Cost evidence

| Report | Launches | Handoffs | Waits | Retries | Prompt B | Context B | Local s |
|---|---|---|---|---|---|---|---|
| `b11-impl-guide-20261212-2058-impl-report-20261212-2326.md` | 6 | 1 | 1 | 0 | 264903 | 168639 | 7834 |
| `b11-impl-guide-20261212-2058-verify-report-20261213-0020.md` | 1 | 1 | 1 | 0 | 46167 | 214260 | 890 |
| `b11-impl-guide-20261212-2058-impl-report-20261213-0124.md` | 4 | 1 | 2 | 1 | 169262 | 108227 | 3332 |
| `b11-impl-guide-20261212-2058-verify-report-20261213-0156.md` | 1 | 1 | 1 | 0 | 42892 | 323345 | 1011 |
| `b11-swift-impl-guide-20261213-0209-impl-report-20261213-0300.md` | 3 | 2 | 2 | 1 | 57966 | 21771 | 2644 |
| `b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md` | 1 | 1 | 1 | 0 | 41555 | 136230 | 499 |
| `outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md` | 1 | 1 | 1 | 0 | 37522 | 93121 | 271 |

The local intervals and byte counts above use the runtime receipts and their individual measurement boundaries. Runtime tokens and monetary spend are unavailable. The seven report intervals cover 17 model launches. The separate initial and IV planners bring total sessions to 19. The initial estimate was nine for one round or 37 for five fully staffed rounds. The reduced second attempt used three writers. Round 3 used one writer and two signing sessions. The first corrected its class sweep table, then an in-scope historical test at 5c64a682 superseded the unpublished draft. The final session signed the new result after fresh gates. Measured critical paths use turn-start through turn-completion and the regression runner durations. No exact planner return timestamp is available.

Round 1 · Critical path: planner unavailable · wave-1 max 95.6m · full-gate 10.6m

Round 2 · Critical path: planner unavailable · wave-1 max 10.2m · full-gate 11.5m

Round 3 · Critical path: planner unavailable · wave-1 max 2.0m · full-gate 9.4m

## Committed inventory

| Path | Last content commit | SHA-256 |
|---|---|---|
| `docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md` | `9548e51f6b9744634f1595707e6a901b991010bf` | `306a9668cc19838b201a8b677529bda5d2e144906b9faab004119a3b53760802` |
| `docs/impl-guides/review-cycle-delivery-20261212-2057.md` | `fd89ca250b9c9b7fc55635e754165db13724c024` | `ce32c4ea63a571efe4a45168e499e0567bdced0d963b0ca3cdc33e722fcd034d` |
| `docs/impl-guides/b11-impl-guide-20261212-2058-goal.md` | `fd89ca250b9c9b7fc55635e754165db13724c024` | `89916a77cebc7c87eca3e94d13da2966a6f93af0a76869ad7e14c34d27a7bd51` |
| `docs/impl-guides/b11-impl-guide-20261212-2058.md` | `fd89ca250b9c9b7fc55635e754165db13724c024` | `9217f8584c31de4b80e68ceba55c214a0e336ba0c20604bf29b7848aacb81357` |
| `docs/impl-guides/b11-swift-impl-guide-20261213-0209.md` | `e44418e1e7c714df20a6eab5284b5e806f0f1b2d` | `e3671ba16beff165f7fc556576a2ab38063c9c49e91d3fb4c94e100c29125220` |
| `docs/impl-guides/b11-impl-guide-20261212-2058-impl-report-20261212-2326.md` | `38758d17a28dce5a005b60579c8da1fe32bebd82` | `64a26b9e8ba343769e37ce81daad538b5b549abdf780a5e2a0a1bb9104dff336` |
| `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0020.md` | `f9a9dc34330f5dc50b02e3403b609a8270318555` | `3adb7037a41648d2d40d3382557378b09bb00630261f78b3f7ba517e0ce0ff83` |
| `docs/impl-guides/b11-impl-guide-20261212-2058-impl-report-20261213-0124.md` | `3f2a705d4e7c86970b9457b9c9412811e3f1600f` | `877983f22964e4e19078442af3e74a6ff09251308b03e6a21267c6f34984eda6` |
| `docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md` | `89183bd6594f2d64353784763a24edaba4ec7d4b` | `e18a232b9deb561320ba427e8b766b242a1c2926039d26b4a5685b54d9ac608d` |
| `docs/impl-guides/b11-swift-impl-guide-20261213-0209-impl-report-20261213-0300.md` | `6d11ebde8de03e69a20dd3724095bec91cdcbccc` | `f43b7009c22b4653da3f6367623ef162847983dd7fb112af6274793bab31ed76` |
| `docs/impl-guides/b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md` | `c68b837111a7b84b0e52bc75b99b5292368a5e60` | `6e56fa39c76662a565ecbcfec7cce79c26d5a2d2889467756fc59755d5a9abbb` |
| `docs/audits/outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md` | `a8822fa024820cee41fffcefaa5ee4afecd85a9d` | `85e57a783484bd5d48882ed35e8c8052fd4e999cf4d11190dde5ac87a2663248` |
| `docs/cycle-state/review-cycle-delivery-20261212-2057-ledger-20261212-2113.md` | `6ed66205cf631ea6368ce009aabfcacd28e3c59d` | `b153090dc87ffda568792ef70e519fdaa515ce84bc88e9b058850c30501e0c1a` |
| `docs/cycle-state/review-cycle-delivery-20261212-2057-stages-20261212-2113.md` | `79733606ee0f4386332392b230030402790dd057` | `9d5e789a12286c09864c2442f159f3cc095669d042834b00d17281575d88c3c9` |
| `docs/cycle-state/evidence/round-0/review-cycle-delivery-20261212-2057-ledger-20261212-2113-open-refs-0.json` | `fd89ca250b9c9b7fc55635e754165db13724c024` | `b0cdd7ea32c938601e0eaa2564345451542421556b9d986167d60eddcaae5228` |
| `docs/cycle-state/evidence/round-1/review-cycle-delivery-20261212-2057-ledger-20261212-2113-open-refs-1.json` | `ab260c1478a17ec5f6001abca2fe61fe0f6b3208` | `744c3d8e7fbc1b8acae2402e89d4121c241a2897405e127d251d2edc89e41126` |
| `docs/cycle-state/evidence/round-2/review-cycle-delivery-20261212-2057-ledger-20261212-2113-open-refs-2.json` | `7ac454268232544ad6cbe7fb680e5e4854df609b` | `210be8df49bb9415e407272ec0d9f39a469a2edff6469009c138978b38dd3109` |
| `docs/cycle-state/evidence/round-3/review-cycle-delivery-20261212-2057-ledger-20261212-2113-open-refs-3.json` | `d0ce33757a98ba7f54faecbb81832f6f531499a5` | `135793d993e44096ee0a812fbc2b6fead4717af9740805abf39787d6ac075406` |
| `docs/cycle-state/evidence/round-3/review-cycle-delivery-20261212-2057-ledger-20261212-2113-open-refs-4.json` | `6ed66205cf631ea6368ce009aabfcacd28e3c59d` | `562b3d19c078a75b6d7e0409c29cdf8f29bfde8e3af95d6e727287cc11a2615c` |

## Final phase snapshot

```json
{
  "root_reports": [
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md"
  ],
  "measured_roots": [
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md"
  ],
  "target_refs": [
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-01",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-02",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-03",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-04",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-05",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-06",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-07",
    "docs/audits/operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics.md#OP-08",
    "docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md#IV-01"
  ],
  "target_open_refs": [],
  "effect_queue": [],
  "outcome_reports": [
    "docs/audits/outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md"
  ],
  "resume": {
    "budget_state": "available",
    "closed_after_stop": {},
    "completed_current_rounds": 3,
    "cycle_complete": true,
    "dirty": [],
    "effect_pending": [],
    "global_gate_resumptions": [],
    "guide": "docs/impl-guides/b11-swift-impl-guide-20261213-0209.md",
    "guide_chain": [
      {
        "guide": "docs/impl-guides/b11-impl-guide-20261212-2058.md",
        "head": "docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md",
        "rounds": [
          1,
          2
        ],
        "source_verification": null
      },
      {
        "guide": "docs/impl-guides/b11-swift-impl-guide-20261213-0209.md",
        "head": "docs/impl-guides/b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md",
        "rounds": [
          3
        ],
        "source_verification": "docs/impl-guides/b11-impl-guide-20261212-2058-verify-report-20261213-0156.md"
      }
    ],
    "historical_iv_copies": {},
    "historical_rounds": 0,
    "launch_admitted": false,
    "ledger_iteration": 4,
    "ledger_observed_spent_rounds": 3,
    "next_action": "cycle complete: clean verification chain and achieved closing outcomes; no terminal is owed (an attestation runs only on operator request)",
    "next_attempt": 4,
    "next_observation_iteration": 5,
    "open_below_floor_ivs": [],
    "open_counts": {
      "EFF": 13,
      "IV": 28,
      "OP": 17
    },
    "open_historical_ivs": [],
    "open_outside_cycle": [
      "docs/audits/code-review-report-v13.md#CR-11",
      "docs/audits/code-review-report-v15.md#CR-06",
      "docs/audits/code-review-report-v15.md#CR-07",
      "docs/audits/latest-changes-review-20260816-2146.md#LCR-13",
      "docs/audits/latest-changes-review-20260816-2146.md#LCR-15",
      "docs/audits/latest-changes-review-20260816-2146.md#LCR-17",
      "docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13",
      "docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04",
      "docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04",
      "docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01",
      "docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02",
      "docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01",
      "docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-02",
      "docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01",
      "docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02",
      "docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02",
      "docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-04",
      "docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-01",
      "docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-02",
      "docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-03",
      "docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-04",
      "docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-05",
      "docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-06",
      "docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01",
      "docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02",
      "docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01",
      "docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01",
      "docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03",
      "docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01",
      "docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02",
      "docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-03",
      "docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-04",
      "docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05",
      "docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01",
      "docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02",
      "docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03",
      "docs/audits/pragmatic-review-report-v167.md#CR-01",
      "docs/audits/pragmatic-review-report-v167.md#CR-02",
      "docs/audits/pragmatic-review-report-v167.md#CR-03",
      "docs/audits/pragmatic-review-report-v167.md#CR-04",
      "docs/audits/pragmatic-review-report-v167.md#CR-05",
      "docs/audits/pragmatic-review-report-v167.md#CR-06",
      "docs/audits/pragmatic-review-report-v167.md#CR-07",
      "docs/audits/pragmatic-review-report-v167.md#CR-08",
      "docs/audits/pragmatic-review-report-v167.md#CR-09",
      "docs/audits/pragmatic-review-report-v167.md#CR-10",
      "docs/audits/pragmatic-review-report-v167.md#CR-11",
      "docs/audits/pragmatic-review-report-v167.md#CR-12",
      "docs/audits/tests-review-report-v3.md#CR-03",
      "docs/audits/tests-review-report-v3.md#CR-04",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23",
      "docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19",
      "docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23",
      "docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24",
      "docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28",
      "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39",
      "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-40",
      "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-41",
      "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-42",
      "docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43",
      "docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08",
      "docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10",
      "docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12",
      "docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13",
      "docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01",
      "docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02",
      "docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-verify-report-20260908-2020.md#IV-09",
      "docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01",
      "docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02"
    ],
    "open_set_cardinality": 78,
    "open_set_digest": "206e948d01843725687c012906ddd03813456e732d970c20ddee0929de6cb089",
    "open_target_ivs": [],
    "outcome_accounting": {
      "rows": [],
      "schema": "outcome-entering-ref-accounting-v1"
    },
    "outcome_evidence_paths": [],
    "outcome_pending": [],
    "phase": "outcome",
    "raw_ledger_iteration": 4,
    "recovery_feedback_is_semantic_verification": false,
    "repair_invocation": null,
    "repair_selection": [],
    "replayed_outcomes": [
      "docs/audits/outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md"
    ],
    "round_bound": 5,
    "schema": "round-close-resume-v1",
    "spent_rounds": 3,
    "stop_reason": null,
    "unadmitted_writer": [],
    "verification_head": "docs/impl-guides/b11-swift-impl-guide-20261213-0209-verify-report-20261213-0327.md",
    "verified": [
      "docs/impl-guides/b11-swift-impl-guide-20261213-0209.md#IMPL-1"
    ]
  }
}
```

## Audit comparison

The latest numbered audit is `docs/audits/code-review-report-v16.md` at `da5538bdc37c3e242c58e1bc4ec8218a57657eba`. The diff through the close input has 902 files changed, 181060 insertions(+), 20018 deletions(-).
