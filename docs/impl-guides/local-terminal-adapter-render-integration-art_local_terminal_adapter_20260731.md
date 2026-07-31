# Integration receipt — local terminal adapter render

- **Attempt:** `attempt_local_terminal_adapter_render_20260731`
- **Case:** `case_e16414c02471d2c29a1cd7d3`
- **Base ref:** `sha256:49245034e5f20ca607442d51cd54b3d5c042e0de994ccfbc0e4a753105375a5c`
- **Result ref:** `sha256:151e60c5b436f770fb6e75099ac5ed84fbb1f19128b7a071f4a5682213ea65c4`
- **Protected commit:** `2f4e655ec19520f3d0c3b70b207a434f510bff0a`

The render interface is frozen and integrated. The public validator re-derives
the entire prepared payload, the shared literal boundary rejects terminal
controls, and `local_terminal_adapter.py render` emits only exact validated
handoff bytes before creating a local-only external receipt. No UI, delivery,
graph, or verification fact is asserted.

Focused independent gate: 46 tests passed; Ruff, mypy and diff check passed.
