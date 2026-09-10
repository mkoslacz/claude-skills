# Brain Memory — przenośny bootstrap

Ten katalog podłącza lokalnie zsynchronizowany vault Obsidiana do **Codexa i Claude Code** na jednej maszynie. Jest przeznaczony dla macOS/Linux (`bash`, `jq`, katalogi `~/.codex` i `~/.claude`). Nie kopiuje vaultu, nie tworzy jego drugiej wersji i nigdy nie zakłada ścieżki z innego hosta.

Położenie vaultu i transport MCP są jawne, lokalne dla maszyny i zapisane w namespaced
`${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`. Nie są wyprowadzane z hosta, użytkownika ani
tego, który endpoint odpowiada.

## Co jest instalowane

1. Sam skill `brain-memory` jako symlink w `~/.codex/skills/` i `~/.claude/skills/` — robi to instalator z korzenia repozytorium.
2. Namespaced metadane bootstrapu: `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json` (uprawnienia `0600`) z `brain_memory.vault_root`, profilem transportu, stanem klientów i ścieżką wybranego interpretera jakości sesji. Istniejące klucze, w tym `skills_root`, są zachowane. Nie ma tam sekretów ani kluczy.
3. Dwa globalne wskaźniki:
   - `~/.codex/AGENTS.md`;
   - `~/.claude/CLAUDE.md`.
4. Tylko hooki startowe:
   - Codex `SessionStart`, który podaje krótki kontekst, lokalną ścieżkę i regułę „destyluj → zrutuj → zapisz";
   - Claude Code `SessionStart`, który robi to samo.
5. Opcjonalnie per-klient MCP `openclaw_memory`: local stdio na hoście OpenClaw albo strict SSH/Tailscale na drugiej maszynie.

Nie jest instalowany automatyczny zapis transkryptu na końcu sesji Claude’a. Nieufny transkrypt nie powinien uruchamiać procesu z prawem dowolnego zapisu. Gdy sesja ma trwały wynik, agent zapisuje świadomie jedną notatkę w `AI/Sessions/` według `AI/Sessions/__manifest.md`: najpierw destyluje każdy trwały element, aktualizuje właściwe źródło prawdy albo zapisuje uzasadniony wyjątek `session-only`, a potem zostawia ślad routingu w notatce.

## Poza zakresem

- zdalny ChatGPT, ChatGPT Work w chmurze i Secure MCP Tunnel;
- naprawianie OpenClaw, Tailscale, SSH, indeksu lub Obsidian Sync;
- kopiowanie danych z `AI/`, zmienianie treści vaultu albo kasowanie cudzych hooków;
- automatyczne zaufanie hookowi Codexa lub kluczowi SSH hosta bota.

ChatGPT Work w aplikacji desktopowej może dostać oddzielny dostęp do lokalnego folderu vaultu. Nie wynika to z tego bootstrapu. ChatGPT w przeglądarce i Work w chmurze nie uzyskują dostępu do lokalnego folderu ani lokalnego stdio MCP automatycznie.

## Warunki wstępne

Potrzebne są:

1. Lokalna, zsynchronizowana kopia vaultu z `AI/__manifest.md` i `AI/Sessions/__manifest.md`.
2. Repozytorium `claude-skills` na tej maszynie.
3. Zainstalowane lokalnie Codex i Claude Code dla tego samego użytkownika systemowego.
4. `bash`, `jq` oraz Python 3.12+ z modułem `venv` i `pip`.

`setup.sh` niczego nie instaluje globalnie. Najpierw sprawdza jawny
`BRAIN_MEMORY_PYTHON=/absolutna/sciezka/bin/python`, następnie interpreter zapisany w istniejącej
konfiguracji, a na końcu `python3`. Kandydata kwalifikuje przez `python -I`, więc jednorazowy
`PYTHONPATH` nie może udawać trwałej instalacji. Jeśli żaden kandydat nie ma `PyYAML>=6,<7`,
`--apply` tworzy `${XDG_CONFIG_HOME:-~/.config}/brain-memory/runtime` przez `venv` i instaluje
PyYAML wyłącznie tam. Dokładna ścieżka interpretera trafia do istniejącego configu; kolejne
wywołania nie wymagają powtarzania zmiennej środowiskowej. Nieudana instalacja usuwa katalog
tymczasowy i zatrzymuje setup przed configiem, hookami i wskaźnikami.

Nie zgaduj ścieżki po nazwie użytkownika ani nie przenoś jej z pierwszego Maca.

## Instalacja

Zacznij w katalogu `brain-memory/setup/`. Najpierw zainstaluj sam skill dla obu klientów, z korzenia repozytorium:

```bash
cd ../..
./install.sh
test -L "$HOME/.codex/skills/brain-memory"
test -L "$HOME/.claude/skills/brain-memory"
cd brain-memory/setup
```

