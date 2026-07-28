# Scoped code review — the pipeline contract surface

- **Producer:** `extended-code-review`
- **Artifact:** `art_pipeline_contract_20260728`
- **Run:** `run_pipeline_contract_review_20260728`
- **Date:** 2026-07-28
- **Toolkit version:** 1.23.0
- **Scope:** areas 2, 12, 15, 18, 20 — narrowed to the pipeline-contract surface that the observations below exercise: `lineage/cli.py`, `lineage/ingress.py`, `lineage/schema.py`, `lineage/resolver.py`, `references/lineage-v4.md`, `references/version-display.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`. This is a **scoped** review with a narrowed area list, not a lighter kind of evidence.

## Why this review exists

Seven of the nine rows below were **observed by executing the toolkit**, not by reading it.
Rows 1–7 were collected in `docs/audits/pipeline-defects-20260728.md`: rows 1–4 from a
`/start-impl` session in `github.com/mkoslacz/discinventoryz` (guide `guide-v4-04`, three
attempts, two rounds, two integrations), rows 5–7 from `ingest-proposal` runs on a clean test
repository. That document is **not registered, has no `artifact_id`, and opened no case** — it
is not anybody's evidence. It could not be: the session that wrote it was neither a review, a
verification, nor an implementation *of this repository*, so it had no artifact type it was
entitled to claim.

This review is the flow of **this** repository that admits them. Every row was **independently
re-verified here** before being carried, by the command or the read recorded in
`## Verification` below — the contract's own mechanism, since "carrying a finding forward means
writing it as a row in the receiving artifact's own findings table".

Rows 8 and 9 are new and were observed by this toolkit's own `/start-impl` run of the v5
remediation guide earlier today.

**Row 9 was observed by this review being blocked from existing.** Admission was refused with
`RECORDED_AT_PRECEDES_PARENT`, and unblocking it required a code change that could not go
through the pipeline, because the pipeline could open no case for it. That change is recorded as
out-of-pipeline movement (`artifact_ingress_clock_move_20260728`); the contract says a movement
never stands in for work, so row 9 exists precisely so a real attempt can carry it afterwards.
This review is therefore registered at a ref that already contains the repair — and row 7 was
**re-reproduced after it** to confirm the repair did not touch the defect beside it.

## Carrying rule applied

Rows 1–7 reproduce `Type`, `Severity`, `Location`, `Problem` and `Recommendation` **verbatim,
column for column**, from `docs/audits/pipeline-defects-20260728.md`. Two consequences of the
producing skill's documented rule (`extended-code-review/SKILL.md:100-107`) are worth stating,
because they differ from the naive reading:

- The fingerprint is `review_case_fingerprint("extended-code-review", {kind, area, locations,
  problem})`. **`type` and `severity` do not enter it** — deliberately, so re-rating a finding
  does not mint a second case. Case identity here rests on `location` and `problem`.
- The producer key is `CR-A{area:02d}-{first-12-hex-of-fingerprint}`, and
  `review_case_fingerprint`'s docstring states it is built "without report row numbers". So
  renumbering this table cannot desynchronise a case from its row — the number was never in the
  identity. The row number remains the human path from case to text, via `## Findings` below.

