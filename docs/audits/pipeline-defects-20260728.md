# Defekty pipeline'u zaobserwowane przez jego uruchomienie — 2026-07-28

**To nie jest review kodu tego repozytorium.** To są obserwacje zebrane przez **wykonanie**
toolkitu: wiersze 1–4 z jednej sesji `/start-impl` w `github.com/mkoslacz/discinventoryz`
(guide `guide-v4-04`, trzy attempty, cztery karty, dwie rundy, dwie integracje), wiersze
5–7 z uruchomienia `ingest-proposal` na czystym repozytorium testowym w tej samej sesji.
Każdy wiersz był kosztem poniesionym w trakcie, albo defektem odtworzonym przez wykonanie,
a nie czymś, co dałoby się znaleźć czytając diff.

- **Data obserwacji:** 2026-07-28
- **Toolkit version w chwili uruchomienia:** 1.21.0
- **Obserwator:** sesja `/start-impl` w `discinventoryz`, commity `5ae264a`…`a2cdc26`
- **Status w grafie tego repozytorium:** **żaden.** Ten dokument nie jest zarejestrowany,
  nie ma `artifact_id`, nie otworzył ani jednego case'a i nie jest niczyim dowodem.

## Dlaczego to leży tutaj, a nie w grafie `dix`

Wiersze 1, 2 i 3 **tego** dokumentu (wiersze 1, 2 i 4 tamtej tabeli) trafiły pierwotnie do
`## Findings` raportu implementacyjnego w `discinventoryz`
(`docs/impl-guides/classifier-probe-scope-impl-v4-04.md`, artefakt `impl-v4-04`,
zarejestrowany i niezmienny). To było **błędne zaadresowanie**: tabela `## Findings` jest
jedyną częścią raportu, którą czyta `ingest-findings`, i otwiera case'y w grafie **tego
projektu, w którym raport leży**. Trzy z czterech wierszy tamtej tabeli opisują defekty
toolkitu, więc otworzyłyby w grafie `dix` case'y, których żadna karta `dix` nie może dotknąć.

Bajty tamtego raportu są związane digestem, więc poprawka jest niemożliwa. Route, który to
naprawia bez edytowania czegokolwiek zarejestrowanego: przy `/impl-guide` na tamtym raporcie
podać do `ingest-findings` **wyłącznie jego wiersz 3** (jedyny dotyczący `dix`). Producer key
to `impl-v4-04:finding-<n>` per wiersz, więc podzbiór jest legalny.

