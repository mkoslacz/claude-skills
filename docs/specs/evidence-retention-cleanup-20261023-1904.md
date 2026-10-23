# Specification — evidence retention and cleanup

**Toolkit version:** 16.6.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9a6175df459c0dc58b195194b933c564a3ddb233`; the evidence root `~/.local/share/plumbrule/delivery-evidence`
**Input:** Mateusz, 2026-10-23, verbatim: "Dodaj jeszcze do tego cyklu dodanie obsługi czyszczenia dowodow katalog: ~/.local/share/plumbrule/delivery-evidence miało już 36gb" (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/PROMPT.md` lines 13–14); the coordinator's agreed shape in the same file (`## First steps`, item 2); standing instructions "nie pytaj tylko działaj", "Bez efektu produkcyjnego nie ma zmiany", "czysto, szybko, oszczednie i jakosciowo"; the deleting session's record `/Users/botmateusz/workspaces/discinventoryz/artifacts/cleanup-20261023-plumbrule/`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/asystent-beta-path-20261023/STATE.md`; `docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md` (G-68)
**Status:** draft — not a lifecycle artifact; promoted once, at 19:08, to `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md` (P1–P3 unanswered and not promoted)

## Asked for

The operator asked for cleanup handling for the evidence root, which had reached 36 GB. The only
cleanup available on 2026-10-23 was deleting the whole root, and that destroyed active evidence. The
coordinator's agreed shape: a toolkit-owned cleanup command, safe by default, that lists each run's
size and status. It knows what a run still needs: an active or unverified round, retained evidence
that committed artifacts cite, frozen repro clones, and anything a `STATE.md` or RESUME log marks
active. It prunes the rest only on an explicit apply, and it records what it removed.

This is judged as the smallest mechanism that prevents another wholesale wipe and still gives back
the space. It is one new small tool, `tools/evidence_retention.py`, with two subcommands. It keeps
no registry and no state store. It reads only what already exists: the run directories, their
`STATE.md`/`RESUME*.md` files, Git's own worktree and object metadata, the citing repositories'
files, and the host's open-file table.

1. **Listing.** `python3 tools/evidence_retention.py list [--root DIR] [--repo REPO]...` prints one
   JSON document with one entry per run directory of the root, giving its logical bytes, its
   `keep`/`prunable` status and reasons, and the checkouts that may be removed inside it. It writes
   nothing. *Accepted when:* on a 13-run fixture root, every run is named, each run's `bytes`
   equals the logical bytes of its regular files (symlinks are never followed), every status agrees
   with its reasons, and no file below the root changes.
2. **Retention rules.** The default is "keep unless proven prunable". A run is kept for
   `active-state`, `not-closed`, `open-handle`, `cited` or `unregenerable-checkout`; the exact
   definitions are in the report's OP-02. A closed, idle run can still give back its regenerable Git
   checkouts unless a citation names one. *Accepted when:* each of the 13 fixture arms reads its
   stated status, reasons and prunable checkouts.
3. **Apply and removal record.**
   - `prune` without `--apply` changes nothing.
   - `prune --apply` removes exactly the prunable units. It removes each worktree through its own
     repository, so no registration is left behind, and leaves every other byte unchanged.
   - It writes one `removal-<UTC stamp>.json` record listing each removed run and checkout, with
     bytes and, for a checkout, its head commit and source repository.

   *Accepted when:* the fixture reads `dry-run=unchanged; apply: exit=0 removed=4/4
   kept-unchanged=True locked-kept=True registrations-left=0 record=ok`.

## Proposed (not asked for)

1. **P1 — the Review Cycle closes its own evidence run.**
   - *What:* `review-cycle`'s termination step appends `Evidence status: closed` to the cycle's
     evidence-run state file.
   - *Why:* a finished cycle becomes reclaimable without a hand edit.
   - *Cost:* it grows a mandatory-path skill file, so its context figures have to be re-recorded. It
     also binds the toolkit to the orchestrators' evidence-root convention, which no toolkit file
     names today.
   - **accept / drop / defer** — unanswered.
2. **P2 — a pointer file at the evidence root.**
   - *What:* a pointer file at the root names the command and warns against deleting the whole
     root.
   - *Why:* it reaches a session outside the toolkit, such as the Codex session that deleted the
     root.
   - *Cost:* it is a write outside `list`'s read-only contract and one more file to keep accurate.
     The deleting session had already been told about the active evidence and deleted on an explicit
     order.
   - **accept / drop / defer** — unanswered.
3. **P3 — cover the default wave records root too.**
   - *What:* `--root` also defaults to `~/.local/share/plumbrule/waves`, `wave_driver.py`'s own
     default records root (4.3 GB measured).
   - *Why:* that root grows the same way.
   - *Cost:* its runs carry no state file, so all of them list `not-closed` until they are marked.
     Without a marker, the only gain is the listing.
   - **accept / drop / defer** — unanswered.

## Open questions

Each question below was resolved by taking the recommended option under the standing instruction
"nie pytaj tylko działaj". The coordinator records each one as an operator-decision row.

- **Q1 — How is a run proven finished?**
  - *Recommended and taken:* only by an explicit line that reads exactly `Evidence status: closed` in
    every top-level `STATE.md`/`RESUME*.md` file. A run with neither file is `not-closed` and is
    kept.
  - *Rejected:*
    - Treating a run with no state file as closed. An unmarked round would be pruned with no signal;
      the toolkit's own wave runs never carry a state file.
    - An age threshold. Committed reports cite reading scripts in the deleted root that dated from
      `routing-review-cycle-20261008/readings/` to root 1's same-day `speed-quality-20261015/c17/readings/`.
      Age cannot see a citation.
- **Q2 — Can a cited run give back space?**
  - *Recommended and taken:* yes, in part. A citation keeps the cited run's evidence files. Inside a
    closed, idle run, a Git checkout that is clean, unlocked and fully reachable from its source
    repository can be removed unless a citation names that checkout or a path inside it. The removal
    record keeps its commit and source so it can be re-created.
  - *Why:* 39 of the 78 deleted runs, holding 96.2% of the bytes, were cited by this repository's
    committed artifacts alone. A whole-run-only rule would give back at most 3.8%, and the operator
    would delete wholesale again.
- **Q3 — Which files count as citations?**
  - *Recommended and taken:* every file of each `--repo` repository, at HEAD and in the working tree
    (untracked files included, ignored files excluded), plus the top-level files of every run in the
    root that is not closed.
  - *Why the second part:* that is how a frozen repro clone stays kept when an active cycle names it
    from another run.
  - A citation of the root itself names no run.

## Out of scope

- An event log or index of runs, or any state store beyond the removal record the request names.
- Changing where `wave_driver.py`, `round_close.py` or `codex_wave.py` write their records.
- Pruning anything outside the given root, or following a symlink out of it.
- A time-based retention policy.
- Backups. `tmutil` has no destination configured on this host (G-68); this specification creates
  none.
- Rewriting any committed report whose cited evidence was already lost; G-68 covers root 1's OP-03.
- P1, P2 and P3 until the operator accepts them.