Where a row's `Location` names a symbol that does not exist under that spelling, it is carried
**unchanged** and the discrepancy is recorded in `## Verification` rather than corrected. Editing
the cell would change the fingerprint and open a different case.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Process defect | medium | `start-impl/SKILL.md`, `### The expected base in the agent briefing` | Worktree agenta jest tworzony na commicie **starszym niż `HEAD` orkiestratora**, i nie jest to rzadkie: w tej rundzie trafiło **3 na 3 agenty**, każdy jedenaście commitów za zadeklarowaną bazą, w tym agent rundy 2 uruchomiony wiele minut po commicie bazowym. Poprzednia runda w tym samym repozytorium: 5 na 6. Wszystkie trzy naprawiły się same wyłącznie dlatego, że prompt niósł blok „Expected base commit"; agent bez tego bloku implementuje wobec drzewa, którego nie ma, i produkuje commit cherry-pickujący się **czysto** na sprzeczny kod — czyli tryb awarii, po którym nie zostaje żaden ślad do zauważenia. Sam SKILL.md nazywa to zjawisko, ale opisuje jako pomiar jednej rundy; druga niezależna runda podnosi to z anegdoty do charakterystyki | Podnieść blok z zalecenia do **warunku poprawności rundy** i uczynić „Started from commit" polem obowiązkowym raportu workstreamu, weryfikowanym przez orkiestratora `git merge-base --is-ancestor` **przed** pickiem (dziś jest to osobna, łatwa do pominięcia instrukcja). Docelowo poprosić harness o zwracanie commita bazowego worktree w wyniku uruchomienia agenta, żeby orkiestrator nie musiał ufać samoopisowi agenta |
| 2 | Process defect | low | `references/version-display.md:7` | Procedura każe rozwiązać `version.txt` przez „this file's real path → parent dir → `version.txt`". Przy instalacji przez symlink (`~/.claude/skills/start-impl` → repo) realna ścieżka tego pliku to `<repo>/references/version-display.md`, a jej katalog nadrzędny to `<repo>/references/` — **`version.txt` tam nie leży**, tylko poziom wyżej, w korzeniu repozytorium. Procedura nie odtwarza wartości, którą sama publikuje; wersję (1.21.0) znalazłem, idąc łańcuchem symlinków ręcznie. Jest to ta sama klasa defektu, którą tamta runda naprawiała w `CLAUDE.md` projektu: dokument opisujący drogę do liczby, który do niej nie prowadzi | Poprawić krok na „real path → **repo root**", tak jak robi to `references/lineage-v4.py` (`Path(__file__).resolve().parents[1]`), albo podać ścieżkę wprost względem korzenia repozytorium toolkitu. Sekcja jest współdzielona przez wszystkie skille, więc defekt dotyczy każdego z nich |
| 3 | Process defect | low | `start-impl/SKILL.md`, `### The last snapshot follows the last in-scope write` | Sekcja poprawnie wyprowadza zbiór wykluczeń jako sumę `DEFAULT_EXCLUSIONS` i wykluczeń rundy, ale jej rozpisany przykład zakłada, że `docs/audits` i `docs/impl-guides` są wykluczone, i **na tej podstawie stwierdza**, że raport implementacyjny oraz receipty integracyjne leżą poza audytowanym drzewem. W projekcie, którego polityka bierze snapshoty z samymi wykluczeniami domyślnymi, oba **są** w zakresie — a wtedy rozpisana kolejność („merge → … → round commit → progress → integrate") zostawia ostatni zapis wewnątrz drzewa **po** ostatnim snapshocie, czyli produkuje dokładnie to `STALE_CODE_HEAD`, któremu ta sekcja ma zapobiegać. Orkiestrator musiał wyprowadzić własną kolejność: receipt i raport przed snapshotem wyniku, rejestracja raportu po integracji na tym samym ref secie | Oddzielić w tej sekcji **regułę** (wyprowadź sumę wykluczeń; wszystko poza nią jest w zakresie) od **przykładu repozytorium toolkitu**, i dopisać wariant dla projektu, w którym `docs/` jest w zakresie: artefakty rundy powstają przed snapshotem wyniku, a rejestruje się je na ref secie, który już je zawiera |
| 4 | Contract defect | medium | `lineage/resolver.py`, `_resolve_start_impl` (bramka `expected_head_set`, gałąź `mode: resume`) wobec `references/lineage-v4.md`, `## Required preflight and postflight` | Kontrakt nakazuje każdemu przepływowi sekwencję `resolve → append exact immutable event(s) → lint → resolve postflight`. Dla `start-impl` ten postflight jest **strukturalnie niemożliwy**: `mode: resume` wymaga jednocześnie `expected_head_set` równego zapisanej głowie attemptu (`ATTEMPT_EXPECTED_HEAD_MISMATCH`) **i** równego bieżącym refom (`_current_ref_gate` → `STALE_CODE_HEAD:expected_head_set`), a integracja rundy — która jest jednym z „appended events" tej samej sekwencji — właśnie te dwie wartości rozdziela. Odtworzone na wszystkich trzech attemptach rundy: z głową attemptu → `STALE_CODE_HEAD:expected_head_set`, z głową bieżącą → `ATTEMPT_EXPECTED_HEAD_MISMATCH`. Nie ma wartości zwracającej `complete`. Skutek praktyczny: albo skill raportuje `stale` jako wynik poprawnej rundy, albo cicho pomija krok, który kontrakt nazywa obowiązkowym | Rozstrzygnąć jedno z dwóch, ale **wprost**: (a) doprecyzować w `## Required preflight and postflight`, że postflight `resolve` dla `start-impl` biegnie **po zdarzeniach attemptu, a przed integracją rundy** — w tym oknie `mode: resume` zwraca `complete`; albo (b) dodać do resolvera trzeci tryb (`mode: closed`), który weryfikuje domknięty attempt wobec ref setu przeniesionego łańcuchem głów, tak jak robi to już `impl-verify` i admisja znalezisk. Do czasu rozstrzygnięcia realnym postflightem są `lint`, `verify-artifact` na zarejestrowanych bajtach i `project-cases` — i to należy w skillu napisać, zamiast zostawiać agenta z krokiem, który zawsze zawodzi |
| 5 | Discoverability defect | medium | `impl-guide/SKILL.md`, frontmatter `description` | Ścieżka „operator dyktuje featury → dokument → `ingest-proposal` → case'y `kind: capability` → plan → `verified_delivered`" **istnieje w całości** i została odtworzona wykonaniem (dwa case'y `capability` otwarte na czystym repozytorium bez żadnego review). Nie ma jej natomiast **w zdaniu, które decyduje o uruchomieniu skilla**: `description` mówi „Transforms a **report** (code review, product review, conversation findings)", a triggery to „turn report into tasks", „prepare guide", „plan the implementation". Ani słowa o feature, nowej funkcjonalności, „chcę żeby to robiło X". Operator proszący o featury a, b, c nie trafia tam i uznaje, że nowej funkcjonalności nie da się wpiąć do grafu — co zdarzyło się właścicielowi tego repozytorium w tej sesji. Sekcja `## OPERATOR PROPOSAL` w ciele skilla jest niewidoczna dla routingu, bo routing czyta wyłącznie `description` | Dopisać do `description` wprost, że skill przyjmuje **żądanie funkcjonalności od operatora**, wraz z triggerami po polsku i angielsku („dodaj funkcję", „chcę żeby aplikacja robiła", „feature request", „nowa funkcjonalność", „zaplanuj feature"), i nazwać w nim skutek: powstaje dokument `proposal`, wpinany do grafu jako case'y `kind: capability`. Bez tego czwarty typ otwierający case'y jest w praktyce nieosiągalny z czatu |
| 6 | Contract defect | low | `lineage/schema.py`, `ROOT_BOOTSTRAP_SOURCE_KINDS` wobec `references/lineage-v4.md`, `### Partial-bootstrap ingress` | Graf zrootowany wyłącznie na `proposal` — czyli na dokumencie, który **nie zaobserwował ani jednej linii kodu** — nie dostaje markera ani ostrzeżenia; `proposal` nie należy do `ROOT_BOOTSTRAP_SOURCE_KINDS` (`{verification_report, implementation_report, delta_review, session_note}`), więc nie może zadeklarować `bootstrap`. Odtworzone: ingest na `GENESIS` → `complete`, `lint` → `complete`, `warnings: []`. Relacja jest przez to odwrócona: graf zrootowany na raporcie weryfikacyjnym, który kod **widział**, niesie `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE` na zawsze, a graf zrootowany na czystej intencji operatora milczy. Ostrzeżenie ma mówić „ten graf widzi mniej, niż myślisz" — a nie widzi go dokładnie ten root, który widzi najmniej | Dopuścić `proposal` jako źródło bootstrapu z własnym `source_kind`, tak żeby graf zrootowany na intencji niósł ostrzeżenie **mocniejsze** niż partial: nie „widzi tylko jedną tabelę znalezisk", lecz „nie ma w nim żadnej obserwacji kodu". Nie mieszać tego z sytuacją, w której proposal dochodzi do istniejącego grafu — tam żaden marker nie jest potrzebny |
| 7 | Contract defect | medium | `lineage/cli.py`, `run_ingest_proposal` (`items=request.get("items", [])`) wobec `lineage/ingress.py`, `ingest_proposal` | Żądanie `ingest-proposal` niosące klucz **`findings`** zamiast **`items`** kończy się `status: complete`, `appended: true`, zarejestrowanym artefaktem, zarejestrowanym runem, zainicjalizowanym grafem — i **zerem case'ów**, bez ostrzeżenia i bez błędu. Odtworzone na czystym repozytorium: `cases: 0`, `observations: 0`, `lint` → `complete`, `warnings: []`. `findings` jest kluczem, którego używa **każdy inny ingress** tego toolkitu i którym posługuje się sekcja `### Partial-bootstrap ingress` kontraktu, więc pomyłka jest domyślna, a nie egzotyczna. Skutek: feature request operatora znika bez śladu, a graf wygląda na zdrowo zrootowany. Dla proposala pusta lista pozycji **nigdy** nie jest sensowna — w odróżnieniu od review bez tabeli znalezisk, które kontrakt świadomie dopuszcza | Odrzucić pustą listę pozycji dla `ingest-proposal` osobnym powodem (np. `PROPOSAL_HAS_NO_ITEMS`) zamiast domyślnego `[]`, i odrzucić żądanie niosące nierozpoznany klucz `findings` z podpowiedzią zamiast po cichu go ignorować. Alternatywnie ujednolicić nazwę klucza z resztą ingressów |
| 8 | Contract defect | medium | `references/lineage-v4.md`, `### Artifact finalization order` wobec `start-impl/SKILL.md`, `### Collect the process findings before you finalize` | The finalization order ends `… → register those exact bytes → append the events that resolve the artifact → lint → postflight resolve`, so **two mandatory steps run after the artifact's bytes are digested**. Any defect those steps surface is structurally unrecordable in the artifact that surfaced it: `## Findings` is the only part `ingest-findings` reads, and the digest is already bound. `start-impl/SKILL.md` names the deadline ("do this while the report is still editable — which is before it exists") but does not reconcile it with the order it then mandates, so the instruction and the procedure contradict each other. Reproduced by this repository's own v5 remediation run: the postflight `resolve` returned `stale` in both directions, that observation could not enter the implementation report it belonged to, and reaching a case required this separate review | State in `### Artifact finalization order` that findings from `lint` and the postflight `resolve` belong to the **next** artifact, and name where they go — or move both steps before finalization for the flows that can (the postflight is read-only, so nothing prevents running it against the intended frontier before the bytes are written). Whichever is chosen, `start-impl`'s collection step must stop implying a deadline the order it mandates cannot honour |
| 9 | Contract defect | medium | `lineage/ingress.py`, `ingest_review` / `ingest_proposal` / `ingest_findings` / `ingest_merged_review` wobec `lineage/model.py`, `_require_recorded_at_not_before_parents` | An ingress builds its whole event, so it supplied `utc_now()` and had no way to state `recorded_at`. Against a ledger head stamped ahead of true UTC — which this one was, by ~1h50m, because its events carry local wall-clock time labelled `Z` — every ingress is refused with `RECORDED_AT_PRECEDES_PARENT` and **no case can be opened on the graph at all** until the wall clock catches up. The three ingress commands are the only ones with no escape: `append`, `register-artifact` and `record-integration` take a whole event document and can restate the parent's instant, which equality accepts. Reproduced by this review's own admission being refused. The repair (an optional caller `recorded_at` on all four ingresses) had to be delivered as **out-of-pipeline movement**, because opening a case for it required the ingress it had disabled | The repair is in the tree at `artifact_ingress_clock_move_20260728` and this row exists so an attempt can carry it, not so it can be re-done — a movement record never stands in for work. The attempt should additionally decide the half the movement did not: whether the pipeline should keep writing local-time-as-`Z` at all, since that convention is what turned a correct write-time check into a two-hour outage. A skew this large is a data defect; the check merely surfaced it |

