# Implementation guide — the operator-selected medium slate

**Source:** `docs/audits/operator-findings-20260805-0802.md`
**Generated:** 2026-08-05 08:05
**Severity filter:** operator-selected — 13 `⚠️ medium` refs, not a severity threshold
**Toolkit version:** 5.10.1

## Scope and triage notes

Thirteen exact refs, chosen by the operator from the 41 open mediums. Every card below binds to the
**original** finding ref; `docs/audits/operator-findings-20260805-0802.md` records the selection and
mints nothing.

### One finding escalated on close reading — say so before planning it

`…-0116.md#IV-02` was recommended to the operator as "`cssStr` not applied on two consuming paths".
Reading it in full, that description is wrong and too mild. `cssStr` **is** applied there; what it
misses is a different terminator class. It replaces only `[\r\n]` among the characters that end a CSS
string, and CSS input preprocessing converts **U+000C (form feed)** to a newline — so a raw U+000C
inside the single-quoted `font-family` value produces a bad-string token, the declaration is
discarded, and everything after the next `;` parses as live CSS. Measured end-to-end through the real
`renderFrames` pipeline and real Chrome: computed `position: fixed`, `z-index: 99999`,
`background-image: url("https://evil.example/pixel")`. JSON carries U+000C as `\f`, so a `.fig`
manifest reaches it.

It stays in scope at the same severity, but the card is written for what it actually is.

### Subject-recurrence counts (Step 1.6)

**The CI guard base — 2 prior delivery cycles, each emitting a fresh finding. Gate fires; recorded, and the operator directed this specific fix.**

| Cycle | What it changed | What it emitted afterwards |
|---|---|---|
| 1 | `IMPL-9` of the 1951 guide replaced `HEAD^` with `merge-base`; the integrator caught a zero-diff regression at integration and restored `before` | `IV-06`, `IV-11`, `IV-07` — a HEAD-equal base on force-push, and a denylist-shaped guard |
| 2 | `IMPL-7` of the 2305 guide made a HEAD-equal push fail and rewrote the guard as an allowlist | `IV-05` — the failing class is too wide and hard-fails ordinary pushes |

Cycle 2 over-corrected in the direction cycle 1 under-corrected. The operator was shown exactly what
`IV-05` breaks (branch creation, tag push, first push) and directed the fix, so the gate is recorded
rather than re-raised. **`IMPL-1` below therefore carries an explicit instruction the previous two
cycles lacked: enumerate every event class and state the expected base for each *before* writing the
condition.** Both previous cycles reasoned about one class at a time and were wrong about a
neighbour both times.

**`cssStr` / `esc` — 2 prior cycles, each emitting a fresh finding. Gate fires; the card changes approach rather than patching a third time.**
`IMPL-7` of the 1951 guide added quote escaping → `IV-04` (entity encoding). `IMPL-4` of the 2305
guide added `&`-first escaping → `IV-02` (U+000C). Each fix was sized to the reported payload. The
finding's own recommendation is to stop extending the denylist and validate against an **allowlist**;
`IMPL-5` below takes that, and takes the step the previous card left undone.

**The probe runner — 2 prior cycles.** `IMPL-5` (1951) and `IMPL-6` (2305) both hardened the mutation
window. `CR-08` and `CR-10` are *not* recurrences of those: both predate them, were emitted by the
v11 audit, and were simply never in scope. Recorded for the count, gate not fired.

**Guard CLI arguments — 1 prior cycle.** `CR-06` is `CR-07`'s sibling from the same audit, explicitly
excluded from that scope. Not a post-fix recurrence.

---

### IMPL-1: Narrow the failing class of the CI guard base to the one that loses coverage

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — repository configuration and contracts
**Reasoning tier:** standard

#### Context
The HEAD-equal branch discriminates on `github.event_name = push` alone and hard-fails. So a push of
a **newly created branch sitting at main's tip** (`before` all-zero → merge-base → HEAD) exits 1; a
**tag push** exits 1 (`on: push:` carries no branch filter); a repository's **first push** exits 1.
All three exited 0 with a notice before this remediation. The error text names a cause that did not
occur — "a force-push to main, or any push whose before-commit is unreachable" — so the diagnosis
misleads as well as the outcome being wrong.

Third pass over this expression; read the recurrence table above first.

