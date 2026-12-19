"""The consumer's `SubagentHandback` writer shape, through the chain to terminal.

`docs/audits/pragmatic-review-report-v173.md#CR-01`: a native Workflow writer
that ends its turn with `SubagentHandback` returned its report. The with-run
chain's native writer is retained by `close-round` and driven to terminal in
both layouts with its transcript in that shape.
"""

from __future__ import annotations

from tests import test_with_run_chain_e2e as legacy
from tests import test_with_run_chain_e2e_2 as new


class LegacyHandbackChainTests(legacy.LegacyWithRunChainTests):
    writer_returns_by_handback = True


class NewHandbackChainTests(new.NewWithRunChainTests):
    writer_returns_by_handback = True
