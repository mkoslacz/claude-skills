# Implementation guide — kontynuacja I1-alpha po diagnozie pętli

**Toolkit version:** 15.1.0
**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md`
**Generated:** 2026-09-20 15:31:00 +02:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-goal.md`
**First guide:** `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md`
**Parent cycle:** `docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531.md`
**Migration predecessor:** `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md`; `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-goal.md`; `docs/plumbrule/impl-guides/review-cycle-capability-20260916-2326.md`
**Baseline:** `095765a1e34983dd47ee0d5e36b012c859860e4f`

## Autorytet i granica tej korekty

To jawny następca dokumentacji przygotowany na polecenie Mateusza z 2026-09-20: ocenić pętlę i wyprostować docsy do kontynuacji, bez implementacji. Nie jest zwykłym wznowieniem wadliwego pakietu ani migracją niepodjętego guide'a. Stare guide'y, decyzje i raporty pozostają niezmienione w Git. Następca zastępuje ich instrukcje przyszłego wykonania, nie ich pomiary ani tożsamości OP. Nie emituje nowych findings, nie zamyka żadnego wymagania i nie zeruje kosztu 11 prób.

Plan obejmuje dokładnie 46 otwartych OP według finding_guard na baseline. Sześć kart grupuje istniejące wymagania w ścieżki działania, bez zmiany celu. Oryginalne OP i zamrożona specyfikacja pozostają źródłem. Dla każdego OP tabela niżej wskazuje kartę pierwotną: jej **Definition of Done, Edge cases i Test scenarios obowiązują z późniejszymi, niezależnie zweryfikowanymi korektami pomiaru opisanymi poniżej**. Nie powtarzaj historycznych poleceń tworzenia istniejących modułów, dawnych założeń o pustym repo ani błędnych nazw plików. Odczytuj wskazane sekcje na żądanie; ten dokument nie zastępuje dowodów.

### Pierwszeństwo dowodów i korekty odziedziczonego pomiaru

Zamrożona specyfikacja oraz oryginalny OP określają wymaganie. Pierwotna karta opisuje jego
wykonanie i pomiar; późniejsza niezależna adjudykacja błędu pomiaru ma pierwszeństwo przed
wadliwym poleceniem tej karty. Nie przywracaj odrzuconych sond ani błędnych preconditions
wyłącznie po to, aby spełnić historyczne brzmienie DoD. Nowy, nierozstrzygnięty konflikt
raportuj dokładnie, nie rozstrzygaj go zmianą specyfikacji.

Dokładne adjudykacje są w `## Measurement corrections` niżej; ta tabela, nie proza, jest
wiążącym zapisem. Każdy wiersz wiąże niezmienione wymaganie źródłowe, pierwotną kartę, dokładne
IV orzekające wadę odczytu, zweryfikowaną kartę korekty, niezależny raport weryfikacji oraz
dosłowne cytaty odrzuconego i przyjętego odczytu. `round_evidence.py plan-admission` i package
preflight sprawdzają je przez `measurement_correction_errors`.

Dwie odziedziczone korekty **nie** mają wiersza i nie wolno ich stosować jako cichego luzu:

- OP-28 / IMPL-39 → IMPL-100. `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260918-1531.md#IV-03`
  nie wiąże OP-28: wiersz nazywa `IMPL-39` i `OP-26`, a nie OP-28. Sprawdzone: guard odmawia
  z `adjudication does not bind the unchanged source requirement`. Poprawka precondition (seed
  obietnicy przed szukaniem `## Edit`) pozostaje w zweryfikowanym IMPL-100 i jest wiążąca jako
  dowód, ale nie jako wiersz tej tabeli. Nie odtwarzaj odrzuconego precondition z bootstrapu.
- OP-26 / IMPL-11 → IMPL-96. Ta sama para (źródło, karta pierwotna) co wiersz IMPL-11 → IMPL-102;
  guard odmawia z `competing measurement corrections for …#IMPL-11`. Kontrakt dopuszcza jedną
  adjudykowaną zmianę odczytu na kartę pierwotną, więc wiersz zajmuje późniejsza korekta stanu
  (IMPL-102). Seed obietnicy z IMPL-96 pozostaje zweryfikowanym dowodem tego samego OP-26.

OP-58 / IMPL-101 (włączenie i uruchomienie `meeting_prep` przed liczeniem briefów) nie może
mieć wiersza, bo OP-58 nie należy do 46 otwartych OP tego guide'a; korekta pozostaje częścią
historycznego dowodu i pełnej regresji 78 sond. Domyślna konfiguracja modułów nadal jest off.

## Bieżący stan i triage

Ostatni pełny sweep rundy 10: 46/78. Runda 11 powtórzyła OP-01/02 i uzasadniła zachowanie reszty przez niezmienność wejść. To zapis historyczny, nie nowy sweep tej sesji. Formalnie: 46 OP otwartych, 0 IV otwartych, outcome jeszcze niewykonane. 14 otwartych OP ostatnio miało sondę na celu; ich kod nie wymaga automatycznie poprawki, ale sonda sama nie dowodzi całego DoD.

Pierwotna weryfikacja `20260918-1157` miała 59 partial i 19 not checked. Nie wolno utożsamiać tego z 46 otwartymi OP ani odpalać naprawy tylko 14 zielonych sond. Wśród 32 historycznie zamkniętych OP zachowaj pełną regresję, szczególnie pierwotne karty IMPL-1,4,6,8,10,12,16,34,35,47,58,64,73 zdegradowane w rundzie 6 oraz zakresy zmienione później. Pięć bez zmian zakresu: IMPL-7,23,43,49,70. Żaden dawny wynik nie jest importowany jako wynik sześciu nowych kart.

