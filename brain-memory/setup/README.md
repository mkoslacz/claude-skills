# Brain Memory — przenośny bootstrap

Ten katalog podłącza lokalnie zsynchronizowany vault Obsidiana do **Codexa i Claude Code** na jednej maszynie. Jest przeznaczony dla macOS/Linux (`bash`, `jq`, `python3`, katalogi `~/.codex` i `~/.claude`). Nie kopiuje vaultu, nie tworzy jego drugiej wersji i nigdy nie zakłada ścieżki z innego hosta.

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

Nie jest instalowany automatyczny zapis transkryptu na końcu sesji Claude’a. Nieufny transkrypt nie powinien uruchamiać procesu z prawem dowolnego zapisu. Gdy sesja ma trwały wynik, Codex lub Claude Code zapisuje świadomie jedną notatkę **bezpośrednio do lokalnego** `AI/Sessions/` według `AI/Sessions/__manifest.md`: najpierw destyluje każdy trwały element, aktualizuje właściwe źródło prawdy albo zapisuje uzasadniony wyjątek `session-only`, a potem zostawia ślad routingu, stanu dostarczenia i dowodów provenance w notatce. Ten receipt nie jest zadaniem OpenClaw: nie wymaga MCP, hosta bota, `Bot/Inbox` ani wolnego slotu admission.

## Kontynuacje terminalne

Po zakończeniu własnych bramek top-level skill zapisuje osobny, krótki wskaźnik
w `AI/Continuations/`. To nie jest sesja V3, kopia raportu, event graphu ani
wysyłka do OpenClaw. Writer działa wyłącznie lokalnie, nie uruchamia sieci,
MCP, SSH ani subprocessów i zwraca zawsze jeden obiekt JSON na stdout.

Skill serializuje **pełny wynik**
`prepare_terminal_continuation(...)` do prywatnego pliku JSON, a następnie
wywołuje:

```bash
python3 ../tools/record-terminal-continuation.py \
  --request /absolutna/sciezka/do/prepared-terminal-continuation.json
```

Nie przekazuj samego pola `record`: pełny prepared payload pozwala writerowi
ponownie wyprowadzić i sprawdzić `continuation_id`, terminal boundary,
dokładny `handoff` oraz niezmienny `handoff_digest` przed utworzeniem katalogu
albo pliku. Sukces zwraca niezależnie `memory_write: available` i
`handoff_delivery: host_required`, a także `created`, przenośną referencję
`vault:AI/Continuations/...` i dokładnie ten sam handoff wraz z jego digestem.
Błąd zwraca `memory_write: unavailable | blocked | write_failed`,
`handoff_delivery: host_required`, kod, przyczynę, sposób odblokowania,
handoff i jego digest. Retry identycznego payloadu nie zmienia pierwszego
pliku; zmieniony boundary tworzy kolejny rekord append-only.

Wyświetlenie handoffu na stdout, hook ani udany lokalny zapis nie ustanawiają
`shown`. Repozytorium może raportować wyłącznie `unobserved` przed zapisem albo
`host_required` po próbie lokalnego zapisu; tylko renderer należący do hosta,
po obserwacji własnego UI, może poświadczyć `handoff_delivery: shown`.

Writer tworzy `AI/Continuations/` oraz jego manifest tylko pod już
zweryfikowanym, zapisywalnym `AI/`. Nie modyfikuje `AI/Sessions/`, plików
rdzeniowych, `Bot/Inbox`, `Drafts/`, `Quicknotes` ani `Dashboards`.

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
4. `bash`, `jq` i `python3` (wyłącznie standardowa biblioteka Pythona).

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

`--skip-mcp` nie ogranicza lokalnego zapisu receiptu V3: po skonfigurowaniu `vault_root` Codex i Claude Code nadal zapisują go bezpośrednio w `AI/Sessions/`. MCP służy wyłącznie do opcjonalnego odczytu znaczeniowego.

Gdy plan bez `--skip-mcp` jest poprawny i endpoint został niezależnie zweryfikowany, wykonaj pełny zapis:

```bash
./setup.sh --vault "/absolutna/sciezka/do/brain" --agents codex,claude --apply
```

