# Pragmatic Review — 9 Areas of "does this deserve to exist"

Shared reference for `pragmatic-review`. `extended-code-review` cites it conditionally, so its
bytes stay off that skill's mandatory path.

Every other review lens in this toolkit asks whether a thing is *well made*. This one asks whether
it should be there at all. The two questions have opposite failure modes, which is why they are not
one checklist: a quality lens that finds nothing wrong with a module has said nothing about whether
the module earns its keep, and the canonical 24-area checklist never names removal as a remedy.

For each area: rate ✅ earns its keep | ⚠️ overpriced | ❌ propose removal. Give location
(`file:line` or exact path) and the concrete subtraction.

## The admission gate — read before writing any finding

A removal proposal is admissible only when all three of these are on the row. A finding that cannot
name what the thing costs and what removing it would break is not a finding; drop it.

1. **Price.** What it costs, measured, not asserted — bytes, lines, runtime, invocation cost,
   maintenance surface, a gate it slows. Name the command that produced the number.
2. **Breakage.** What stops being true if it goes. Name the caller, reader, gate, or guarantee. "I
   found no caller" is a price reading, not a breakage assessment — say how you looked.
3. **Recorded justification.** Read it first. Search the repository's own memory — commit messages,
   `CLAUDE.md`, review reports, guides — for the failure this thing was built against. Quote what
   you found, or state that you searched and found nothing, and where.

## Three refusals

- **A recorded measured failure is evidence, not a veto.** Quote it and name the test that would
  catch its return; that test stays. Where none exists, the proposal begins with writing it — the
  one addition this lens asks for — and the row is a `⚠️` with the number attached, never a `❌`.
- **A deletion that breaks an immutable artifact reference is refused outright.** Committed reports,
  guides, and verification reports are immutable and their refs must keep resolving. Immutability is
  not negotiable and no saving is worth breaking it.
- **This lens never recommends addition.** "Add a test", "extract an abstraction", "document this"
  are out of scope by construction — other skills own them. The one exception is the test that the
  first refusal asks for. A run that produces only additive
  recommendations has found nothing and says so.

## Areas

### 1. Earned keep — is anything reaching this
- Reachability: is there a live caller, reader, importer, route, or gate that consumes it
- A module, flag, or option kept alive only by its own tests
- A capability shipped for a use case that never arrived — check whether it was ever exercised
- Generated or vendored material that no longer has a generator or a consumer
- **Removal shape:** delete the unit and its exclusive dependents in one change

### 2. Proportionality — effort against value
- Is the machinery larger than the problem: a framework where a function would do
- A configurable surface whose options are all set to the same value everywhere
- An abstraction with exactly one implementation and no second one in sight
- A cost that grew silently: something cheap when written and expensive to keep
- **Removal shape:** collapse to the single shape actually in use; delete the seam

### 3. Self-referential machinery — is the repository circling itself
- Tooling whose only subject is the repository's own tooling, several layers deep
- A guard guarding a guard, where the outer one has never fired
- Process artifacts that exist to satisfy other process artifacts and reach no product
- Meta-documentation restating what an executable check already enforces
- **Removal shape:** cut the layer whose failure changes nothing observable downstream

### 4. Tests that test other tests
- A test asserting a fixture, a helper, or another test's scaffolding rather than product behaviour
- A test asserting the framework, the standard library, or the language
- Duplicate coverage: several tests that fail together for one cause and never separately
- A snapshot nobody reads, regenerated whenever it breaks
- **Removal shape:** delete the duplicate; keep the one that fails for its own reason

### 5. Edge cases that do not occur
- A branch guarding an input the type system, the caller, or the deployment already excludes
- Compatibility paths for a version, platform, or runtime nothing targets any more
- Defensive code for a state no code path can construct — show the paths
- A configuration knob whose off-value nothing has ever set
- **Removal shape:** delete the branch and let the constructor of the state prove it cannot happen

### 6. Two mechanisms, one job
- Parallel implementations of one behaviour, one of them the intended path
- A shim, adapter, or compatibility wrapper whose other side is gone
- A second source of truth kept in sync by hand
- A value, helper or mechanism restated beside existing code or a declared dependency that does the job;
  when checks 2 and 3 of `references/convention-fit.md` find one, the existing one is the survivor
- **Removal shape:** name the survivor, migrate the callsites, delete the loser — in that order

### 7. Documents and artifacts nobody reads
- Documentation with no reader: superseded guides, stale runbooks, duplicated policy
- A generated report that no decision has ever consumed
- A comment that restates the line under it
- **Removal shape:** delete, or fold the one live sentence into the thing it describes

### 8. Cost carried on every run
- Bytes, dependencies, or startup work paid unconditionally for a conditional benefit
- A mandatory read that only some runs need — a conditional citation is often the whole fix
- A gate that runs everywhere and can only fail in one place
- **Removal shape:** make the cost conditional before proposing deletion; conditioning is the
  cheaper subtraction and it is still subtraction

### 9. Ratios worth reading, never worth demanding
- Test lines against non-test lines; guard code against guarded code; docs against code
- A ratio is evidence about *this* repository, not a target. A skewed ratio is a place to look,
  never a finding on its own, and never a reason to ask for more of the smaller side — that would
  be an addition, which this lens does not make.