### Mapa niezmienionych zobowiązań

| OP | Karta pierwotna (pełne DoD/edge/test) | Karta następcy | Ostatnia sonda |
|---|---|---|---|
| OP-09 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-21` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-10 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-22` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-13 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-13` | IMPL-108 | na celu — sprawdź DoD przed zmianą |
| OP-14 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-14` | IMPL-108 | na celu — sprawdź DoD przed zmianą |
| OP-15 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-15` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-17 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-17` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-63 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-18` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-64 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-19` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-65 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-24` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-66 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-25` | IMPL-108 | na celu — sprawdź DoD przed zmianą |
| OP-67 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-26` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-77 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-20` | IMPL-108 | na celu — sprawdź DoD przed zmianą |
| OP-78 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-27` | IMPL-108 | poza celem — odtwórz przed naprawą |
| OP-05 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-9` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-18 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-28` | IMPL-109 | na celu — sprawdź DoD przed zmianą |
| OP-19 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-29` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-20 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-30` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-21 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-31` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-22 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-32` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-23 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-33` | IMPL-109 | na celu — sprawdź DoD przed zmianą |
| OP-25 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-37` | IMPL-109 | na celu — sprawdź DoD przed zmianą |
| OP-26 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-11` | IMPL-109 | na celu — sprawdź DoD przed zmianą |
| OP-54 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-78` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-56 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-52` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-62 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-53` | IMPL-109 | poza celem — odtwórz przed naprawą |
| OP-74 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-36` | IMPL-109 | na celu — sprawdź DoD przed zmianą |
| OP-27 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-38` | IMPL-110 | poza celem — odtwórz przed naprawą |
| OP-28 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-39` | IMPL-110 | poza celem — odtwórz przed naprawą |
| OP-29 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-40` | IMPL-110 | poza celem — odtwórz przed naprawą |
| OP-30 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-41` | IMPL-110 | poza celem — odtwórz przed naprawą |
| OP-31 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-42` | IMPL-110 | poza celem — odtwórz przed naprawą |
| OP-33 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-44` | IMPL-111 | poza celem — odtwórz przed naprawą |
| OP-34 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-45` | IMPL-111 | na celu — sprawdź DoD przed zmianą |
| OP-35 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-46` | IMPL-111 | poza celem — odtwórz przed naprawą |
| OP-42 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-60` | IMPL-111 | na celu — sprawdź DoD przed zmianą |
| OP-47 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-69` | IMPL-111 | poza celem — odtwórz przed naprawą |
| OP-59 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-48` | IMPL-111 | poza celem — odtwórz przed naprawą |
| OP-61 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-65` | IMPL-111 | poza celem — odtwórz przed naprawą |
| OP-76 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-51` | IMPL-111 | poza celem — odtwórz przed naprawą |
| OP-50 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-71` | IMPL-112 | poza celem — odtwórz przed naprawą |
| OP-51 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-72` | IMPL-112 | poza celem — odtwórz przed naprawą |
| OP-60 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-76` | IMPL-112 | poza celem — odtwórz przed naprawą |
| OP-72 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-77` | IMPL-112 | poza celem — odtwórz przed naprawą |
| OP-02 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-2` | IMPL-113 | na celu — sprawdź DoD przed zmianą |
| OP-03 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-3` | IMPL-113 | na celu — sprawdź DoD przed zmianą |
| OP-07 | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-5` | IMPL-113 | na celu — sprawdź DoD przed zmianą |

## Zasady wykonania i pomiaru

- Pierwsza czynność wykonawcy: odtwórz aktualne odczyty grupy i różnicę wobec pełnego DoD. Zapisz wynik, nie dopisuj kodu do spełnionej funkcji. Pusty diff jest dopuszczalnym wynikiem pojedynczego zobowiązania, nie dowodem ukończenia reszty.
- Naprawiaj całą ścieżkę wejście → zapis → odczyt → artefakt. Caller i callee należą do tego samego właściciela. Agent line ma identyczny zakres jak karta; współdzielone pliki wymagają serializacji.
- Rozdzielaj w raporcie: przyrost oryginalnych OP, zmiany sond, formalne zamknięcia i przyrost IV. Dwa podejścia do tego samego zachowania bez zmiany obserwacji wymagają diagnozy przyczyny przed trzecią próbą. Nie maskuj nawrotu nowym numerem IV.
- `./check.sh` oraz pełna regresja pozostają obowiązkowe. Przy wielokrotnym czytaniu tych samych bajtów stosuj tylko istniejące reguły cache/evidence reuse; nie uruchamiaj ręcznie pełnego gate kolejny raz tylko dla powtórzenia liczby w raporcie. OP-01/02 zachowują własne obowiązkowe ramiona pomiaru.
- Nie osłabiaj ani nie poprawiaj acceptance/ w tej pracy. Błąd sondy wymaga dokładnego odtworzenia i niezależnej adjudykacji przed odrębną naprawą.
- Pełne 78 sond oraz BC-1..BC-8 pozostają warunkiem końcowym. Nie twórz kart zastępujących zamknięte OP. Ewentualna regresja jest jawnie raportowana; nie wolno jej przykryć nową kartą z innym numerem.
- Raport powstaje po połączeniu wszystkich fal; nie kończ próby po pierwszej fali z pominięciem reszty. Dokumentacja odczytów dotyczy nowego raportu danej próby, nigdy obowiązku zmiany raportu historycznego.
- Kolejność faz jest dirty-first: dopóki karty są kumulatywnie dirty, naprawiaj dokładną selekcję na tym samym guide i przeprowadź każde otwarte IV przez tę weryfikację; IV guide przyjmij dopiero po cumulative clean. Rozstrzyga wywołany executable phase contract, zgodnie z `review-cycle/SKILL.md` 15.1.0.

