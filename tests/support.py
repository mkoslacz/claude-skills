"""Scaffolding shared by three or more test modules.

The Rule of Three decides what lives here, the same reading that deliberately left
two-occurrence duplication standing elsewhere in this suite. `load_guard` is the only
helper the modules currently repeat three times; the remaining near-duplicates across
`tests/` are pairs with divergent contracts — the two `git`/scratch-repo helpers return
different types and carry per-test isolation, and the two heading-section extractors
differ in return type and in what they do with a missing heading. Consolidating a pair
here would trade a real contract for a cosmetic one.

The module name is deliberately not `test_*`, so `unittest discover` never collects it.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

GUARD_SOURCE = Path(__file__).resolve().parents[1] / "references" / "finding_guard.py"


def load_guard(name: str) -> ModuleType:
    """Execute `references/finding_guard.py` as a fresh module registered under `name`.

    The caller names the registration because each test module keeps its own execution
    of the guard under its own `sys.modules` key, so importing one suite never rebinds
    another's entry. Caching a single module here would read as tidier and would quietly
    couple the suites through shared module state, which is the opposite of what a test
    helper should do.
    """
    spec = importlib.util.spec_from_file_location(name, GUARD_SOURCE)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module