#### What to do
1. **Before writing the condition, enumerate every event class this workflow can see and write down
   the base each should resolve to and whether the guard has a real subject.** At minimum:
   `pull_request`; push to `main` with a usable `before`; force-push to `main`; branch creation; tag
   push; a repository's first push; `workflow_dispatch` on `main`; `workflow_dispatch` on a branch.
   Put that table in the implementation report. Both previous cycles reasoned one class at a time
   and were wrong about a neighbour both times.
2. Fail only where coverage is genuinely lost — the pushed ref is the default branch **and** the push
   is not a creation. `github.ref` and `github.event.created` carry that; `event_name` alone does not.
3. Keep the announced pass for branch and tag creations, whose commits were already guarded by the
   push that put them on `main`.
4. Make the error text name the condition that actually fired.

#### Scope
- Files: `.github/workflows/tests.yml`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] a branch creation at main's tip, a tag push, and a first push all pass (announced)
- [ ] a force-push to `main` whose `before` is unreachable still fails
- [ ] the assertion pins the ref/creation discrimination, not the `event_name` string, so the rule
      cannot silently widen back
- [ ] full Python suite green

#### Revert probe
Revert the discrimination to `event_name` alone. Predict the assertion name. Scope the command to
`tests.test_lightweight_contract`.

#### Edge cases
- A repository whose default branch is not `main`.
- A tag pushed to a commit **not** on `main`.

#### Test scenarios
- **Unit:** the extracted step block against each enumerated event class.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-2: Reject an option-shaped `--base`

**Source:** `docs/audits/code-review-report-v11.md#CR-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — lifecycle guard
**Reasoning tier:** standard

#### Context
`--base` reaches `git diff … <base>` and `git show "{base}:{path}"` unvalidated and with no `--`
terminator, so an option-shaped value is consumed as an option. Probed on a repo with a tampered
committed artifact: `--base=--output=/tmp/pwned_by_finding_guard` **created that file** and printed
`ok (1 findings, 0 cards, 1 open)`, exit 0, where `--base HEAD` gives the immutability ERROR and exit
1. Git exits 0, so `returncode` never trips. Sibling of the `--base ""` fix this loop already shipped.

#### What to do
1. Reject a `--base` beginning with `-` at parse time, beside the existing empty-string and `--root`
   validations.
2. Resolve the value once via `git rev-parse --verify "$base^{commit}"` and pass `--` before the
   revision at every call site, so a future value cannot be re-read as an option.
3. Test the class, not the one probed string: a leading `-`, a leading `--`, and a value that is a
   real ref must all behave correctly.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] `check --root . "--base=--output=/tmp/x"` exits 1 and creates no file
- [ ] a legitimate `--base HEAD~3` and a branch name still work
- [ ] `--` terminates the revision at every `_git` call site that takes a base
- [ ] full Python suite green

#### Revert probe
Revert the parse-time rejection. Predict the new test names.

#### Edge cases
- A branch legitimately named with a leading dash is not supported by git either; refuse it loudly.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-3: Make the probe runner honour the containment it declares, and never lose the tree silently

**Source:** `docs/audits/code-review-report-v11.md#CR-08`
**Source:** `docs/audits/code-review-report-v11.md#CR-10`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — probe runner
**Reasoning tier:** high

#### Context
Two defects in the tool this whole workflow runs on, and both matter because a probe spec is
**written by one agent and executed by another** — a cross-agent trust boundary this loop crossed
more than thirty times.

`CR-08`: the module docstring states the first refusal as "the target must exist, be a regular file,
**and live under the root**". `validate` implements the first two and none of the third. Probed with
`--root pr/root` and specs naming `../outside/victim.txt` and an absolute path: verdicts
`green-control`/`green-control`, exit 0, and copies taken during the window show the out-of-root file
was rewritten. None of the tests covers containment.

`CR-10`: `finally: target.write_bytes(snapshot)` has no guard and neither `execute` nor `main` handles
exceptions, so a failed restore escapes as a raw traceback and loses three things at once — the tree
stays corrupted, every already-measured probe result is discarded before `report` runs, and nothing
names the file left mutated. The `restore-failed` verdict only covers a write that *succeeds* with
differing bytes. Probed: a second probe whose command `chmod 444`s the target → exit 1, **stdout
empty**, `PermissionError` traceback, target left `[]` mode 444.

#### What to do
1. Refuse a target that does not resolve under the root, with a distinct `target-outside-root:`
   reason. Cover `../`, an absolute path, and a symlink escaping the root.
2. Wrap `measure` per probe so any exception becomes a `restore-failed` result rather than escaping.
3. **Always print the table**, even when a probe raised — the already-measured results are the
   evidence the round paid for.