Następnie uruchom wyłącznie plan konfiguracji:

```bash
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --profile local_stdio --local-server "/absolutna/sciezka/do/ssh_memory_server.py" --dry-run
```

`--dry-run` jest domyślny i niczego nie zapisuje. Sprawdź, że plan wskazuje właściwy vault, lokalny plik konfiguracji, oba hooki/wskaźniki oraz kopie zapasowe konkretnego pliku przed jego zmianą.

Jeżeli profil lub MCP nie jest jeszcze gotowy, wykonaj najpierw lokalną część bez transportu:

```bash
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --dry-run --skip-mcp
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --apply --skip-mcp
```

Na drugiej maszynie wybierz jawnie profil SSH i podaj endpoint:

```bash
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --profile remote_ssh --remote-server "/absolutna/sciezka/do/ssh_memory_server.py" --apply
```

Ponowne uruchomienie zachowuje cudze wpisy i aktualizuje tylko `brain_memory` oraz własne hooki.
Legacy `.config/brain-memory/config.json` nie wybiera transportu; po migracji może pozostać jako
fakty historyczne, ale jego zmiana nie wpływa na rozwiązywanie. `--target-home` jest bezpiecznym
trybem fixture/migracji i z innym katalogiem domowym wymaga `--skip-mcp`.

## MCP i zaufanie do SSH

Bootstrap dodaje `openclaw_memory` wyłącznie przez oficjalne CLI klientów i akceptuje istniejący
wpis tylko wtedy, gdy dokładnie odpowiada wybranemu profilowi. Local stdio nigdy nie wywołuje SSH.
Remote zachowuje `BatchMode=yes`, `StrictHostKeyChecking=yes` i `ConnectTimeout=10`. Nie zastępuje
wpisu o tej samej nazwie.

Przed użyciem MCP trzeba osobnym, zaufanym kanałem poznać i porównać odcisk klucza SSH hosta `macbook-bot-mateusz`. Dopiero zgodny, zweryfikowany wpis może trafić do `~/.ssh/known_hosts`. Sam wynik `ssh-keyscan` nie jest dowodem tożsamości — służy wyłącznie do porównania z odciskiem dostarczonym niezależnie. Bootstrap nigdy nie używa `StrictHostKeyChecking=accept-new` i nie dodaje klucza w ciemno.

Brak odpowiedzi DNS/Tailscale/SSH nie unieważnia lokalnej pamięci. To osobny stan
`network-unverified`; profil local stdio w ogóle nie wykonuje testu SSH.

## Weryfikacja

Po instalacji uruchom tylko do odczytu:

```bash
./doctor.sh
./doctor.sh --session-quality
./doctor.sh --retrieve "szukane hasła" --max-results 5 --max-bytes 12000
./doctor.sh --benchmark
./doctor.sh --network
```

`doctor.sh` rozdziela wynik na:

| Warstwa | Znaczenie |
|---|---|
| Lokalna instalacja | config, vault, wskaźniki oraz własne hooki są faktycznie obecne |
| Konfiguracja MCP | wpis istnieje per klient i dokładnie odpowiada wybranemu profilowi; `--skip-mcp` jest pokazany jawnie |
| Klucz hosta / sieć | klucz jest uprzednio zaufany, a po `--network` DNS, Tailscale i SSH odpowiadają |
| Zaufanie hooka Codexa | hook jest zainstalowany; jego zaufanie sprawdza i nadaje człowiek w interfejsie |
| Jakość nowych sesji | opcjonalne `--session-quality` tylko czyta wpisy od cutoveru, nie zapisuje vaultu ani nie uruchamia hooków |

Walidator parsuje prawdziwy YAML (flow i block), odrzuca duplikaty kluczy, błędne typy i niebezpieczne
konstruktory. Dla lokalnego repo rozróżnia brak repozytorium, błędny obiekt Git i brak raportu w
konkretnym commicie. `plan`/`report`/`verify` wymagają ścieżki artefaktu; sam commit `change` nie jest
dowodem weryfikacji. Niedostępny dowód ma stan unresolved, nigdy verified.

Ograniczony, bezstanowy odczyt sesji i stały benchmark używają interpretera zapisanego przez setup:

```bash
./doctor.sh --retrieve "szukane hasła" --max-results 5 --max-bytes 12000
./doctor.sh --benchmark
```

Pierwsza komenda zwraca dokładne refy active i osobno superseded, stan provenance, drift indeksu
oraz wiek snapshotu Current State. Czyta tylko frontmatter indeksu; nie tworzy cache'u ani rejestru.
`--max-bytes` ogranicza sumę rozmiarów zwróconych obiektów odpowiedzi (kompaktowy UTF-8 JSON),
włącznie z ich metadanymi; otaczający raport kontrolny jest osobno. Za duży obiekt jest pomijany
z licznikiem `omitted_by_content_budget`, a liczba dopasowań pozostaje widoczna. Streszczenie
może być skrócone, lecz identyfikatory dowodów nie są obcinane.
Benchmark używa wyłącznie katalogów tymczasowych i usuwa je po pomiarze. Gdy zapisany runtime stał
się niedostępny, `--retrieve` zachowuje ograniczony leksykalny fallback, ale jawnie oznacza wynik
jako `partial` oraz freshness, supersession i provenance jako `unavailable`; benchmark i pełna
walidacja nie pozorują wtedy wyniku.