Ponowne uruchomienie zachowuje cudze wpisy i aktualizuje tylko własny, oznaczony wpis. `--target-home` istnieje wyłącznie do testów/migracji plików; z innym katalogiem domowym wymaga `--skip-mcp`, ponieważ CLI obu klientów zapisują MCP tylko dla rzeczywistego użytkownika procesu.

## MCP i zaufanie do SSH

Bootstrap dodaje `openclaw_memory` wyłącznie przez oficjalne CLI klientów i akceptuje istniejący wpis tylko wtedy, gdy dokładnie odpowiada bezpiecznej konfiguracji (`BatchMode=yes`, `StrictHostKeyChecking=yes`, limit połączenia, właściwy host i zdalna komenda). Dla Codexa ustawia także limit wywołania narzędzia na 180 s, aby zimne wyszukiwanie po pełnym indeksie nie zostało przedwcześnie przerwane. Nie zastępuje wpisu o tej samej nazwie.

Przed użyciem MCP trzeba osobnym, zaufanym kanałem poznać i porównać odcisk klucza SSH hosta `macbook-bot-mateusz`. Dopiero zgodny, zweryfikowany wpis może trafić do `~/.ssh/known_hosts`. Sam wynik `ssh-keyscan` nie jest dowodem tożsamości — służy wyłącznie do porównania z odciskiem dostarczonym niezależnie. Bootstrap nigdy nie używa `StrictHostKeyChecking=accept-new` i nie dodaje klucza w ciemno.

Brak odpowiedzi DNS/Tailscale/SSH nie unieważnia lokalnej pamięci. To osobny stan `network-unverified`; lokalny odczyt zsynchronizowanego vaultu nadal działa. Po przygotowaniu endpointu ponów ten sam `setup.sh ... --apply` **bez** `--skip-mcp`.

## Weryfikacja

Po instalacji uruchom tylko do odczytu:

```bash
./doctor.sh
./doctor.sh --session-quality
./doctor.sh --session-quality-only --since 2026-07-24-1720
./doctor.sh --continuation-quality
./doctor.sh --continuation-quality-only
./doctor.sh --network
```

`doctor.sh` rozdziela wynik na:

| Warstwa | Znaczenie |
|---|---|
| Lokalna instalacja | config, vault, wskaźniki oraz własne hooki są faktycznie obecne |
| Konfiguracja MCP | wpis istnieje per klient i ma oczekiwane bezpieczne argumenty; `--skip-mcp` jest pokazany jawnie |
| Klucz hosta / sieć | klucz jest uprzednio zaufany, a po `--network` DNS, Tailscale i SSH odpowiadają |
| Zaufanie hooka Codexa | hook jest zainstalowany; jego zaufanie sprawdza i nadaje człowiek w interfejsie |
| Jakość nowych sesji | opcjonalne `--session-quality` tylko czyta wpisy od wybranego cutoveru, nie zapisuje vaultu ani nie uruchamia hooków |
| Jakość kontynuacji | opcjonalne `--continuation-quality` czyta wyłącznie `AI/Continuations/`; wariant `--continuation-quality-only` nie wymaga istniejącego `AI/Sessions/` ani katalogu kontynuacji przed pierwszym zapisem |

Po `--apply` dla Codexa otwórz nową **interaktywną** sesję, wpisz `/hooks`, sprawdź pełną komendę `brain-memory` i ręcznie nadaj zaufanie. Nie używaj `--dangerously-bypass-hook-trust`.

Na końcu otwórz nową sesję w obu klientach i potwierdź, że potrafią przeczytać lokalne:

1. `AI/__manifest.md`;
2. `AI/Working-Agreement.md`;
3. `AI/Owner-Profile.md`.

Jeśli sesja przyniesie decyzję, trwały fakt, preferencję/korektę Mateusza albo ważny ślepy zaułek, zapisz ręcznie jedną własną notatkę `AI/Sessions/YYYY-MM-DD-HHMM-<tool>-<slug>.md`. Sam artefakt kwalifikuje się tylko wtedy, gdy następna sesja potrzebuje kontekstu nieodzyskiwalnego z niego samego (powodu, refu, dowodu, granicy live/deploy albo lekcji); notatka wskazuje artefakt, nigdy nie kopiuje jego treści ani streamu. Dla vaultu z `session_contract: 3` notatka musi mieć `semantic_summary`, `record_type`, `delivery_state`, rozróżnione `source_refs` / `artifacts` / `provenance_refs` oraz `## Routing pamięci`; rekord ze stanem dostawy ma też tabelę `## Stan wykonania i provenance`. Preferencja/korekta → `AI/Working-Agreement`, stabilny fakt → `AI/Owner-Profile` lub `AI/Environment`, bieżąca decyzja/zobowiązanie → `AI/Current-State` albo projekt, a lekcja → właściwa procedura. Nie zapisuj sesji pustych, nie edytuj cudzych notatek i nie traktuj pojedynczej obserwacji agenta jako preferencji Mateusza.

