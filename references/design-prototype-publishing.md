# design-prototype — how a published prototype gets its deployment

On-demand companion to `design-prototype/SKILL.md`. It is needed by exactly one
job: moving a prototype that is **already published** from the older
branch-served template to the workflow that publishes. A prototype being
published for the first time follows PHASE 9 and needs nothing here — copy the
current `templates/prototype-refresh.yml`, set the Pages source to GitHub
Actions, and the architecture below is what you get.

---

## What changed, and why the old one published twice

The older `templates/prototype-refresh.yml` regenerated the derived artifacts —
`changelog.json`, `usecases.built.json`, `docs/usecases*`, `preview-*.png` and
the `.fig` — and then **committed and pushed them into the branch it was
triggered from**, holding `contents: write` to do it. With Pages served from
that same branch, one human push produced two publications: GitHub's own
`pages-build-deployment` for the human commit, then a second one for the bot
commit.

Its three guards — `paths-ignore` on the trigger, `[skip ci]` in the bot commit
message, and `concurrency` — were guards against **the refresh workflow
re-triggering itself**, and its own comment said so. None of them touched the
Pages build: with a branch source the publication is GitHub's built-in builder,
not an Actions workflow the prototype authors, so a `[skip ci]` token cannot
suppress it and `paths-ignore` on another workflow's trigger is irrelevant to
it. A workflow that publishes by writing to the published branch cannot
deduplicate its own deployment, whatever guards it carries.

The current template stops writing to the branch at all: it regenerates,
assembles a package from an explicit include list, uploads it, and deploys it —
one process, one trigger, one publication, with `contents: read`.

---

## The migration, in order

1. **Replace the workflow file.** Overwrite
   `.github/workflows/prototype-refresh.yml` with the current
   `templates/prototype-refresh.yml`. Keep the trigger's branch name if the
   prototype publishes from something other than `main`.
2. **Change the Pages source.** Settings → Pages → Source: **GitHub Actions**.
   This is a repository setting: **no file in the prototype can carry it**, so it
   cannot travel with the workflow and cannot be reviewed in a diff. It is the
   step that actually moves the publication, and step 1 without it is the silent
   no-op described below.
3. **Decide what happens to the artifacts the bot used to commit.** They are
   regenerated inside the publishing job now, so the committed copies are only
   history. Either delete them in one commit, or leave them and know they will
   drift from what the site serves. Whichever you choose, say which in the
   README — a committed `changelog.json` that no longer matches the published one
   is the kind of thing a reviewer finds first.
4. **Confirm the first run.** Push a screen change and watch the Actions tab:
   exactly one workflow run, no bot commit on the branch, and the deployment URL
   reported by the deploy job. The `.fig` is now published inside the site rather
   than fetched from the branch, so update any link that pointed at a raw Git URL
   for it.

---

## The symptom when step 2 is skipped

Everything looks correct and nothing changes. The workflow runs green, the
deploy job reports a deployment, and the published site keeps serving whatever
the branch last contained — because a branch source serves the branch and
ignores the uploaded package entirely. Worse, the branch stops moving: the bot
push that used to refresh it is gone, so the derived artifacts on the served
site freeze at the last commit the old workflow made.

Read as a deploy that broke, this sends people into the workflow file, which is
the one part that is working. The check is one click: Settings → Pages, and the
source must read GitHub Actions, not a branch.