## Measurement corrections

| Source | Original card | Adjudication | Correction card | Verification | Rejected reading | Adopted reading |
|---|---|---|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-54` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-78` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0014.md#IV-04` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260919-0054.md#IMPL-105` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0341.md` | Two `module_status --json` reads separated by an unrelated capture produce byte-identical stdout | In `_modules`, return the answering envelope's `data` instead of its stdout. |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-26` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-11` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0014.md#IV-01` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260919-0054.md#IMPL-102` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0341.md` | No object other than the commitment record in a record-read envelope uses the key `state`, `progress` or `revision`. | When the record object exists and its `state` is a string, it returns `envelope["data"]["record"]["state"]`. |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-14` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-14` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260918-1157.md#IV-07` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260918-1240.md#IMPL-95` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260918-1531.md` | For every part, `end - start` equals the length of its `text` in Unicode code points, measured on text containing multi-byte characters and an astral-plane emoji | When `part["text"]` is the D8.4 block (a mapping carrying the self-naming `untrusted_source_text` key), use its `text` value. |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-27` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-38` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0014.md#IV-02` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260919-0054.md#IMPL-103` | `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0341.md` | An `## Edit` block carrying only `declared_due: "2026-09-21"` against the note's current `base_revision` produces revision N+1 and changes no other stored field | In the `if note is None:` block, replace the reference-source seed with one fictional dated promise. |

Każdy wiersz zmienia wyłącznie odczyt. Wymaganie, pozostałe DoD, edge cases i testy pierwotnej
karty obowiązują bez zmian, a przyjęty odczyt nie dowodzi sam z siebie efektu produktu. Nowy,
nierozstrzygnięty konflikt pomiaru raportuj dokładnie; wykonawca nie wybiera łatwiejszego odczytu
ani nie przywraca odrzuconego.

## Karty

### IMPL-108: Przyjęcie źródła i rejestry

**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-09`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-10`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-13`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-14`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-15`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-17`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-63`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-64`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-65`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-66`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-67`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-77`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-78`
**Severity/Priority:** critical (zachowaj medium dla OP-74 i OP-76 w ich źródle)
**Workstream:** A — Przyjęcie źródła i rejestry
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** historyczny: 2018 testów; `env -u PYTHONPATH ./check.sh`; commit `1f60f595fab3d6e88583f66151227e95a993f1ff`, raport `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0445.md`. Brak nowego pomiaru w tej sesji.

#### Context
Istniejący produkt, nie repo od zera. Niezmienione zobowiązania: `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md` — IMPL-21, IMPL-22, IMPL-13, IMPL-14, IMPL-15, IMPL-17, IMPL-18, IMPL-19, IMPL-24, IMPL-25, IMPL-26, IMPL-20, IMPL-27. Znane wyniki pojedynczych OP podaje mapa wyżej.

#### Reading at guide time
Poniższe wiersze są dosłownymi odczytami i wartościami **emisji źródła**, nie stanem dzisiejszym. Aktualny zapis historyczny jest w mapie; wykonawca odtwarza odczyt przed zmianą.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-09` | resolution of an unregistered person UUID and whether intake created a registry entry for a new name | `python3 acceptance/run.py --op OP-09` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-10` | stored occurrence rows and the resolved meeting read after bootstrap | `python3 acceptance/run.py --op OP-10` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-13` | source IDs, duplicate marking and accepted-record hits after re-capturing a copy of an ingested note | `python3 acceptance/run.py --op OP-13` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-14` | `source` pages of a long captured note: parts, locators, offsets, final segment | `python3 acceptance/run.py --op OP-14` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-15` | disposition, stage and companion fields on the receipt of a source the host captured | `python3 acceptance/run.py --op OP-15` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-17` | status receipt by input_ref: unmapped input, fresh local write, refused paths | `python3 acceptance/run.py --op OP-17` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-63` | stored origin kind and accepted-change rows for a note that declares itself a primary record | `python3 acceptance/run.py --op OP-63` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-64` | captured metadata of two notes with valid and invalid frontmatter, and of one note outside the approved root | `python3 acceptance/run.py --op OP-64` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-65` | person view rows and pending questions after exact-name, near-miss and unknown-name notes | `python3 acceptance/run.py --op OP-65` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-66` | project-view membership for an exact reference and for a similar description | `python3 acceptance/run.py --op OP-66` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-67` | person views and accepted registry state after deactivation and assignment attempts | `python3 acceptance/run.py --op OP-67` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-77` | the five D3.6 timestamps on the stored source revision of a captured note | `python3 acceptance/run.py --op OP-77` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-78` | registry names taken from a bootstrapped instance, looked for in a never-bootstrapped instance and in the CLI help | `python3 acceptance/run.py --op OP-78` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |

#### What to do
Prześledź Notes → watcher → zapis rewizji/części → receipt → rejestry. Napraw wyłącznie aktualne różnice w dyspozycjach, pochodzeniu, metadanych, rozwiązywaniu tożsamości i autoryzacji rejestrów. Bootstrap jest już zaimplementowany; nie buduj go ponownie.