`--session-quality` nie zna „swojej" wersji kontraktu. Numer i moment cutoveru
odczytuje z frontmattera `AI/Sessions/__manifest.md` danego vaultu:

- wpisy sprzed `session_contract_cutover:` są historyczne; błędy ich YAML pozostają ostrzeżeniami;
- `--since` tylko zawęża okno — walidowane jest `max(cutover, --since)`;
- `--note "YYYY-MM-DD-HHMM-codex-slug.md"` sprawdza dokładnie ten istniejący wpis,
  także starszy; używaj go po zapisie notatki, żeby inne wpisy nie blokowały jej dostawy;
- `--note` i `--since` nie łączą się; brak wpisu lub ścieżka zamiast nazwy powoduje odmowę;
- wpis po cutoverze bez zadeklarowanego bieżącego kontraktu jest błędem;
- kontrakt, którego linter nie implementuje, kończy się ostrzeżeniem i pominięciem
  walidacji, a nie blokadą — vault może wyprzedzać repozytorium.

Aby sprawdzić inny vault niż skonfigurowany (np. fixture w `tests/fixtures/brain-memory/`),
przygotuj osobny katalog domowy z własnym `.config/plumbrule/config.json` i wskaż go
przez `--target-home` albo `BRAIN_MEMORY_TARGET_HOME`. Nigdy nie podmieniaj w tym celu
konfiguracji użytkownika ani nie ruszaj prawdziwego vaultu.

Po `--apply` dla Codexa otwórz nową **interaktywną** sesję, wpisz `/hooks`, sprawdź pełną komendę `brain-memory` i ręcznie nadaj zaufanie. Nie używaj `--dangerously-bypass-hook-trust`.

Na końcu otwórz nową sesję w obu klientach i potwierdź, że potrafią przeczytać lokalne:

1. `AI/__manifest.md`;
2. `AI/Working-Agreement.md`;
3. `AI/Owner-Profile.md`.

Jeśli sesja przyniesie decyzję, artefakt, trwały fakt, preferencję/korektę Mateusza albo ważny ślepy zaułek, zapisz ręcznie jedną własną notatkę `AI/Sessions/YYYY-MM-DD-HHMM-<tool>-<slug>.md`, zgodną z kontraktem zadeklarowanym w `AI/Sessions/__manifest.md` tego vaultu. Każda taka notatka musi mieć `## Routing pamięci`: preferencja/korekta → `AI/Working-Agreement`, stabilny fakt → `AI/Owner-Profile` lub `AI/Environment`, bieżąca decyzja/zobowiązanie → `AI/Current-State` albo projekt, a lekcja → właściwa procedura. W kontrakcie `session_contract: 3` dochodzą `record_type`, `delivery_state`, `semantic_summary` i `provenance_refs`, sekcja `## Stan wykonania i provenance` dla rekordów ze stanem dostawy oraz `## Co powstało`, gdy `artifacts:` nie jest puste; pary `record_type`/`delivery_state` wylicza manifest. Nie zapisuj sesji pustych, nie edytuj cudzych notatek i nie traktuj pojedynczej obserwacji agenta jako preferencji Mateusza.

Opcjonalne `reused_refs` i `reuse_effect` dodaj razem tylko wtedy, gdy wcześniejsza notatka realnie
zmieniła bieżącą pracę. Brak obu pól jest poprawny; brak jednego, self-ref albo nieistniejący ref
jest błędem. Jeśli efektu nie da się wykazać, wynik pozostaje partial bez wypełniacza.

Migracja vaultu na nowszy kontrakt jest append-only: podnieś `session_contract:` i `session_contract_cutover:` w manifeście, a starych wpisów nie przerabiaj. Linter sam potraktuje je jako historyczne; `--since` służy wyłącznie do dalszego zawężenia okna, np. `./doctor.sh --session-quality --since 2026-08-02-2228`.

## Wycofanie

Najpierw zobacz plan, potem zastosuj:

```bash
./uninstall.sh --agents codex,claude --dry-run
./uninstall.sh --agents codex,claude --apply
```

Skrypt usuwa tylko własne hooki, skrypty i bloki wskaźników; MCP oraz lokalny config pozostawia domyślnie celowo. `--remove-config` usuwa wyłącznie własny config po kopii zapasowej. Nie usuwaj całych katalogów `.codex` ani `.claude`.