4. When the tree is left mutated, abort the remaining probes and say so explicitly, naming the path.
5. Test all four. The containment tests are the ones with no coverage today.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`

#### Definition of Done
- [ ] a spec naming a target outside `--root` is refused and writes nothing
- [ ] a symlink whose target escapes the root is refused
- [ ] a probe whose restore raises yields `restore-failed`, the table still prints, and the message
      names the mutated path
- [ ] remaining probes are abandoned once the tree is known-mutated
- [ ] the existing probe-runner tests still pass; full Python suite green

#### Revert probe
One per half: revert the containment check; and revert the per-probe exception wrapping. Predict each
one's test names separately. Scope to `tests.test_probe_runner`.

#### Edge cases
- `--root` given as a relative path, and a target reached through a symlinked root.
- A restore that fails because the file was deleted rather than made read-only.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-4: Make the npm-audit gate account for what the report declares

**Source:** `docs/audits/code-review-report-v11.md#CR-65`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — prototype quality gates
**Reasoning tier:** standard

#### Context
The repository's only vulnerability alarm passes on reports declaring vulnerabilities it never
mapped. `normalizeAdvisories` never cross-checks `metadata.vulnerabilities.total` against the
advisories it derived, and the only aggregate guard cannot fire when the `vulnerabilities` object is
empty. String-form `via` entries are silently skipped. Re-probed: a report with
`"vulnerabilities":{"high":3,"critical":2,"total":5}` and an empty object prints
`npm audit policy accepted 0 advisory paths with 0 approved exceptions.` and exits **0**.

#### What to do
1. Assert the declared `metadata.vulnerabilities.total` is fully accounted for by the advisories
   derived, and that every per-package `via` entry maps to something.
2. Raise `AUDIT_UNAVAILABLE` on any shortfall — an unmappable report is an unknown state, not a clean
   one.
3. Test with the probed shape and with a string-form `via`.
4. Use a temp fixture policy, never the live `npm-audit-policy.json` — CLAUDE.md records why.

#### Scope
- Files: `design-prototype/tools/quality/check-npm-audit.js`, its tests

#### Definition of Done
- [ ] the probed report exits non-zero with an explicit unaccounted-for message
- [ ] a genuinely clean report still exits 0
- [ ] a string-form `via` no longer disappears
- [ ] `npm run test`, `test:coverage`, `lint`, `format:check` pass

#### Revert probe
Revert the accounting assertion. Predict the test name. Node probe: the runner cannot validate it —
say so; the integrator measures by hand.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-5: Stop extending the CSS denylist — validate the value instead

**Source:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — prototype renderer
**Reasoning tier:** high

#### Context
Third cycle on this function, and the third fix sized to the reported payload. `cssStr` escapes `&`
first and neutralises the whole character-reference class — and still replaces only `[\r\n]` among
the characters that terminate a CSS string. CSS input preprocessing converts **U+000C** to a
newline, so a raw U+000C inside the single-quoted `font-family` value produces a bad-string token,
the declaration is discarded, and everything after the next `;` parses as live CSS. Measured
end-to-end through `renderFrames` and real Chrome: computed `position: fixed`, `z-index: 99999`,
`background-image: url("https://evil.example/pixel")` — the same full-viewport overlay and outbound
request as the previous round, in the same function. JSON carries U+000C as `\f`, so a `.fig`
manifest or `prototype.json` reaches it.

The pattern is the finding, not the character. Read the recurrence table above.

#### What to do
1. **Take the step the previous card left undone**: validate `fontName.family` — and the image
   filename at the `url(...)` site — against an **allowlist** charset, and drop a non-conforming
   value outright. That is what ends the cycle; a fourth denylist entry does not.
2. If hand-quoting must remain anywhere, widen the newline rule to every CSS newline and C0 control
   rather than adding U+000C by name.
3. **Derive the test from the property, not from a list of literals**: sweep a range of control
   characters and assert `getComputedStyle` sees no injected declaration. A test enumerating the
   three payloads found so far is the guard shape this repository has shipped six times.
4. Well-formed input must render unchanged.

#### Scope
- Files: `design-prototype/tools/render.js`, its Node tests

#### Definition of Done
- [ ] a `fontName.family` carrying U+000C produces no live declaration
- [ ] the swept control-character range produces none either
- [ ] the two previously probed payloads stay inert
- [ ] a legitimate font family and image filename render unchanged
- [ ] all Node gates pass