#### Scope
- Files: `src/asystent/intake/`, `src/asystent/registry/`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/`
- New files: tylko niezbędne w wymienionych katalogach; preferuj istniejące moduły i testy.
- Dependencies: none; stdlib runtime bez zmian.

#### Definition of Done
- [ ] Każdy OP z Source osiąga własny target, a wszystkie wymagania DoD odpowiadających mu pierwotnych kart są spełnione. Przejście sondy nie zastępuje brakującego punktu DoD.
- [ ] Pełne pierwotne Edge cases i Test scenarios mają dowody w aktualnym zachowaniu; kod spełniający wymaganie pozostaje wykorzystany.
- [ ] Główna ścieżka grupy działa przez publiczny interfejs. Test samych helperów nie zastępuje tego odczytu.
- [ ] `./check.sh` przechodzi na połączonym drzewie; pełna regresja nie pogarsza wcześniej spełnionych OP.
- [ ] Nowy raport tej próby wskazuje per OP odczyt, commit i pozostały brak; nie modyfikuje dawnych raportów.

#### Edge cases
Obowiązują dokładnie sekcje Edge cases kart IMPL-21, IMPL-22, IMPL-13, IMPL-14, IMPL-15, IMPL-17, IMPL-18, IMPL-19, IMPL-24, IMPL-25, IMPL-26, IMPL-20, IMPL-27 z poprzednika; nic nie zostaje usunięte. Nie dodawaj hipotez jako nowych wymagań.

#### Test scenarios
Obowiązują dokładnie sekcje Test scenarios tych samych kart oraz ich pozytywne i negatywne przypadki. Dodaj test tylko dla naprawionej niebanalnej luki, nie dla odtworzenia istniejącej implementacji.

### IMPL-109: Ekstrakcja, dowody i wiedza

**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-05`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-18`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-19`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-20`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-21`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-22`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-23`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-25`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-26`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-54`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-56`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-62`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-74`
**Severity/Priority:** critical (zachowaj medium dla OP-74 i OP-76 w ich źródle)
**Workstream:** B — Ekstrakcja, dowody i wiedza
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** historyczny: 2018 testów; `env -u PYTHONPATH ./check.sh`; commit `1f60f595fab3d6e88583f66151227e95a993f1ff`, raport `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0445.md`. Brak nowego pomiaru w tej sesji.

#### Context
Istniejący produkt, nie repo od zera. Niezmienione zobowiązania: `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md` — IMPL-9, IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32, IMPL-33, IMPL-37, IMPL-11, IMPL-78, IMPL-52, IMPL-53, IMPL-36. Znane wyniki pojedynczych OP podaje mapa wyżej.

#### Reading at guide time
Poniższe wiersze są dosłownymi odczytami i wartościami **emisji źródła**, nie stanem dzisiejszym. Aktualny zapis historyczny jest w mapie; wykonawca odtwarza odczyt przed zmianą.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-05` | revision attributes of a source-reported deadline change | `python3 acceptance/run.py --op OP-05` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-18` | per-part result status from the source read and the schema version on the persisted bundle row | `python3 acceptance/run.py --op OP-18` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-19` | record, table set, row counts and module states after an Edit carrying a forbidden payload | `python3 acceptance/run.py --op OP-19` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-20` | each stored evidence quote compared with the source part text at its own [start,end) code-point offsets | `python3 acceptance/run.py --op OP-20` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-21` | commitments admitted per fixture note, and the due date of an ambiguous one | `python3 acceptance/run.py --op OP-21` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-22` | commitment count after a copy, a repeating summary and a two-deliverable note | `python3 acceptance/run.py --op OP-22` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-23` | token_accounting fields persisted for the extraction job of a captured note, or its pending wait reason | `python3 acceptance/run.py --op OP-23` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-25` | quota mode, gate and module allocation in status, and the model-start counters across a module run | `python3 acceptance/run.py --op OP-25` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-26` | commitment record after a reported completion and a checkpoint edit | `python3 acceptance/run.py --op OP-26` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-54` | record, work and module census after ingesting an instruction-shaped note, then recalculate on it | `python3 acceptance/run.py --op OP-54` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-56` | `project --json` context rows after a task-free goal/rationale note is captured | `python3 acceptance/run.py --op OP-56` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-62` | reporting attribution on the record and search hit for a relayed statement | `python3 acceptance/run.py --op OP-62` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-74` | model identifiers reported by `status --json` | `python3 acceptance/run.py --op OP-74` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |

#### What to do
Prześledź kolejkę → runner.drain → walidację → admission → rewizję i wiedzę. Drain i recalculate już mają wywołania: zachowaj je. Sprawdź cały przepływ propozycji, dowodów, deduplikacji, atrybucji i bezwładności tekstu wejścia. Gdy sięgasz do cli/control.py, sprawdź zapisany residual recalculate --source-revision z decyzji 20260918-1709; to pozostałość istniejącego wymagania, nie nowa funkcja.

#### Scope
- Files: `src/asystent/domain/`, `src/asystent/extraction/`, `src/asystent/knowledge/`, `src/asystent/budget/`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/`, `config/allocation.json`, `src/asystent/cli/read.py`, `src/asystent/intake/`
- New files: tylko niezbędne w wymienionych katalogach; preferuj istniejące moduły i testy.
- Dependencies: none; stdlib runtime bez zmian.

