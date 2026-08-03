# Brain Memory — przenośny bootstrap

Ten katalog podłącza lokalnie zsynchronizowany vault Obsidiana do **Codexa i Claude Code** na jednej maszynie. Jest przeznaczony dla macOS/Linux (`bash`, `jq`, katalogi `~/.codex` i `~/.claude`). Nie kopiuje vaultu, nie tworzy jego drugiej wersji i nigdy nie zakłada ścieżki z innego hosta.

Jedynym parametrem zależnym od maszyny jest absolutne `--vault`. Po instalacji oba klienckie mechanizmy czytają tę wartość z lokalnego pliku konfiguracyjnego, a nie z kodu skilla.

## Co jest instalowane

1. Sam skill `brain-memory` jako symlink w `~/.codex/skills/` i `~/.claude/skills/` — robi to instalator z korzenia repozytorium.
2. Lokalne metadane bootstrapu: `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json` (uprawnienia `0600`) z `vault_root`, zakresem klientów i stanem konfiguracji MCP. Nie ma tam sekretów ani kluczy.
3. Dwa globalne wskaźniki:
   - `~/.codex/AGENTS.md`;
   - `~/.claude/CLAUDE.md`.
4. Tylko hooki startowe:
   - Codex `SessionStart`, który podaje krótki kontekst, lokalną ścieżkę i regułę „destyluj → zrutuj → zapisz";
   - Claude Code `SessionStart`, który robi to samo.
