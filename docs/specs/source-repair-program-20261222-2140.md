# Source-repair program: packages P1, P2, P3 and lane Q

**Written:** 2026-12-22 21:40 CET by the coordinating session (tmux `plumbrule-review`), from its load review of the same evening.
**Toolkit read:** `0478d772` (16.13.7).

## Operator decisions

Source: the operator, typed in tmux `plumbrule-review` on 2026-12-22.

- On small fixes in their own session: "ad 1 zgodnie z rekomendacją" — a short brief and the inline-repair procedure, no full specification.
- On scope, order and the 16.13.8 release, verbatim: "przekaz wydanie, akceptuje zakres i kolejnosc, uruchamiaj kolejne review cycle na te pakiety 1,2,3 i ten tor rownolegly jak uwazasz - w osobnych sesjach review cycle tmuxem. monitoruj je aby po zakonczeniu cyklu danego pakietu sprawdzic czy ok i uruchomic kolejny pakiet."

The accepted scope is topics 1–18 below, with these common rules:

1. No new features until P3 ends. Blocking consumer hotfixes and the running native-writer-resume delivery (16.13.8) are exempt.
2. P2 and P3 each end with fewer code statements in `tools/*.py` + `references/*.py` than they started with (AST statement count, not lines), and add no exemption list.
3. Before each release, the committed histories of the consumer repositories are replayed on copies, before and after. Every changed verdict is explained.
4. Weakening a protection against losing or rewriting committed review data always needs the operator's own answer.
5. Each root repair names the symptom patches it makes redundant and deletes them in the same package.

## Order

| Step | Starts when | Releases |
|---|---|---|
| native-writer-resume | already running | 16.13.8, by its own session |
| P1 | now; waves touching `tools/wave_driver.py` wait for 16.13.8 to be merged in | next free patch number |
| Q | after 16.13.8 is released | next free patch number |
| P2 | after P1 is released and the coordinator has checked it | next free patch number |
| P3 | after P2 is released and the coordinator has checked it | next free patch number |

At most two toolkit delivery cycles run at once. Releases go one at a time. A blocking hotfix goes first; the packages merge it in.

## P1 — unblock, and new repair rules

| # | Topic | Required result | Evidence |
|---|---|---|---|
| 1 | Guardian role | The guardian only takes in, commissions and answers. Every admitted fix, inline-sized ones included, runs in its own tmux session: small ones from a short brief under `references/inline-repair.md`, larger ones as a full `review-cycle` | `references/guardian-mode.md` §8 lets inline fixes run in the guardian; it did v176, v177 and v178 itself, with full suites and releases, and one session peaked near 479k tokens |
| 2 | Releases | The delivering session releases its own fix. Releases are serialized | B-21 was ready at 09:54 on 2026-12-22 and waited about two hours because the guardian that owned the release had died |
| 3 | Requests | A request belongs to the toolkit root, not to one guardian process. A new guardian inherits open ones. An interim answer does not use up the final reply | `_exchange` in `tools/guardian_host.py`; request `ba68ec066e395c62` was never answered; v177 and v178 had to be re-sent after the restart |
| 4 | Recovery | A `plumbrule-guardian` pane restored without its marker and running only a shell is replaceable by `start`, with no forged identity. A guardian is not made deaf by its own working directory | `guardian collision` (`guardian_host.py:343`), `caller working directory mismatch` (`:161`) from 17:43 to 18:14 on 2026-12-22; Homebrew's `claude.exe` process name was refused |
| 5 | Repair rules | See "Repair rules" below. They replace text in `toolkit-repair` steps 3, 4 and 6; they are not added on top | v177's sweep looked for the literal `"-->"` and missed `HTML_COMMENT_SPAN` in `tools/round_close.py`; v178 is declared `singular` while its own `Prior fix:` names v53 with relation `c` |
| 6 | Repository gate declaration | The target repository declares its gate command, lock class and time limit in a committed file; `close-round`, `gate-run` and the inline targeted gate read it. Undeclared stays `heavy`. A gate past its limit ends and releases its slots | `gate-run` defaults to `heavy` (`tools/round_evidence.py:7446`) and `close-round` passes no class, so 37 of 38 observed holders took 6 of 6 slots. The abdiag and cpto_playbook gates measured about 1 core of 18. No time limit was found on the gate process |
| 7 | Small findings | The inline route runs the declared command of topic 6, so it works where tests are not `unittest` | abdiag v0.35 checked the inline route and could not use it: `scripts/test_readout.py` is a plain script. One `Inline-repair:` trailer in seven consumer repositories, 52 in the toolkit |
| 8 | `Read how` reader | A leading `NAME=value` assignment does not turn a command into a "manual" reading, so undeclared proxies are refused when the source is written | `read_how_command` in `tools/report_preflight.py`. All 35 cells of eight abdiag sources start with `PATH="…" python3`; with the prefix removed in memory the existing reader catches 21 of the 25 cells later refused as EFF-01, at least one in each of the seven cycles |