#### Revert probe
Revert the validation. Predict the swept-property test name. The runner cannot validate a Node probe.

#### Edge cases
- A legitimate family name with a space, a hyphen, or non-ASCII — the allowlist must not break real
  fonts. Say what it admits.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-6: Refuse a thread anchor that is not a same-origin http(s) page

**Source:** `docs/audits/code-review-report-v11.md#CR-68`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — prototype comment runtime
**Reasoning tier:** high

#### Context
Stored XSS in the shipped prototype runtime. `anchor.page` is written by the client at `add()` and
stored in Firestore, so anyone who can write a thread controls it; `openThread` passes the
constructed URL to `location.assign(...)`, and `openHashThread` triggers that **automatically** from
`#c=<id>`. A `javascript:` value survives URL construction intact — probed with the WHATWG parser:
`new URL("javascript:fetch(...)", "https://proto.example.com/index.html")` keeps protocol
`javascript:` and the payload through `searchParams.set` and `hash`.

Rated medium because it lives in a template rather than the toolkit, but the exploit path is complete
and needs no user interaction beyond opening a link.

#### What to do
1. Reject any `anchor.page` whose **resolved** URL is not same-origin `http`/`https` — resolve first,
   then check, because the check must see what the browser will see.
2. Prefer restricting it to a bare filename before it reaches `new URL` if that fits the data model;
   say which you chose and why.
3. Apply it on the read path, not only at `add()` — existing Firestore documents already carry
   whatever was written before this fix.
4. Test the class: `javascript:`, `data:`, a protocol-relative `//evil.example`, an absolute
   cross-origin URL, and a legitimate relative page.

#### Scope
- Files: `design-prototype/templates/proto-comments.js`, its tests

#### Definition of Done
- [ ] a `javascript:` anchor never reaches `location.assign`
- [ ] `data:` and cross-origin absolute URLs are refused too
- [ ] a legitimate relative page still navigates
- [ ] the refusal happens on read, so pre-existing stored values are covered
- [ ] all Node gates pass

#### Revert probe
Revert the scheme check. Predict the test names.

#### Edge cases
- A page name containing a query or fragment; a same-origin absolute URL.
- `CR-14` records that `templates/*.js` is outside the lint and format globs — do not let that stop
  the fix, and note it if the new code cannot be linted.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-7: Point `.gitattributes` at the evidence that exists, and retire the dead installer

**Source:** `docs/audits/code-review-report-v11.md#CR-22`
**Source:** `docs/audits/code-review-report-v11.md#CR-24`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — repository configuration and contracts
**Reasoning tier:** standard

#### Context
`CR-22`: the rule reads `.review-lineage/v4/events/*.json -text` — a path with **0 tracked entries**.
The evidence moved to `.review-lineage-archive/20260731-v4/v4/events/`, where 945 tracked JSON files
now sit outside the rule. `git check-attr text` on a real archived file returns `unspecified`
(normalisable); on the dead path, `unset` (protected). The protection applies to zero files and is
withheld from all 945.

`CR-24`: `brain-memory/codex-setup/` holds 3 tracked files never touched since the bootstrap commit,
and **nothing references the directory** — no SKILL.md, README, test, changelog entry or script. The
live bootstrap is `brain-memory/setup/`. Both dead scripts are still swept by the shellcheck gate, and
a newcomer sees two competing installers with no signal which is live.

#### What to do
1. Repoint the attribute at `.review-lineage-archive/**/events/*.json`.
2. Assert the **invariant**, not today's paths: every `.gitattributes` pattern must match at least one
   tracked file. That is what catches the next path that moves.
3. Delete `brain-memory/codex-setup/` (Git history preserves it, as with the retired lineage graph),
   or reference it and give it a contract test. Deleting is the recommendation; say which you did.

#### Scope
- Files: `.gitattributes`, `brain-memory/codex-setup/`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] `git check-attr text` on an archived events file reports `unset`
- [ ] a `.gitattributes` pattern matching no tracked path reddens a test
- [ ] the dead installer is gone or wired, and the shellcheck sweep reflects the choice
- [ ] full Python suite green

#### Revert probe
Repoint the attribute back at the dead path. Predict the new pattern-coverage test name.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-8: Delete two references that are unreachable and untrue

**Source:** `docs/audits/code-review-report-v11.md#CR-19`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — repository configuration and contracts
**Reasoning tier:** standard

