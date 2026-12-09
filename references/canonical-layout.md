# Canonical source layout

Read this file only when a step that cites it applies. That step keeps its subject and finding prefix; this file owns the layout rule, its reading, and the recording of departures.

## The rule

At the reviewed commit, identify the stack from its dependency manifests. Read the structure guidance published by the stack's maintainer. Record the page URL, access date, and its own version or last-updated line; quote the recommended organization and compare at the granularity the guidance uses: a directory tree, layers, or build modules. Reviews have web access. If the page cannot be read, record the exact span `web-doc-unavailable` with its URL and the reason, then judge the layout against the repository's documented conventions, the census and the four structural questions, still without memory or secondary summaries, instead of aborting.

A departure named with a reason is not a finding when that reason is present in the repository's documented conventions or, for a card, in its Context. Those are the existing convention-fit inputs. Describing the current layout is not a reason; the layout must follow what is declared.

When the maintainer recommends no organization, or specifies only file conventions read by its framework, use the repository's declared structure as the rule. If none is declared, the missing declaration is the departure.

## Reading

At the reviewed commit, use `git ls-files` to census each top-level source directory, recording its tracked-file count and the role the rule assigns it.

Pipe `git ls-files` paths through `tools/layout_census.py` to list role directories with fifteen or more direct files and no subdirectory (OP-05, replacing D5-A's twenty), or several name keys with at least three files each that together cover at least half the files; the latter uses the `references/worker-execution-protocol.md` `### Step 3` count, while its role words are the tool's role words. For each listed directory, judge its organization against the maintainer's rule; if that gives no organization, use the declared structure, or record the missing declaration in its finding (C-06).

The census also lists a `catch-all`: a leaf `core`, `utils`, `common`, `shared`, `helpers`, `misc` or `lib` directory with ten or more direct files, the threshold `tools/layout_census.py` holds as `CATCH_ALL_TRIGGER_FILES`. `tools/review_facts.py` adds two more path readings: `naming_smells` lists process-artifact file names (`CR*`, `*V3*`, `Phase*`, `Fix*`, `Regression*`) in production and test trees, and `layer_imports` lists UI-in-core imports, a presentation framework imported across the layer direction. Treat each listed path as a departure to judge by the rule above.

From paths alone, answer four questions: where presentation code lives; where data code lives; where code shared across features lives versus code for one feature; and where code for one build variant lives. Directories with the same role side by side form one answer. A question has no single answer if no directory answers it or if the relevant files sit among directories assigned another role.

Where the rule gives a dependency direction between layers, count imports that run against it.

For a subject that adds a file or directory, record where the rule places that role and where the subject put it. If the host already keeps that role in one place, use that place (G-316). When the tool lists that place by either trigger with the new file included, the writer keeps the card's path, moves nothing and records the tool's line for that directory under `## Deviations from plan` (`references/worker-execution-protocol.md`).

## Recording

For each unrecorded departure kind, write one finding of the citing skill. List the affected directories and their file counts, and cite the maintainer's page URL and access date. The finding is medium when any of the four questions has no single answer, when it is systemic flat-directory sprawl the census lists (a `size`, `keys` or `catch-all` trigger), or when it is module-wide naming inconsistency, and low otherwise (G-314, OP-05). For a listed directory, propose one subdirectory per name key the tool lists and a grouping by judgment for its unkeyed files; record the latter as judgment. Its expected effect reads the census or the import count.