Jeżeli migrujesz istniejący vault do kontraktu v3, zachowaj historię append-only. Nie przerabiaj starych wpisów; wpisz `session_contract_cutover` w manifeście. `doctor.sh --session-quality` użyje go domyślnie, a `--since` pozwala zawęzić kontrolę, np. `./doctor.sh --session-quality-only --since 2026-07-24-1720`.

## Próba wyszukiwalności semantycznej

Struktura notatki nie dowodzi jeszcze, że następny agent ją znajdzie. `retrieval-eval.py` sprawdza realne `memory_status` i `search_memory` przez **dokładnie tę** konfigurację `openclaw_memory`, której używa Codex — bez indeksowania własnego raportu do vaultu.

Fixture przechowuj lokalnie, poza repozytorium i vaultem, z uprawnieniami `0600`, np. `${XDG_CONFIG_HOME:-~/.config}/brain-memory/retrieval-eval.json`. Zawiera nieoczywiste pytania, dozwolone ścieżki i kotwice odpowiedzi; nie powinien zawierać tajemnic ani pełnych nazw notatek. Uruchom:

```bash
./retrieval-eval.py \
  --fixture "${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/retrieval-eval.json" \
  --record
./doctor.sh --retrieval-quality \
  --fixture "${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/retrieval-eval.json"
```

Wynik `0` oznacza, że wszystkie wymagane przypadki przeszły, `1` — regresję wymagającą naprawy, a `75` — brak rozstrzygającego wyniku (np. brudny indeks albo niedostępna sieć). Raport z `--record` trafia do `${XDG_STATE_HOME:-~/.local/state}/brain-memory/retrieval-eval/`, a nie do vaultu. Przypadek oznaczony `known_gap` jest widoczny jako XFAIL; nie maskuje wymaganej regresji.

Jeżeli finalne impl guide’y i reporty żyją poza vaultem, nie kopiuj ich do `AI/` i nie przekierowuj tam strumienia roboczego OpenClaw. Po osobnej kontroli rozmiaru i kosztu można dodać do indeksu wyłącznie ich wąskie katalogi jako dodatkowe źródła, a następnie dopisać do fixture’u przypadek wymagający bezpośredniego hitu w raport. Nigdy nie dodawaj pełnego workspace’u, surowych skrzynek, transkryptów ani katalogu `memory/`.

Zarządzany MCP może udostępnić wyłącznie dwa opt-in corpusy końcowych artefaktów: `docs/impl-guides` i `docs/audits`. Wynik dostaje uchwyt `artifact://docs/...`; trzeba przekazać go bez zmian do `read_memory_source`, a nie konstruować własnej ścieżki workspace. Bootstrap rozpoznaje i migruje wyłącznie dokładne, wcześniejsze warianty własnej komendy MCP; dowolną inną konfigurację pozostawia nietkniętą. Wbudowany indeks OpenClaw nadal ma swój domyślny stream pamięci, ale bramka nie zwraca go do wspólnego klienta i pobiera dodatkowe kandydaty przed filtrowaniem. Twarde wyłączenie tej warstwy na poziomie indeksu wymaga sprawdzonego QMD — nie przełączaj backendu, dopóki status nie potwierdzi, że naprawdę działa.

## Wycofanie

Najpierw zobacz plan, potem zastosuj:

```bash
./uninstall.sh --agents codex,claude --dry-run
./uninstall.sh --agents codex,claude --apply
```

Skrypt usuwa tylko własne hooki, skrypty i bloki wskaźników; MCP oraz lokalny config pozostawia domyślnie celowo. `--remove-config` usuwa wyłącznie własny config po kopii zapasowej. Nie usuwaj całych katalogów `.codex` ani `.claude`.
