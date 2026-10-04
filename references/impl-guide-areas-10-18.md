# impl-guide package-route areas 10-18

On-demand detail for `impl-guide/SKILL.md` `### Validated implementation-readiness package` and
`### Package-admission route`. Read it only when an invocation supplies the explicit
`--package-root` and `--package` form. Rules 10-15 define that form and its authority; Rules 16-18
define admission ordering and both terminal routes.

## Input grammar and authority

10. The package route is explicit and fail-closed; a JSON file is never treated as an ordinary report path.
11. Its exact forms are:

    ```text
    /impl-guide --package-root {exact-prototype-root} --package {relative-package-path} [critical|medium|low] [--goal]
    /impl-guide --package-root {exact-prototype-root} --package {relative-package-path} --source {exact-active-report-path} [--source {exact-active-report-path}]... [critical|medium|low] [--goal]
    ```

12. `--package-root` and `--package` occur exactly once together. The root is the exact directory
    containing `prototype.json`; the package path is a contained, relative path selected by the
    operator, so a custom configured output is supported without discovery.
13. The first form is **package-only**. The second is **package-plus-reviews**:
    `--source` is repeatable, exact, and names only active report paths. A package path supplied positionally, a
    missing root, an omitted package path, or discovered report/package path is rejected rather than
    guessed.
14. A package is technical specification evidence, never a review, lifecycle, or effect source. It
    becomes plannable only through the ordinary `OP-nn` report emitted by the admission route.
15. `--source` does not replace the package-derived OP report. It adds the named original reports to
    the guide's source set, so their exact review refs remain available on overlapping cards.

## Admission and terminal routes

16. Read `references/prototype-implementation-package.md` and complete its deterministic validator
    gate before allocating an operator-findings path, reading package-derived specification rows,
    or making cards.
17. A pass emits the ordinary OP report first; package-only continues with that OP report, while
    package-plus-reviews continues with that OP report and every exact `--source` report. For a
    package-derived OP finding, use that emitted exact `OP-nn` as `**Source:**` and put every
    implemented package trace on its own `**Specification refs:**` line in the exact
    `package@commit::stable-ID` form. Never place a package ref in `Source:` or Handoff Scope. When a
    card also implements an original review finding, retain its original exact `**Source:**` line
    beside the OP source; do not substitute the package for that review identity.
18. A stopped package gate creates no cards and does not fall back to planning only the optional reviews.