Prefer one existing committed declaration file for topic 6 over a new one (`references/gate-depth.md`, `.plumbrule/full-gate-boundary.json`).

### Repair rules (topic 5)

- **Two lanes.** *Unblock*: a small patch may ship, marked as temporary, with an open root finding. *Source*: a separate session removes the cause and that patch together.
- **The second failure of a class opens the source lane.** Until the cause is gone, no feature lands in that area.
- **Four questions replace the text-pattern census:** Which fact did the toolkit decide wrongly, and who else decides it on their own? Is the check needed, and what does it protect? What does this repair delete? Which other lawful input breaks next?
- **A fresh agent diagnoses.** It gets the symptom and the evidence, never the proposed patch.
- **The regression test states the invariant,** not only the reported case.
- **One new check only:** a finding whose `Prior fix:` relation is `a`, `b` or `c` may not be declared `singular`.
- A single, first-time defect still gets a simple fix.

## P2 — repair at the source

| # | Topic | Required result |
|---|---|---|
| 9 | One Markdown reader | One owner answers what is visible text, a comment, a fence, a section, a field and a table row. Private copies are deleted. `tools/round_close.py` `_unfenced` still loses `**Goal doc:**` between a quoted `<!--` and `-->` (reproduced at `0478d772`) |
| 10 | History is not re-judged | A report's format is checked once, when it is committed. Afterwards only immutability, reference resolution and loss are checked. The branches that tolerate old formats go |
| 11 | Inventory of accumulated patches | Every tolerance branch, allowlist and exemption gets a cause and one decision: delete now, delete in P3, or keep with its reason. A name search finds 163 candidate conditions; that is an upper bound, and some protect data |

## P3 — fewer refusals, less code

| # | Topic | Required result |
|---|---|---|
| 12 | Refusals | Only the five `HardInvariant` categories of `tools/refusal_route.py` stop a consumer; the rest warn. Start with refusals that stopped consumers (v150–v178). `advisory_warning` has no production caller today |
| 13 | Exception lists | The outcome allowlist widened by v178 and the hand-added model floor pairs in `tools/terminal_owner.py` go |
| 14 | Context budgets | A plain ceiling replaces re-recorded figures and their provenance history |
| 15 | Size | Tests (about 310,000 lines) and `CLAUDE.md` (88 KB) shrink. Tests that only pin wording go; release history stays in `CHANGELOG.md` |

## Q — quality in consumer repositories

| # | Topic | Required result |
|---|---|---|
| 16 | Code review | A written severity scale (harm × reachability today, an example per level); a nested-lock check in area 14; the project's full gate with its exit status or "not run"; sweeps over the whole repository; for agentic targets a total agent or spend ceiling and a skill-activation test |
| 17 | Cards and verification | A card names the cause, the owner of the logic and what it deletes. The verifier looks for the same defect outside the card's files |
| 18 | No toolkit traces | Card and finding IDs do not enter product code or tests; test names describe behaviour |

Evidence for Q: 238 findings in six repositories on 2026-12-22, 36 sampled, none false. Missed: a self-deadlock in agentic-book-parser's `batch_runner.py` (fixed in `eb04149` 41 minutes after the report) and an already red full gate in book-library. abdiag tests hold 1,366 lines with card IDs.

## Measure first, no decision yet

- Whether tests that writers and verifiers run outside the queue slow the gates.
- How a clean-clone gate should get data that Git ignores (book-library needed seven close attempts).
- Whether `tools/review_perf_facts.py` helps code reviews.