#### Context
`references/documentation-integrity.md` and `references/skill-byte-budget.md` are symlinked into all
20 skill directories, reachable from no active instruction, and **both state things that are false**:
the first describes "the repository-wide integrity test" that was deleted in `f1f4cad` with no
replacement; the second says "There are no waivers or transition manifests" while
`tools/skill_payload_budget.py` ships `TARGET_EXEMPTIONS` with one active waiver CLAUDE.md documents.
Probed: replacing both bodies with a stub leaves the suite green. The root cause is a one-directional
guard — every cited reference must exist, but no sweep asks whether every reference is cited.

#### What to do
1. Delete both files.
2. Add the reverse sweep: every `references/*.md` must be named by at least one tracked active
   instruction, with deliberate exceptions as **named entries** in the `TARGET_EXEMPTIONS` shape — a
   list, not a silent skip.
3. Run `./install.sh` if symlink inventory changes, and confirm the symlink contract test still passes.

#### Scope
- Files: `references/documentation-integrity.md`, `references/skill-byte-budget.md`,
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] both files are gone
- [ ] adding an uncited `references/*.md` reddens the new sweep
- [ ] a deliberate exception is possible and must be named
- [ ] the symlink contract test passes; full Python suite green

#### Revert probe
Add a scratch uncited `references/*.md`. Predict the sweep test name — this probe adds a file rather
than reverting code, so state that shape explicitly.

#### Edge cases
- A reference cited only from CLAUDE.md or README rather than a SKILL.md — decide whether that counts
  and say so.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-9: Stop the README publishing floors it does not enforce

**Source:** `docs/audits/code-review-report-v11.md#CR-17`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — prototype quality gates
**Reasoning tier:** standard

#### Context
`design-prototype/tools/README.md` publishes coverage floors that are not the enforced ones **and
instructs readers to defend the published numbers**: "The existing suite-count floor remains 52
tests; the new versioned renderer floor is 55% / 30% / 50% … never lower a declared renderer floor."
The live gate enforces `minimum_tests: 89` and `render.js` at `65.5/41.27/56.76`. A sample receipt
shows `"tests":56` against a real run printing `"tests":89`. A maintainer honouring the README's own
rule could lower the real floors to 55/30/50 and believe they had complied.

#### What to do
1. Delete the inlined numbers and point at the baseline JSON as the single source — or derive them.
2. If any number stays, pin it: a two-line assertion that every floor quoted in the README matches
   the baseline. The JSON is machine-readable, so this is cheap.
3. Fix the sample receipt or mark it explicitly as illustrative.

#### Scope
- Files: `design-prototype/tools/README.md`, `design-prototype/tools/test/**` (the quality suite)

#### Definition of Done
- [ ] no README number contradicts the baseline
- [ ] changing a baseline floor without updating a quoted one reddens a test, or no number is quoted
- [ ] all Node gates pass

#### Revert probe
Re-inline a wrong floor. Predict the assertion name; if the card removes every number instead,
declare a green control and say what staying green demonstrates.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

### IMPL-10: Narrow the standing-approval allowlist to what is actually used and reversible

**Source:** `docs/audits/code-review-report-v11.md#CR-28`
**Source:** `docs/audits/code-review-report-v11.md#CR-29`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — repository configuration and contracts
**Reasoning tier:** standard

#### Context
This one is about the operator's own machine, not CI.

`CR-28`: the allowlist carries `Bash(find *)`, `Bash(cp *)` and `Bash(cd *)`. `find` with
`-exec`/`-delete` is arbitrary execution and deletion under a prefix approved as a read-only helper;
`cp` is arbitrary overwrite of any user-writable file — including `.claude/settings.json` itself,
`~/.claude/CLAUDE.md`, and the session-start hooks `brain-memory` installs as executables. v10's
CR-28 named the breadth in its problem text and fixed only the stale-entry half.

`CR-29`: `Bash(git stash*)` sits under "Tier 3 — Local state changes (**reversible**)". `git stash
drop` and `git stash clear` discard work with no reflog entry a normal recovery reaches. The file's
own exclusion list rejects `git checkout*` and `git clean*` on exactly the criterion `git stash*`
fails. The toolkit states this rule three times and ships a default violating it.

#### What to do
1. Narrow `find` to the used shapes (`Bash(find . -name*)`, `Bash(find . -type*)`) and drop
   `Bash(cp *)` and `Bash(cd *)` — the tools use absolute paths, and Bash already persists cwd.