#### Definition of Done
- [ ] Każdy OP z Source osiąga własny target, a wszystkie wymagania DoD odpowiadających mu pierwotnych kart są spełnione. Przejście sondy nie zastępuje brakującego punktu DoD.
- [ ] Pełne pierwotne Edge cases i Test scenarios mają dowody w aktualnym zachowaniu; kod spełniający wymaganie pozostaje wykorzystany.
- [ ] Główna ścieżka grupy działa przez publiczny interfejs. Test samych helperów nie zastępuje tego odczytu.
- [ ] `./check.sh` przechodzi na połączonym drzewie; pełna regresja nie pogarsza wcześniej spełnionych OP.
- [ ] Nowy raport tej próby wskazuje per OP odczyt, commit i pozostały brak; nie modyfikuje dawnych raportów.

#### Edge cases
Obowiązują dokładnie sekcje Edge cases kart IMPL-9, IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32, IMPL-33, IMPL-37, IMPL-11, IMPL-78, IMPL-52, IMPL-53, IMPL-36 z poprzednika; nic nie zostaje usunięte. Nie dodawaj hipotez jako nowych wymagań.

#### Test scenarios
Obowiązują dokładnie sekcje Test scenarios tych samych kart oraz ich pozytywne i negatywne przypadki. Dodaj test tylko dla naprawionej niebanalnej luki, nie dla odtworzenia istniejącej implementacji.

### IMPL-110: Edycja, konflikt i publikacja

**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-27`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-28`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-29`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-30`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-31`
**Severity/Priority:** critical (zachowaj medium dla OP-74 i OP-76 w ich źródle)
**Workstream:** C — Edycja, konflikt i publikacja
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** historyczny: 2018 testów; `env -u PYTHONPATH ./check.sh`; commit `1f60f595fab3d6e88583f66151227e95a993f1ff`, raport `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0445.md`. Brak nowego pomiaru w tej sesji.

#### Context
Istniejący produkt, nie repo od zera. Niezmienione zobowiązania: `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md` — IMPL-38, IMPL-39, IMPL-40, IMPL-41, IMPL-42. Znane wyniki pojedynczych OP podaje mapa wyżej.

#### Reading at guide time
Poniższe wiersze są dosłownymi odczytami i wartościami **emisji źródła**, nie stanem dzisiejszym. Aktualny zapis historyczny jest w mapie; wykonawca odtwarza odczyt przed zmianą.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-27` | commitment revision, Edit errors block and rendered correction after four file edits | `python3 acceptance/run.py --op OP-27` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-28` | pending conflict after a stale-base vault edit, and every alpha attempt to release it | `python3 acceptance/run.py --op OP-28` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-29` | the displaced Home.md bytes after publication and the render row's publication-intent fields | `python3 acceptance/run.py --op OP-29` | unavailable: operator control CLI `python3 -m asystent.cli.control` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-30` | commitment row and rendered history before and after an owner change made in the Edit section | `python3 acceptance/run.py --op OP-30` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-31` | reserved actions through the control client, the read CLI and a vault note | `python3 acceptance/run.py --op OP-31` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |

#### What to do
Prześledź Edit w istniejącej notatce → maintenance → walidację base_revision → apply/conflict → publikację. Napraw utratę informacji i granice akcji zastrzeżonych. Nie zastępuj drogi produktu bezpośrednim wywołaniem helpera w teście.

#### Scope
- Files: `src/asystent/editing/`, `src/asystent/domain/`, `src/asystent/views/`, `src/asystent/ops/`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/`
- New files: tylko niezbędne w wymienionych katalogach; preferuj istniejące moduły i testy.
- Dependencies: none; stdlib runtime bez zmian.

#### Definition of Done
- [ ] Każdy OP z Source osiąga własny target, a wszystkie wymagania DoD odpowiadających mu pierwotnych kart są spełnione. Przejście sondy nie zastępuje brakującego punktu DoD.
- [ ] Pełne pierwotne Edge cases i Test scenarios mają dowody w aktualnym zachowaniu; kod spełniający wymaganie pozostaje wykorzystany.
- [ ] Główna ścieżka grupy działa przez publiczny interfejs. Test samych helperów nie zastępuje tego odczytu.
- [ ] `./check.sh` przechodzi na połączonym drzewie; pełna regresja nie pogarsza wcześniej spełnionych OP.
- [ ] Nowy raport tej próby wskazuje per OP odczyt, commit i pozostały brak; nie modyfikuje dawnych raportów.

#### Edge cases
Obowiązują dokładnie sekcje Edge cases kart IMPL-38, IMPL-39, IMPL-40, IMPL-41, IMPL-42 z poprzednika; nic nie zostaje usunięte. Nie dodawaj hipotez jako nowych wymagań.

#### Test scenarios
Obowiązują dokładnie sekcje Test scenarios tych samych kart oraz ich pozytywne i negatywne przypadki. Dodaj test tylko dla naprawionej niebanalnej luki, nie dla odtworzenia istniejącej implementacji.

### IMPL-111: Odczyt, widoki i meeting_prep

**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-33`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-34`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-35`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-42`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-47`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-59`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-61`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-76`
**Severity/Priority:** critical (zachowaj medium dla OP-74 i OP-76 w ich źródle)
**Workstream:** D — Odczyt, widoki i meeting_prep
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** historyczny: 2018 testów; `env -u PYTHONPATH ./check.sh`; commit `1f60f595fab3d6e88583f66151227e95a993f1ff`, raport `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0445.md`. Brak nowego pomiaru w tej sesji.

#### Context
Istniejący produkt, nie repo od zera. Niezmienione zobowiązania: `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md` — IMPL-44, IMPL-45, IMPL-46, IMPL-60, IMPL-69, IMPL-48, IMPL-65, IMPL-51. Znane wyniki pojedynczych OP podaje mapa wyżej.

#### Reading at guide time
Poniższe wiersze są dosłownymi odczytami i wartościami **emisji źródła**, nie stanem dzisiejszym. Aktualny zapis historyczny jest w mapie; wykonawca odtwarza odczyt przed zmianą.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-33` | person-context rows, duplicate commitment UUIDs and read stability across the fixture's meeting views | `python3 acceptance/run.py --op OP-33` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-34` | changes envelope fields, the digest row for an accepted change and Home.md | `python3 acceptance/run.py --op OP-34` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-35` | fields of every row of the local `questions` read and the absence of any confirmation secret | `python3 acceptance/run.py --op OP-35` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-42` | continuation pages of one pinned source revision through `source <id> --json` | `python3 acceptance/run.py --op OP-42` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-47` | vault `Briefs/YYYY-MM-DD.md`: meeting_prep producer block, subject, coverage statement | `python3 acceptance/run.py --op OP-47` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-59` | accepted change rows added by a cosmetic re-save of a note, and by a real date change | `python3 acceptance/run.py --op OP-59` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-61` | vault projections, operational files and what a read-capability client is served for a registry collection | `python3 acceptance/run.py --op OP-61` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-76` | dependent vault views re-rendered with the edited value, and how long that took | `python3 acceptance/run.py --op OP-76` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |

