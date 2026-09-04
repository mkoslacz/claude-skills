*plumbrule v12.0.1*

# Failure register — review-cycle delivery 20260904-2130

**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**What belongs here:** a guard failure observed reaching the loop — a check that passed while the
property it names did not hold. Each entry names the guard, the property it was meant to hold, the
reading that showed it silent, and the artifact or commit it was observed against.
**Record rules:** append-only; written at the moment of observation; complete or not written; empty
is a normal outcome, never a missing artifact. **Read back by the loop: no** — this is data only,
read by `session-learnings`' classification lens and by nothing that decides anything here.

| # | Guard | Property it was meant to hold | The reading that showed it silent | Observed against |
|---|---|---|---|---|