## Verification — how each row was re-confirmed in this repository

| # | Method | Result |
|---|---|---|
| 1 | Direct measurement across this toolkit's own v5 remediation run | **9 of 9** worktree agents were created at a stale base — all eight round-1 agents at `3281b64` and the round-2 agent at the round-1 base. Every one recovered via the expected-base block. The rate is higher than either figure the row cites (3/3 and 5/6) |
| 2 | Read `references/version-display.md:7`; `ls references/version.txt` | Confirmed. `version.txt` is absent from `references/` and present at the repo root; `references/lineage-v4.py:9` does it correctly with `Path(__file__).resolve().parents[1]` |
| 3 | Read `start-impl/SKILL.md:890-894` | Confirmed. The passage states the toolkit's own union and concludes from it that the report and receipts "sit **outside** the audited tree" — true here, not true under defaults-only exclusions |
| 4 | Executed both directions against this repository's live graph after the v5 round-2 integration | Confirmed. `expected_head_set` = current head → `ATTEMPT_EXPECTED_HEAD_MISMATCH`; = attempt's opening head → `STALE_CODE_HEAD:expected_head_set`. No value returns `complete`. **Discrepancy:** the row names `_resolve_start_impl`; the function is `_resolve_start` (`lineage/resolver.py:415`), with the two gates at `:436` and `:470`. Carried unchanged — see `## Carrying rule applied` |
| 5 | Parsed the frontmatter of `impl-guide/SKILL.md` | Confirmed. `description` contains none of `feature`, `proposal`, `capability`, `funkcjon`, `operator`. `## OPERATOR PROPOSAL` exists in the body (`:34`, `:42`) where routing cannot see it |
| 6 | `ingest-proposal` on a clean throwaway repository, rooted on `GENESIS` | Confirmed. 1 case (`kind: capability`), 1 observation, `lint: complete`, `warnings: []`, and `Graph.root_bootstrap` is `None` — no marker on a graph that observed no code |
| 7 | Same clean repository, request carrying `findings` instead of `items` | Confirmed exactly. `status: complete`, `appended: true`, `reasons: []`, `warnings: []`; graph holds **1 artifact, 1 run, 0 cases, 0 observations**, `lint: complete` |
| 8 | This repository's v5 remediation run | Confirmed. The postflight `resolve` was the last step of the finalization order and its result could not reach `artifact_v5_impl_report_20260728`, whose bytes were already bound at `sha256:58f96c6e…` |
| 9 | This review's own admission, against the live graph | Confirmed. `ingest-review` refused with `RECORDED_AT_PRECEDES_PARENT:2026-07-28T10:28:34Z:evt_v5_impl_report:2026-07-28T12:20:01Z`; `inspect.signature` showed none of the four ingresses took `recorded_at`, while `append`, `register-artifact` and `record-integration` all accept a whole event document. Block measured at 1h50m27s |

