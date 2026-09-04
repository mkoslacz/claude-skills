# Continuous-cycle state

This directory holds live, append-only state for continuous runs, separate from the immutable
lifecycle evidence under `docs/impl-guides/`. It is not a second lifecycle store and carries no
finding identity.

Runs from here on keep these records here:

- the iteration ledger (`-ledger-`), one entry per open-set observation;
- the decision register (`-decisions-`), one entry per deferred operator decision;
- the failure register (`-failures-`), one entry per guard failure observed by the loop; and
- the stage table (`-stages-`), one entry per lifecycle stage in flight.

Each record uses `{cycle plan stem}-{record}-YYYYMMDD-HHMM.md` and remains append-only. Existing
ledgers for finished runs stay in `docs/impl-guides/` and are not moved retroactively.
