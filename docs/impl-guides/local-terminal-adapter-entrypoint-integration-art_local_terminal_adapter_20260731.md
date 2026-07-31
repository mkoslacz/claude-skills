# Integration receipt — local terminal adapter entrypoint

- **Attempt:** `attempt_local_terminal_adapter_entrypoint_20260731`
- **Case:** `case_60599644eb6a9b8b158f0153`
- **Base ref:** `sha256:151e60c5b436f770fb6e75099ac5ed84fbb1f19128b7a071f4a5682213ea65c4`
- **Result ref:** `sha256:75dded76856bc2c58fdd86be28c34faaf0907efa835b9947dd7e90439529ed2d`
- **Protected commit:** `d1c5aa975671e80ea1d2858141307ff8428465a1`

`run-ready` forwards exactly the frozen `--root`, `--manifest`, `--request`
and `--output` argv to the existing local ready runner. It does not inspect or
wrap that runner's process-only receipt. The shared reference documents both
modes and their separate evidence boundaries; neither mode asserts UI,
delivery, graph or verification facts.

Focused adapter/ready/router suite: 55 passed. Full Python suite: 945 passed.
Ruff and V4 lint passed.