#### What to do
Napraw pozostałe obserwowalne luki w widokach, pytaniach, propagacji, prawach odczytu i wynikach meeting_prep. Zachowaj działające stronicowanie źródła. Każdy efekt ma być osiągalny przez publiczny CLI/API i opublikowany artefakt.

#### Scope
- Files: `src/asystent/views/`, `src/asystent/search/`, `src/asystent/modules/`, `src/asystent/knowledge/`, `src/asystent/api/`, `src/asystent/cli/read.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/`
- New files: tylko niezbędne w wymienionych katalogach; preferuj istniejące moduły i testy.
- Dependencies: none; stdlib runtime bez zmian.

#### Definition of Done
- [ ] Każdy OP z Source osiąga własny target, a wszystkie wymagania DoD odpowiadających mu pierwotnych kart są spełnione. Przejście sondy nie zastępuje brakującego punktu DoD.
- [ ] Pełne pierwotne Edge cases i Test scenarios mają dowody w aktualnym zachowaniu; kod spełniający wymaganie pozostaje wykorzystany.
- [ ] Główna ścieżka grupy działa przez publiczny interfejs. Test samych helperów nie zastępuje tego odczytu.
- [ ] `./check.sh` przechodzi na połączonym drzewie; pełna regresja nie pogarsza wcześniej spełnionych OP.
- [ ] Nowy raport tej próby wskazuje per OP odczyt, commit i pozostały brak; nie modyfikuje dawnych raportów.

#### Edge cases
Obowiązują dokładnie sekcje Edge cases kart IMPL-44, IMPL-45, IMPL-46, IMPL-60, IMPL-69, IMPL-48, IMPL-65, IMPL-51 z poprzednika; nic nie zostaje usunięte. Nie dodawaj hipotez jako nowych wymagań.

#### Test scenarios
Obowiązują dokładnie sekcje Test scenarios tych samych kart oraz ich pozytywne i negatywne przypadki. Dodaj test tylko dla naprawionej niebanalnej luki, nie dla odtworzenia istniejącej implementacji.

### IMPL-112: Praca w tle, stan i granice plików

**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-50`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-51`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-60`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-72`
**Severity/Priority:** critical (zachowaj medium dla OP-74 i OP-76 w ich źródle)
**Workstream:** E — Praca w tle, stan i granice plików
**Wave:** 5
**Reasoning tier:** standard
**Test baseline:** historyczny: 2018 testów; `env -u PYTHONPATH ./check.sh`; commit `1f60f595fab3d6e88583f66151227e95a993f1ff`, raport `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0445.md`. Brak nowego pomiaru w tej sesji.

#### Context
Istniejący produkt, nie repo od zera. Niezmienione zobowiązania: `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md` — IMPL-71, IMPL-72, IMPL-76, IMPL-77. Znane wyniki pojedynczych OP podaje mapa wyżej.

#### Reading at guide time
Poniższe wiersze są dosłownymi odczytami i wartościami **emisji źródła**, nie stanem dzisiejszym. Aktualny zapis historyczny jest w mapie; wykonawca odtwarza odczyt przed zmianą.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-50` | work-table columns and outcomes, plus a control mutation attempted against a held writer lock | `python3 acceptance/run.py --op OP-50` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-51` | `status --json`: independent core dimensions, separate module section, off-module wording | `python3 acceptance/run.py --op OP-51` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-60` | storage/free-space observation and guard thresholds reported by the status read | `python3 acceptance/run.py --op OP-60` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-72` | modes of directories and the database the program creates; secret-shaped text in vault and logs | `python3 acceptance/run.py --op OP-72` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |

#### What to do
Zweryfikuj durable work/restart, niezależne wymiary statusu, storage guard i uprawnienia właściciela. Zachowaj naprawy uruchamiania istniejącej instancji i indeksowania bootstrapu. Nie dodawaj nowego schedulera ani drugiej kolejki.