Wiersze 4–7 nie mają żadnej tabeli poza tą: wiersz 4 powstał **po** związaniu bajtów tamtego
raportu, a wiersze 5–7 dopiero po jego zamknięciu, przy sprawdzaniu innego pytania. To jest
dokładnie ten tryb utraty, przed którym ostrzega `### Partial-bootstrap ingress` („carried in
a closing paragraph, then permanently unadmissible"). Ten dokument jest ich jedynym zapisem.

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

## Ścieżka z grafu do treści znaleziska — istnieje i jest mechaniczna

Graf **nie przechowuje treści znaleziska**. Na case'a zapisuje `case_id`, `fingerprint`
(`sha256({producer, {type, severity, location, problem}})` — cztery pola wchodzą wyłącznie
jako wejście haszu), jedną linię `title` i obserwację. Treść odtwarza się przez łańcuch
lokatorów, i ten łańcuch jest kompletny — odtworzony na żywym grafie `dix`:

```text
1. case_id                  case_2d8e96cda334add28def6d48
2. observation              artifact_id  = verify-v4-03
                            producer_key = verify-v4-03:finding-3
3. artifact_registered      document_ref = repo:github.com/mkoslacz/discinventoryz
                                           @sha256:1c5de992…
                                           :docs/impl-guides/permissions-and-category-verify-v4-03.md
                            content_digest = sha256:b434d798…
4. wiersz                   numer z ogona producer_key -> wiersz 3 tabeli `## Findings`
```

Czyli: **graf wie, że case istnieje i gdzie go przeczytać; nie wie, co w nim jest.** To jest
zamierzone — fingerprint ma przeżyć ponowny pomiar, który zmienia liczbę bez zmiany defektu,
więc żadna liczba nie może w nim stać. `verify-artifact` dowodzi, że bajty pod tą ścieżką
nie zmieniły się od rejestracji.

Trzy konsekwencje, które trzeba znać, zanim się na tej ścieżce polega:

- **`document_ref` przypina rewizję, nie dzisiejszą ścieżkę.** Po przeniesieniu pliku
  lokator nadal nazywa miejsce, w którym dokument leżał przy tamtej rewizji; rozwiązuje się
  go przez git na tej rewizji, a nie przez `ls` dzisiaj. Dlatego zmiana nazwy
  zarejestrowanego artefaktu zrywa wiązanie i jest zakazana.
- **`title` nie wchodzi do fingerprintu.** Dwa ingesty tego samego wiersza z różnymi
  tytułami dają **ten sam** case, a w grafie zostaje tytuł napisany pierwszy. Jedyna
  czytelna dla człowieka rzecz w grafie jest zarazem jedyną, której nic nie pilnuje —
  rozjazd tytułu z wierszem, który opisuje, jest niewykrywalny.
- **Znalezisko poza tabelą `## Findings` nie ma `producer_key`, więc nie ma tej ścieżki
  w ogóle.** Prozą, w `## Warnings`, w akapicie „Next step" — nie dociera nigdzie.

## Runbook — jak te siedem wierszy wprowadzić do grafu i zamienić w pracę

Tożsamość tego repozytorium, sprawdzona w jego własnych zdarzeniach:
`project_id` `project_claude_skills` / `project_key` `github.com/mkoslacz/claude-skills`;
`repo_id` `repo_claude_skills` / `repo_key` `github.com/mkoslacz/claude-skills`;
`component` `toolkit`.

**Stan wyjściowy, zmierzony 2026-07-28:** `lint` → `complete`, jedna głowa
`evt_v5_plan_artifact` (zarejestrowany plan `artifact_v5_plan_20260728`, runda w locie).
Drzewo robocze jest **rozjechane** z zapisaną głową kodu: snapshot dał
`sha256:40f48a15…` wobec `current_refs` `sha256:10a57318…` (ostatni ruch:
`evt_v4_r2_integration`). Rozjazd powstał przed napisaniem tego pliku — zmodyfikowane
`CLAUDE.md` i `docs/pipeline-notes.md`.

1. **Rozstrzygnij, czy kod naprawdę się ruszył**, zanim cokolwiek dopiszesz. Weź świeży
   snapshot w zakresie `repo_claude_skills` / `toolkit`, `verify-snapshot`, i porównaj
   z `actual_ref_set` zwracanym przy `STALE_CODE_HEAD`. Równe digesty znaczą, że nieaktualne
   jest **żądanie**, a nie kod — wtedy rekordu ruchu nie wolno dopisać.
2. **Zapisz ruch poza pipeline'em** (`## Out-of-pipeline code movement`): run integracyjny,
   receipt z realnych bajtów, `record-integration` z `operation: manual_hotfix`, pustymi
   `attempt_ids` i `case_ids`. To przesuwa głowę kodu na dzisiejsze drzewo i nic więcej
   nie twierdzi.
3. **Rozstrzygnij typ artefaktu i producenta.** To jest jedyna decyzja, której ten dokument
   świadomie za nikogo nie podejmuje, bo rozstrzyga tożsamość otwartych case'ów:
   `review_case_fingerprint` przyjmuje **nazwę producenta** (`extended-code-review`,
   `impl-verify`, `start-impl`…), nie producer key, a `CASE_OPENING_ARTIFACT_TYPES` to
   `review`, `verification_report`, `implementation_report` — **`guide` jest odrzucany
   z nazwy**. Dwie uczciwe drogi:
   - **Zalecana:** niech następne `/extended-code-review` tego repozytorium **przeniesie te
     siedem wierszy do własnej tabeli `## Findings`**. „Carrying a finding forward means
     writing it as a row in the receiving artifact's own findings table" — to jest
     mechanizm przewidziany przez kontrakt, a review i tak obejrzy `resolver.py`
     i `start-impl/SKILL.md`. Uwaga: **parafraza otwiera nowy case**, więc przenoś
     `type` / `severity` / `location` / `problem` **dosłownie**, kolumna w kolumnę.
   - **Alternatywa:** zarejestruj ten plik jako własny artefakt i wpuść go
     `ingest-findings`. Wymaga to nadania mu typu, którego ta sesja nie miała prawa nadać —
     nie była ani review, ani weryfikacją, ani implementacją **tego** repozytorium.
4. **Dopiero po admisji** uruchom `/impl-guide` na tym artefakcie, z jego `artifact_id`,
   digestem, `run_id` i case'ami otwartymi w kroku 3. Guide nie otwiera case'ów i nie jest
   ich autorytetem — bez kroku 3 nie ma czego planować.
5. **Nie dopisuj niczego do grafu, dopóki runda `v5-plan` jest w locie**, albo najpierw
   sprawdź, czy jej `expected_graph_heads` nie jest już zapisane w żądaniu, które czeka
   na wykonanie. Każde zdarzenie przesuwa frontier; przesunięcie go pod nieuruchomionym
   jeszcze przepływem zamienia jego `complete` w `stale`.

**Kolejność napraw, gdyby robić je jednym przebiegiem.** Podział na workstreamy narzuca się
sam, bo zbiory plików są rozłączne:

- **Wiersz 7** (`items` kontra `findings`) idzie pierwszy i sam — `lineage/cli.py` plus
  `lineage/ingress.py`. Jest najpoważniejszy z całej siódemki: jako jedyny **gubi dane
  operatora, meldując sukces**, a jego naprawa jest najmniejsza. Reszta to dokumenty
  i jedno rozstrzygnięcie kontraktu.
- **Wiersz 6** (`ROOT_BOOTSTRAP_SOURCE_KINDS`) dotyka `lineage/schema.py`
  i `references/lineage-v4.md`. Rozstrzygnąć **po** wierszu 7, bo obie karty dotyczą tej
  samej ścieżki proposala i druga ma sens tylko wtedy, gdy pierwsza działa.
- **Wiersz 5** (trigger `impl-guide`) to wyłącznie frontmatter `impl-guide/SKILL.md` —
  równolegle do wszystkiego, ale sformułowanie warto pisać po wierszach 6 i 7, żeby opis
  obiecywał to, co ścieżka faktycznie robi.
- **Wiersz 2** (`references/version-display.md`) — osobny plik, równolegle do wszystkiego.
- **Wiersze 4 i 3** trafiają **w ten sam plik** (`start-impl/SKILL.md`, a wiersz 4 także
  w `references/lineage-v4.md`), więc muszą iść jednym workstreamem albo po kolei — nigdy
  równolegle.
- **Wiersz 1** dokłada trzecią zmianę do `start-impl/SKILL.md`, więc dołącza do tego samego
  workstreamu co 3 i 4. Ma przy tym część, której to repozytorium nie posiada — commit
  bazowy worktree nadaje harness Claude Code, nie toolkit — więc jego karta może zamknąć
  najwyżej stronę mitygacji, i DoD musi to mówić wprost zamiast obiecywać naprawę.

## Czego ten dokument nie robi

Nie jest review, nie jest weryfikacją, nie otwiera case'a i nie ma autorytetu. Żeby te
siedem wierszy stało się case'ami w grafie tego repozytorium, potrzebny jest przepływ
**tego** repozytorium: własny routing preflight (drzewo jest dziś rozjechane z głową
`sha256:10a57318…`, więc najpierw rekord ruchu), finalizacja bajtów, `register-artifact`
i `ingest-findings` z producer keyem i fingerprintem wyliczonym wg konwencji producenta.
Sesja, która ten plik napisała, świadomie tego nie zrobiła: graf tego repozytorium ma
w locie rundę (głowa `evt_v5_plan_artifact`), a dopisanie do niego zdarzenia przesunęłoby
frontier i unieważniło `expected_graph_heads` tamtego przepływu.

Decyzja o typie artefaktu i producerze należy do tamtego przepływu, nie do tego dokumentu —
`review_case_fingerprint` przyjmuje **nazwę producenta**, nie producer key, więc wybór
producenta rozstrzyga tożsamość otwartych case'ów i nie wolno go zgadywać z zewnątrz.