2. Narrow `git stash*` to `push*`/`list*`/`show*`/`pop*`; move `drop`/`clear` to the NOT-included list
   with the one-line reason its neighbours carry.
3. Mirror both into `.claude/settings.json` and `references/baseline-allowlist.md`.
4. Assert it: no allowlist entry may match the documented destructive set. **No test reads this
   repository's own allowlist today** — that absence is why both halves survived a round that fixed
   their siblings.

#### Scope
- Files: `.claude/settings.json`, `references/baseline-allowlist.md`,
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] the four broad entries are narrowed or gone
- [ ] `drop`/`clear` are documented as excluded, with a reason
- [ ] the documented list and the live settings agree, and a test reads both
- [ ] adding a destructive entry to either reddens that test
- [ ] full Python suite green

#### Revert probe
Re-add `Bash(cp *)` to the live settings. Predict the new allowlist test name.

#### Edge cases
- An entry the repository's own tooling genuinely needs — if narrowing breaks a documented workflow,
  report it rather than widening back silently.

#### Dependencies
- Blocked by: none · Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Reverse reachability sweep (every reference must be cited, not only every citation resolve) | IMPL-8 | `tests/test_lightweight_contract.py` | IMPL-8 |
| Pattern-coverage assertion for `.gitattributes` (every pattern matches a tracked path) | IMPL-7 | `tests/test_lightweight_contract.py` | IMPL-7 |
| The repository's own allowlist read by a test | IMPL-10 | `tests/test_lightweight_contract.py` | IMPL-10 |
| Allowlist charset validation replacing a denylist for untrusted CSS values | IMPL-5 | `design-prototype/tools/render.js` | IMPL-5 |

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier, cheapest first, then split by file ownership. No agent line carries a
tier range.

Workstream C is a **single sequential owner**: four of its cards write
`tests/test_lightweight_contract.py`.

### Round 1 — `standard` (parallel)
- **Agent 1 — Workstream A: lifecycle guard** — IMPL-2 — files: `references/finding_guard.py`,
  `tests/test_finding_guard.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: prototype quality gates** — IMPL-4, IMPL-9 — files:
  `design-prototype/tools/quality/**`, `design-prototype/tools/README.md`, their tests —
  complexity: M — reasoning: standard
- **Agent 3 — Workstream C: repository configuration and contracts** — IMPL-1, IMPL-7, IMPL-8,
  IMPL-10 — files: `.github/workflows/tests.yml`, `.gitattributes`, `.claude/settings.json`,
  `references/baseline-allowlist.md`, `references/documentation-integrity.md`,
  `references/skill-byte-budget.md`, `brain-memory/codex-setup/`,
  `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard

### Round 2 — `high` (parallel; after Round 1)
- **Agent 4 — Workstream D: probe runner** — IMPL-3 — files: `tools/probe_runner.py`,
  `tests/test_probe_runner.py` — complexity: M — reasoning: high
- **Agent 5 — Workstream E: prototype renderer** — IMPL-5 — files:
  `design-prototype/tools/render.js`, its Node tests — complexity: M — reasoning: high
- **Agent 6 — Workstream F: prototype comment runtime** — IMPL-6 — files:
  `design-prototype/templates/proto-comments.js`, its tests — complexity: M — reasoning: high

### Round 3 (sequential) — Integration
- Re-measure the context budget if any mandatory-path file moved (`IMPL-8` deletes two references
  that are symlinked everywhere but cited nowhere, so the mandatory path should be unchanged —
  measure rather than assume), run the full documented gate list with the report staged, and execute
  every specified revert probe.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 3 | 7 | M | standard | none |
| 2 | 3 | 3 | M | high | Round 1 |
| 3 | 1 sequential | integration | S | standard | Round 2 |

## Handoff
- Source: `docs/audits/operator-findings-20260805-0802.md`
- Scope: `docs/audits/code-review-report-v11.md#CR-06`, `docs/audits/code-review-report-v11.md#CR-08`, `docs/audits/code-review-report-v11.md#CR-10`, `docs/audits/code-review-report-v11.md#CR-17`, `docs/audits/code-review-report-v11.md#CR-19`, `docs/audits/code-review-report-v11.md#CR-22`, `docs/audits/code-review-report-v11.md#CR-24`, `docs/audits/code-review-report-v11.md#CR-28`, `docs/audits/code-review-report-v11.md#CR-29`, `docs/audits/code-review-report-v11.md#CR-65`, `docs/audits/code-review-report-v11.md#CR-68`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-02`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-05`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md`