#### Scope
- Files: `src/asystent/ops/`, `src/asystent/db/`, `src/asystent/intake/`, `src/asystent/modules/`, `src/asystent/editing/`, `src/asystent/views/`, `src/asystent/api/`, `src/asystent/cli/control.py`, `src/asystent/cli/read.py`, `src/asystent/cli/maintenance.py`, `tests/`
- New files: tylko niezbędne w wymienionych katalogach; preferuj istniejące moduły i testy.
- Dependencies: none; stdlib runtime bez zmian.

#### Definition of Done
- [ ] Każdy OP z Source osiąga własny target, a wszystkie wymagania DoD odpowiadających mu pierwotnych kart są spełnione. Przejście sondy nie zastępuje brakującego punktu DoD.
- [ ] Pełne pierwotne Edge cases i Test scenarios mają dowody w aktualnym zachowaniu; kod spełniający wymaganie pozostaje wykorzystany.
- [ ] Główna ścieżka grupy działa przez publiczny interfejs. Test samych helperów nie zastępuje tego odczytu.
- [ ] `./check.sh` przechodzi na połączonym drzewie; pełna regresja nie pogarsza wcześniej spełnionych OP.
- [ ] Nowy raport tej próby wskazuje per OP odczyt, commit i pozostały brak; nie modyfikuje dawnych raportów.

#### Edge cases
Obowiązują dokładnie sekcje Edge cases kart IMPL-71, IMPL-72, IMPL-76, IMPL-77 z poprzednika; nic nie zostaje usunięte. Nie dodawaj hipotez jako nowych wymagań.

#### Test scenarios
Obowiązują dokładnie sekcje Test scenarios tych samych kart oraz ich pozytywne i negatywne przypadki. Dodaj test tylko dla naprawionej niebanalnej luki, nie dla odtworzenia istniejącej implementacji.

### IMPL-113: Domknięcie jakości i migracji

**Source:** `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-02`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-03`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-07`
**Severity/Priority:** critical (zachowaj medium dla OP-74 i OP-76 w ich źródle)
**Workstream:** F — Domknięcie jakości i migracji
**Wave:** 6
**Reasoning tier:** high
**Test baseline:** historyczny: 2018 testów; `env -u PYTHONPATH ./check.sh`; commit `1f60f595fab3d6e88583f66151227e95a993f1ff`, raport `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0445.md`. Brak nowego pomiaru w tej sesji.

#### Context
Istniejący produkt, nie repo od zera. Niezmienione zobowiązania: `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md` — IMPL-2, IMPL-3, IMPL-5. Znane wyniki pojedynczych OP podaje mapa wyżej.

#### Reading at guide time
Poniższe wiersze są dosłownymi odczytami i wartościami **emisji źródła**, nie stanem dzisiejszym. Aktualny zapis historyczny jest w mapie; wykonawca odtwarza odczyt przed zmianą.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-02` | branch-coverage percentages the documented quality command prints for the three critical packages | `python3 acceptance/run.py --op OP-02` | unavailable: quality command `./check.sh` — no such file: check.sh |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-03` | version/runtime fields in the `status --json` envelope | `python3 acceptance/run.py --op OP-03` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-07` | PRAGMA user_version after bootstrap, and the control client's answer on a database marked newer | `python3 acceptance/run.py --op OP-07` | unavailable: read-only CLI `python3 -m asystent.cli.read` — ModuleNotFoundError: No module named 'asystent' |

#### What to do
Te trzy sondy ostatnio przechodziły. Najpierw sprawdź pełne pierwotne DoD; pozostaw spełniony kod bez zmian. Napraw tylko wykazane aktualne rozbieżności coverage, metadanych wydania lub migracji. Brak bumpu wersji i nowych zależności bez odrębnej potrzeby i właściwej decyzji.

#### Scope
- Files: `check.sh`, `tools/check.py`, `pyproject.toml`, `requirements-dev.lock`, `README.md`, `docs/release/`, `src/asystent/release.py`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `tests/`, `CHANGELOG.md`, `src/asystent/__init__.py`
- New files: tylko niezbędne w wymienionych katalogach; preferuj istniejące moduły i testy.
- Dependencies: none; stdlib runtime bez zmian.

#### Definition of Done
- [ ] Każdy OP z Source osiąga własny target, a wszystkie wymagania DoD odpowiadających mu pierwotnych kart są spełnione. Przejście sondy nie zastępuje brakującego punktu DoD.
- [ ] Pełne pierwotne Edge cases i Test scenarios mają dowody w aktualnym zachowaniu; kod spełniający wymaganie pozostaje wykorzystany.
- [ ] Główna ścieżka grupy działa przez publiczny interfejs. Test samych helperów nie zastępuje tego odczytu.
- [ ] `./check.sh` przechodzi na połączonym drzewie; pełna regresja nie pogarsza wcześniej spełnionych OP.
- [ ] Nowy raport tej próby wskazuje per OP odczyt, commit i pozostały brak; nie modyfikuje dawnych raportów.

#### Edge cases
Obowiązują dokładnie sekcje Edge cases kart IMPL-2, IMPL-3, IMPL-5 z poprzednika; nic nie zostaje usunięte. Nie dodawaj hipotez jako nowych wymagań.

#### Test scenarios
Obowiązują dokładnie sekcje Test scenarios tych samych kart oraz ich pozytywne i negatywne przypadki. Dodaj test tylko dla naprawionej niebanalnej luki, nie dla odtworzenia istniejącej implementacji.

## Execution plan

Sześć właścicieli, po jednym na falę, sekwencyjnie: wspólne handlers.py, CLI, schemat i testy wymagają serializacji. Nie uruchamiaj 46 osobnych agentów ani równoległych writerów w tych samych plikach. Wszystkie fale tworzą jedną próbę; jeden osobny verifier ocenia zintegrowany wynik.

### Guide execution wave 1

- Relation forced by: file ownership; dependency.
- **Agent 1 — Workstream A: Przyjęcie źródła i rejestry** — IMPL-108 — files: `src/asystent/intake/`, `src/asystent/registry/`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/` — complexity: L — reasoning: standard

