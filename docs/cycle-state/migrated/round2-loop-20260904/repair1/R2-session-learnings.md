# R2-session-learnings — dirty-card repair, round 2

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- Verification consumed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- Base: `51ef0356816d40529305eb813971adf33ca52c94` (fast-forwarded, protocol digest matched)
- Result commit: `a9abc3b39aabaa2c0ab1a684f72cf547b40bbb0e` (`git cat-file -e` ok; `git status --porcelain` empty)
- Files touched: `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py`

---

## IMPL-12 — Add a launch-rung lens to the retrospection skill and pin its template row

Verification measured `partial`, 3 of 6. DoD 4, 5, 6 were met and are untouched. Three bullets
were unmet; **one is repaired, two are not repairable on this card** and are reported as such
rather than as complete.

### Bullet 2 — REPAIRED

> The section heading still begins with the exact bytes `## The five lenses`, and the reading
> runs without raising.

**What was unmet.** `session-learnings/SKILL.md:66` read `## The eight lenses and the holistic
pass`. Commit `09cab31` (`feat: session-learnings holistic pass [OPERATOR-E]`, an out-of-scope
commit 82 commits after the card's own `7647e8b`) dropped the prefix, and in the same commit
rewrote the assertion that pinned the heading, so nothing turned red. Measured at my base
`51ef035`, the card's own `Read how` still raised:

```
ValueError: substring not found   (t.index('## The five lenses'))
```

**What I changed.**

1. `session-learnings/SKILL.md:66` — heading is now
   `## The five lenses, now eight lenses, and the holistic pass`. The frozen prefix is back at
   the front as provenance; the heading's *last* count word is the current total. This is
   exactly what the card's What-to-do step 2 mandates ("Extend the heading after that prefix").
2. `tests/test_session_learnings_invocation_contract.py` —
   - `PINNED_LENS_SECTION_HEADING` updated; the literal at the eighth-lens test now reads that
     constant rather than a second copy of the string.
   - `PUBLISHED_READER_HEADING_PREFIX = "## The five lenses"` added, with the four immutable
     published readers that index on it named in the comment: `operator-findings-20260901-0751`
     `#OP-04` (this card's own) and `#OP-06`, plus `operator-findings-20260830-1244` `#OP-15`
     and its `R11`.
   - **New assertion** `test_the_lens_heading_keeps_the_prefix_published_readers_slice_on`:
     asserts the heading starts with those bytes, then performs the published literal slice
     itself and cross-checks its lens count against the re-anchored reader, plus
     `launch_rung_vocabulary > 0`. `PINNED_LENS_SECTION_HEADING` alone could not hold this —
     it pins the *whole* heading, so it reddens on any rewording and goes green again the
     moment someone edits the constant, which is precisely what `09cab31` did. The prefix half
     may never be edited away.
   - `test_lens_heading_count_matches_the_numbered_lenses` now reads the heading's **last**
     `(\w+) lenses` phrase, because its first one is now the frozen provenance prefix. Without
     this the heading would have to lie about its own count to keep the prefix.

**Reading after the change** (card's `Read how`, verbatim, exit 0):

```
{'lenses': 8, 'launch_rung_vocabulary': 15}
```

The three sibling published readers that slice on the same prefix also return again; the
`OP-15`/`R11` reader now prints
`{'count': 8, 'names': [...8 names...], 'committed_invocation_lens': True}`.

### Bullets 1 and 3 — NOT REPAIRABLE ON THIS CARD

> 1. The reading returns `launch_rung_vocabulary` greater than `0` and `lenses` equal to `7`.
> 3. All four lens counts agree at seven.

The `launch_rung_vocabulary > 0` half of bullet 1 and the "runs without raising" half are now
met (15, exit 0). **`lenses == 7` is unreachable without deleting a lens another card
delivered.** The card was written against a 6-lens base and planned 6 → 7; by the time it ran,
`af0e25c` (`feat: add declared test scope lens [IMPL-4]`) had already landed lens 7, so the
card's own lens made **8**. The verification measured this and says so: "bullet 1's
`lenses == 7` was already unreachable when the worker started". Reaching 7 means removing lens
7 (`Declared test scope`, IMPL-4) or lens 8 (`Launch rung`, this card) — destroying delivered
work to satisfy a stale literal. I did not.

Bullet 3 is the same number in four more places. The four counts **do agree** — the numbered
list, the `## Lens results` template table, the retain-all instruction and the `## Empty lenses`
rule all read eight — and the heading is now a fifth place stating the same total. The
internal-consistency property the bullet is about holds; the literal `seven` does not and
cannot. This is a defect of the card's recorded number, not of the implementation.

### Mutations applied and the MEASURED reddened set

Route: managed probe worktree —
`python3 references/scratch_workspace.py run-probes --owner worker:r2-session-learnings
--ref a9abc3b39aabaa2c0ab1a684f72cf547b40bbb0e --spec r2-probe-specs/impl-12.json
--max-live-owners 2 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 900`,
exit **0**. Command under every probe:
`python3 -m unittest tests.test_session_learnings_invocation_contract`.

Admission: `admitted: true`, estimate `logical_bytes 28,976,367` / `allocated_bytes 32,108,544`,
managed logical 0 → 29,025,721 B, free 26,622,013,440 → 26,590,244,864 B, live owners
`[]` → `[worker:r2-session-learnings]`, no refusal.
Economics: `G=3, C=1, S=3, F=0`, 1 baseline measured + 2 inherited, 4 command actions against a
6-action all-singleton run.

| Probe | Mutation on `session-learnings/SKILL.md` (old → new) | Predicted | **Measured reddened set** | Verdict | Restored |
|---|---|---|---|---|---|
| R2-12A | `## The five lenses, now eight lenses, and the holistic pass` → `## The eight lenses and the holistic pass` (**exactly commit `09cab31`'s rename**) | `test_the_lens_heading_keeps_the_prefix_published_readers_slice_on`, `test_the_located_lens_heading_is_the_pinned_one`, `test_source_reading_exposes_eighth_lens_and_heading` | **same three** | `match` | `restore_verified: true` |
| R2-12B | `… now eight lenses …` → `… now seven lenses …` | `test_lens_heading_count_matches_the_numbered_lenses`, `test_the_located_lens_heading_is_the_pinned_one`, `test_source_reading_exposes_eighth_lens_and_heading` | **same three** | `match` | `restore_verified: true` |
| R2-12C | `## The five lenses, now eight lenses, and the holistic pass` → `## The five lenses and the holistic pass` (prefix kept, total word gone) | `test_lens_heading_count_matches_the_numbered_lenses`, `test_the_located_lens_heading_is_the_pinned_one`, `test_source_reading_exposes_eighth_lens_and_heading` | **same three** | `match` | `restore_verified: true` |

R2-12A is the one that matters: it replays the exact rename that made this card `partial`, and
the **new** assertion is in the measured reddened set. The assertion is alive, not narrower-dead.
R2-12B and R2-12C are the pair that keeps the rewritten count reader honest — B proves it still
catches a wrong total, C proves it does not simply ignore the count when only the frozen prefix
remains (five ≠ eight numbered lenses → red). No mutation left every test green.

**Restore proof.** `restorations_verified: 3` and `restore_verified: true` on every probe;
`reset_count: 1`; owner closeout `clean: true, lease_absent: true, path_absent: true,
registration_absent: true, proof_error: null`. The mutations ran in the managed child, never in
source: `git status --porcelain` is empty at `a9abc3b`, and `session-learnings/SKILL.md:66`
reads the committed heading. The wave-global `scratch_workspace.py audit --assert-clean` is
deliberately **not** run here — protocol step 4 item 12 reserves it for the integrator after
every peer has joined, and sibling workers in this wave may still be live.

### Gates run (each once, own exit status)

| Command | Exit |
|---|---|
| `python3 -m unittest tests.test_session_learnings_invocation_contract` | 0 — Ran 18 tests, OK |
| `python3 -m unittest tests.test_learning_report_guard` | 0 — Ran 23 tests, OK |
| `python3 -m unittest tests.test_skill_payload_budget` | 0 — Ran 20 tests, OK |
| `python3 -m unittest tests.test_skill_behaviour` | 0 — Ran 261 tests, OK |
| `python3 references/finding_guard.py check --root . --base HEAD` | 0 — 959 findings, 921 cards, 145 open, 0 changed since base |
| `python3 -m ruff format --check .` | 0 — 192 files already formatted |
| `python3 -m ruff check .` | 0 |
| `python3 -m mypy` | 0 — 17 source files |

`tests.test_skill_payload_budget` and `tests.test_skill_behaviour` are outside the card's named
file set but are reached by a `SKILL.md` byte change, which step 4 item 6 permits inside one
pass. `session-learnings/SKILL.md` is 18,731 B, far under the 33,000 B target.
`tools/concurrent_test_run.py` and the coverage floors were not run, per the round's rules.

### Deviations from plan

- **`lenses == 7` and "agree at seven" are reported unmet, not closed.** Reason above: the
  literal is stale against a base that had already grown a lens, and the only way to reach it
  destroys `IMPL-4`'s lens or this card's own.
- **`test_lens_heading_count_matches_the_numbered_lenses` was edited** though it is not one of
  the two assertions the card's What-to-do step 5 names — it was added later by `09cab31` and
  is a fifth place that counts lenses. Restoring the prefix without it would have forced the
  heading to declare `five` against eight numbered lenses. This is the card's own step 3 rule
  ("the places that count lenses must move together") applied to a place that did not exist
  when the card was written.
