# Lineage profiling harness

The V4 profiler is a diagnostic harness, not a `lineage-v4.py` subcommand. It
derives its 14 routine commands and 7 named recovery exclusions from the live
dispatcher, scans real skill command sites, and runs production package APIs on
deterministic disposable fixture roots.

From outside the repository, run a complete profile with at least five samples
per operation:

```sh
cd /tmp
python3 -B /absolute/path/to/claude-skills/references/lineage-profile.py \
  --root /absolute/path/to/claude-skills \
  --samples 5 \
  --linear-events 512 \
  --output /tmp/lineage-profile.json \
  --profile-output /tmp/lineage-profile-cprofile.json
```

The full JSON carries wall and process-CPU samples, stage timings/counters,
fixture manifests and counts, a separate cProfile invocation per operation,
environment/cache boundaries, and a content digest. The cProfile JSON is a
smaller extraction of the function-level rows.

`--linear-events` is an exact scalable linear-history count, not a number of
extra records. Its default is 512, deliberately above this repository's current
roughly-503-event ledger; the selected count is recorded in both the report's
measurement block and the linear-shape metadata/counts. Smaller values are
useful only for fast local test slices.

The supplied root is used only to derive the dispatcher and skill-site census.
It is never profiled as a live ledger: every writer scenario receives a fresh
temporary fixture copy, proves its exact event delta, and verifies that every
template stayed byte-identical. An explicit writer benchmark with `--root .`
is refused. Persistent output is written only to explicit paths outside the
source checkout. `--census-only` is the read-only way to inspect registry and
skill-site coverage.

The literal two-repository reader shape is checked-in, presealed event data
under `tests/fixtures/lineage-profile/multirepo/`. The harness only copies and
replays it; it does not use a private writer to synthesize a second repository.

No timing threshold is a correctness condition. The report records the host,
architecture, CPU model, Python runtime and uncontrolled filesystem-cache
boundary so comparisons across machines or thermal states are not implied.