### Guide execution wave 2

- Mixed bundle: high — IMPL-109 zachowuje poziom pierwotnych kart ekstrakcji i admission; rozdzielenie wspólnych writerów wymagałoby kolejnej fali.

- Relation forced by: file ownership; dependency.
- **Agent 2 — Workstream B: Ekstrakcja, dowody i wiedza** — IMPL-109 — files: `src/asystent/domain/`, `src/asystent/extraction/`, `src/asystent/knowledge/`, `src/asystent/budget/`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/`, `config/allocation.json`, `src/asystent/cli/read.py`, `src/asystent/intake/` — complexity: L — reasoning: high

### Guide execution wave 3

- Relation forced by: file ownership; dependency.
- **Agent 3 — Workstream C: Edycja, konflikt i publikacja** — IMPL-110 — files: `src/asystent/editing/`, `src/asystent/domain/`, `src/asystent/views/`, `src/asystent/ops/`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/` — complexity: L — reasoning: standard

### Guide execution wave 4

- Relation forced by: file ownership; dependency.
- **Agent 4 — Workstream D: Odczyt, widoki i meeting_prep** — IMPL-111 — files: `src/asystent/views/`, `src/asystent/search/`, `src/asystent/modules/`, `src/asystent/knowledge/`, `src/asystent/api/`, `src/asystent/cli/read.py`, `src/asystent/cli/control.py`, `src/asystent/cli/maintenance.py`, `tests/` — complexity: L — reasoning: standard

### Guide execution wave 5

- Relation forced by: file ownership; dependency.
- **Agent 5 — Workstream E: Praca w tle, stan i granice plików** — IMPL-112 — files: `src/asystent/ops/`, `src/asystent/db/`, `src/asystent/intake/`, `src/asystent/modules/`, `src/asystent/editing/`, `src/asystent/views/`, `src/asystent/api/`, `src/asystent/cli/control.py`, `src/asystent/cli/read.py`, `src/asystent/cli/maintenance.py`, `tests/` — complexity: L — reasoning: standard

### Guide execution wave 6

- Mixed bundle: high — IMPL-113 zachowuje poziom migration guard; pozostałe odczyty jakości współdzielą tę falę, aby nie tworzyć osobnej rundy dokumentacyjnej.

- Relation forced by: file ownership; dependency.
- **Agent 6 — Workstream F: Domknięcie jakości i migracji** — IMPL-113 — files: `check.sh`, `tools/check.py`, `pyproject.toml`, `requirements-dev.lock`, `README.md`, `docs/release/`, `src/asystent/release.py`, `src/asystent/db/`, `src/asystent/api/handlers.py`, `tests/`, `CHANGELOG.md`, `src/asystent/__init__.py` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | IMPL-108 | L | standard | default | none | `/Users/botmateusz/workspaces/asystent-2` | full: `./check.sh` — brak deklaracji fast | full: `./check.sh` — brak deklaracji wave | `./check.sh` |
| 2 | 1 | IMPL-109 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/asystent-2` | full: `./check.sh` — brak deklaracji fast | full: `./check.sh` — brak deklaracji wave | `./check.sh` |
| 3 | 1 | IMPL-110 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/asystent-2` | full: `./check.sh` — brak deklaracji fast | full: `./check.sh` — brak deklaracji wave | `./check.sh` |
| 4 | 1 | IMPL-111 | L | standard | default | wave 3 | `/Users/botmateusz/workspaces/asystent-2` | full: `./check.sh` — brak deklaracji fast | full: `./check.sh` — brak deklaracji wave | `./check.sh` |
| 5 | 1 | IMPL-112 | L | standard | default | wave 4 | `/Users/botmateusz/workspaces/asystent-2` | full: `./check.sh` — brak deklaracji fast | full: `./check.sh` — brak deklaracji wave | `./check.sh` |
| 6 | 1 | IMPL-113 | L | high | default | wave 5 | `/Users/botmateusz/workspaces/asystent-2` | full: `./check.sh` — brak deklaracji fast | full: `./check.sh` — brak deklaracji wave | `./check.sh` |

## Handoff
- Source: `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md`, `docs/plumbrule/impl-guides/operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md`
- Scope: `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-02`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-03`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-05`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-07`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-09`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-10`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-13`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-14`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-15`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-17`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-18`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-19`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-20`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-21`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-22`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-23`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-25`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-26`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-27`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-28`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-29`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-30`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-31`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-33`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-34`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-35`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-42`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-47`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-50`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-51`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-54`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-56`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-59`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-60`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-61`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-62`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-63`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-64`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-65`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-66`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-67`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-72`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-74`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-76`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-77`, `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-78`
- State: `planned`
- Evidence: `095765a1e34983dd47ee0d5e36b012c859860e4f`; diagnoza `docs/diagnostics/2026-09-20-review-cycle.md`; brak implementacji w zadaniu naprawy dokumentacji
- Next: `/review-cycle docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531.md` po przyjęciu budżetu planu i poprawnym replay; nie uruchomiono