5. Opcjonalnie per-klient MCP `openclaw_memory` przez SSH/Tailscale do indeksu OpenClaw.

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
4. `bash` i `jq`.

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
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --dry-run
```

`--dry-run` jest domyślny i niczego nie zapisuje. Sprawdź, że plan wskazuje właściwy vault, lokalny plik konfiguracji, oba hooki/wskaźniki oraz kopie zapasowe konkretnego pliku przed jego zmianą.

Jeżeli MCP nie jest jeszcze gotowy (brak zweryfikowanego klucza hosta, VPN/Tailscale niedostępny albo istnieje konflikt nazwy), wykonaj najpierw lokalną część:

```bash
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --dry-run --skip-mcp
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --apply --skip-mcp
```

Gdy plan bez `--skip-mcp` jest poprawny i endpoint został niezależnie zweryfikowany, wykonaj pełny zapis:

```bash
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --apply
```

Ponowne uruchomienie zachowuje cudze wpisy i aktualizuje tylko własny, oznaczony wpis. `--target-home` istnieje wyłącznie do testów/migracji plików; z innym katalogiem domowym wymaga `--skip-mcp`, ponieważ CLI obu klientów zapisują MCP tylko dla rzeczywistego użytkownika procesu.

## MCP i zaufanie do SSH

Bootstrap dodaje `openclaw_memory` wyłącznie przez oficjalne CLI klientów i akceptuje istniejący wpis tylko wtedy, gdy dokładnie odpowiada bezpiecznej konfiguracji (`BatchMode=yes`, `StrictHostKeyChecking=yes`, limit połączenia, właściwy host i zdalna komenda). Nie zastępuje wpisu o tej samej nazwie.

Przed użyciem MCP trzeba osobnym, zaufanym kanałem poznać i porównać odcisk klucza SSH hosta `macbook-bot-mateusz`. Dopiero zgodny, zweryfikowany wpis może trafić do `~/.ssh/known_hosts`. Sam wynik `ssh-keyscan` nie jest dowodem tożsamości — służy wyłącznie do porównania z odciskiem dostarczonym niezależnie. Bootstrap nigdy nie używa `StrictHostKeyChecking=accept-new` i nie dodaje klucza w ciemno.

Brak odpowiedzi DNS/Tailscale/SSH nie unieważnia lokalnej pamięci. To osobny stan `network-unverified`; lokalny odczyt zsynchronizowanego vaultu nadal działa. Po przygotowaniu endpointu ponów ten sam `setup.sh ... --apply` **bez** `--skip-mcp`.

## Weryfikacja

Po instalacji uruchom tylko do odczytu:

```bash
./doctor.sh
./doctor.sh --session-quality
./doctor.sh --network
```

`doctor.sh` rozdziela wynik na:

| Warstwa | Znaczenie |
|---|---|
| Lokalna instalacja | config, vault, wskaźniki oraz własne hooki są faktycznie obecne |
| Konfiguracja MCP | wpis istnieje per klient i ma oczekiwane bezpieczne argumenty; `--skip-mcp` jest pokazany jawnie |
| Klucz hosta / sieć | klucz jest uprzednio zaufany, a po `--network` DNS, Tailscale i SSH odpowiadają |
| Zaufanie hooka Codexa | hook jest zainstalowany; jego zaufanie sprawdza i nadaje człowiek w interfejsie |
| Jakość nowych sesji | opcjonalne `--session-quality` tylko czyta wpisy od cutoveru, nie zapisuje vaultu ani nie uruchamia hooków |

`--session-quality` nie zna „swojej" wersji kontraktu. Numer i moment cutoveru
odczytuje z frontmattera `AI/Sessions/__manifest.md` danego vaultu:

- wpisy sprzed `session_contract_cutover:` są historyczne i nigdy nie są walidowane;
- `--since` tylko zawęża okno — walidowane jest `max(cutover, --since)`;
- wpis po cutoverze bez zadeklarowanego bieżącego kontraktu jest błędem;
- kontrakt, którego linter nie implementuje, kończy się ostrzeżeniem i pominięciem
  walidacji, a nie blokadą — vault może wyprzedzać repozytorium.

Aby sprawdzić inny vault niż skonfigurowany (np. fixture w `tests/fixtures/brain-memory/`),
przygotuj osobny katalog domowy z własnym `.config/brain-memory/config.json` i wskaż go
przez `--target-home` albo `BRAIN_MEMORY_TARGET_HOME`. Nigdy nie podmieniaj w tym celu
konfiguracji użytkownika ani nie ruszaj prawdziwego vaultu.

Po `--apply` dla Codexa otwórz nową **interaktywną** sesję, wpisz `/hooks`, sprawdź pełną komendę `brain-memory` i ręcznie nadaj zaufanie. Nie używaj `--dangerously-bypass-hook-trust`.

Na końcu otwórz nową sesję w obu klientach i potwierdź, że potrafią przeczytać lokalne:

1. `AI/__manifest.md`;
2. `AI/Working-Agreement.md`;
3. `AI/Owner-Profile.md`.

Jeśli sesja przyniesie decyzję, artefakt, trwały fakt, preferencję/korektę Mateusza albo ważny ślepy zaułek, zapisz ręcznie jedną własną notatkę `AI/Sessions/YYYY-MM-DD-HHMM-<tool>-<slug>.md`, zgodną z kontraktem zadeklarowanym w `AI/Sessions/__manifest.md` tego vaultu. Każda taka notatka musi mieć `## Routing pamięci`: preferencja/korekta → `AI/Working-Agreement`, stabilny fakt → `AI/Owner-Profile` lub `AI/Environment`, bieżąca decyzja/zobowiązanie → `AI/Current-State` albo projekt, a lekcja → właściwa procedura. W kontrakcie `session_contract: 3` dochodzą `record_type`, `delivery_state`, `semantic_summary` i `provenance_refs`, sekcja `## Stan wykonania i provenance` dla rekordów ze stanem dostawy oraz `## Co powstało`, gdy `artifacts:` nie jest puste; pary `record_type`/`delivery_state` wylicza manifest. Nie zapisuj sesji pustych, nie edytuj cudzych notatek i nie traktuj pojedynczej obserwacji agenta jako preferencji Mateusza.

Migracja vaultu na nowszy kontrakt jest append-only: podnieś `session_contract:` i `session_contract_cutover:` w manifeście, a starych wpisów nie przerabiaj. Linter sam potraktuje je jako historyczne; `--since` służy wyłącznie do dalszego zawężenia okna, np. `./doctor.sh --session-quality --since 2026-08-02-2228`.

## Wycofanie

Najpierw zobacz plan, potem zastosuj:

```bash
./uninstall.sh --agents codex,claude --dry-run
./uninstall.sh --agents codex,claude --apply
```

Skrypt usuwa tylko własne hooki, skrypty i bloki wskaźników; MCP oraz lokalny config pozostawia domyślnie celowo. `--remove-config` usuwa wyłącznie własny config po kopii zapasowej. Nie usuwaj całych katalogów `.codex` ani `.claude`.
