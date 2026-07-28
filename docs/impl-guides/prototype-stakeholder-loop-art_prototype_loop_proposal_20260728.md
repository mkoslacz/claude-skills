# What to build

- **Artifact:** `art_prototype_loop_proposal_20260728`
- **Run:** `run_prototype_loop_proposal_20260728` (`run_type: proposal`)
- **Stated:** 2026-07-28
- **Toolkit version:** 1.23.0

This document is what the operator asked for, written down. It is not a review:
no areas, no severities, no findings table, no audit. It exists because a case
must trace to immutable bytes bound to an exact tree — `ingest-proposal` hashes
these bytes against a verified snapshot before opening anything.

Both wanted things are additions to the **`design-prototype` skill** in this
repository. That was stated ("do dodania do skilla prototypu"), so the skill
ships them as drop-in material the way it already ships the settings panel — not
as a change to any one prototype repository.

---

## Stakeholders can comment on the published static prototype, and the agent can answer and resolve those comments

**Outcome:** Stakeholders can leave comments on the published static prototype,
signed in with Google and pinned to a place in the view, and the agent can dump
every comment, answer it and resolve it.

Constraints the operator gave:

- It has to work on **static GitHub Pages** — the prototype has no build step and
  no server of its own.
- **Google sign-in.**
- A comment can be **pinned to a place in the view**.
- A comment can be **resolved**.
- Every comment can be **dumped into one file** — with its author and where in
  the view it was attached — for an LLM to read and improve the prototype from;
  and once the LLM has made the change, it **resolves the comment and replies to
  it itself**.

Assumptions this plan runs under, because the operator did not state them:

- **Which service provides Google sign-in and stores the comments** is not fixed
  by the request. The plan picks one default and keeps it behind a small adapter
  so it can be swapped.
- **The comment layer is opt-in per prototype**, like `templates/proto-tools.js`
  is today: a prototype with no comment configuration keeps working, including
  from `file://`.

## The prototype's debug menu shows a browsable changelog of versions

**Outcome:** The prototype's debug menu shows a browsable changelog of versions:
what changed, when, and the commit that changed it.

Constraints the operator gave:

- It is browsed **in the debug menu** — the floating prototype settings panel,
  which is the one place demo scaffolding is allowed to live.
- Each entry carries **what changed**, its **date**, and the **commit** that
  changed it.

Assumptions this plan runs under, because the operator did not state them:

- **A "version" is a commit**, grouped under a workshop round when the
  repository carries a round tag. The skill's workshop mode already defines one
  round as one deploy, so that is the unit a reviewer recognises.
- **The changelog is generated from git history** into a file the static page
  reads, because a static page cannot query git at view time.