## What this review did not do

- It did not re-audit the whole repository. Fourteen of the 24 areas were out of scope, and this
  is a narrowed **scope**, not narrowed evidence: every row carries a command or a read.
- It did not re-rate any severity. Rows 1–7 keep the source document's rating even where this
  run's own measurement is stronger — row 1's 9-of-9 would arguably justify raising it, and
  deliberately did not, because `severity` is a judgement the carrying rule asks to preserve.
- It did not correct row 4's symbol name, and it did not touch
  `docs/audits/pipeline-defects-20260728.md`, which stays exactly as written.

## Suggested CLAUDE.md Updates

None yet. Every row here is an observation; what belongs in `CLAUDE.md` is what an
implementation round changes, and `/impl-verify` is the only gate that may record a case as
resolved. The Known Issues section is re-derived from the graph by the step already written
into its preamble, and these nine cases will appear there through that derivation.

## Follow-up

- `/impl-guide` on this artifact, with its `artifact_id`, content digest, `run_id` and the case
  IDs this ingress opens.
- Workstream split is forced by file sets, not convenience: row 7 alone
  (`lineage/cli.py`, `lineage/ingress.py`); row 6 after it (`lineage/schema.py`,
  `references/lineage-v4.md`); rows 1, 3, 4 together (all three land in `start-impl/SKILL.md`,
  row 4 also in `references/lineage-v4.md`); row 2 alone (`references/version-display.md`);
  row 5 last, so its wording promises what the path actually does. Row 8 touches
  `references/lineage-v4.md` and `start-impl/SKILL.md`, so it shares a workstream with rows
  1/3/4 or follows them — never in parallel.
