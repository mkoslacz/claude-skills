# Prompt dla Codexa na drugiej maszynie

Wklej tekst poniżej jako pierwszą wiadomość w Codexie uruchomionym w katalogu `brain-memory/setup/` na drugiej maszynie. Zastąp tylko `VAULT` prawidłową **absolutną** ścieżką lokalnej kopii vaultu. Nie przenoś ścieżki z pierwszego Maca.

```text
Skonfiguruj lokalnie wspólną pamięć AI dla Codexa i Claude Code z bieżącego repozytorium. Ta maszyna ma zsynchronizowany vault Obsidiana, ale jego lokalna ścieżka może być inna niż na pozostałych hostach.

Użyj dokładnie tej wartości:
VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"

Cel: Codex i Claude Code mają korzystać z `$VAULT/AI/` jako wspólnej pamięci operacyjnej. Nie kopiuj danych z vaultu, nie twórz drugiego vaultu, nie zakładaj dostępności MCP i nie zgaduj ścieżek.

Polecenia terminala mogą uruchamiać się w oddzielnych powłokach. Dlatego przy każdym poleceniu `setup.sh` ustawiaj `VAULT` i wywołuj skrypt w **tym samym** wierszu, dokładnie jak niżej.

Wykonaj kolejno:

1. Kontrola bez zapisu:
   - sprawdź, że wybrana ścieżka vaultu jest absolutna oraz że ma `AI/__manifest.md` i `AI/Sessions/__manifest.md`;
   - przeczytaj `README.md` z bieżącego katalogu oraz `../SKILL.md`;
   - sprawdź obecność lokalnych binarek Codexa i Claude Code;
   - sprawdź, czy w systemie są `jq` i `python3` (wystarcza standardowa biblioteka Pythona).

2. Zainstaluj skill dla obu klientów z korzenia repozytorium, nie zastępując cudzych symlinków:
   `cd ../.. && ./install.sh`

   Następnie sprawdź docelowe linki:
   `readlink "$HOME/.codex/skills/brain-memory"`
   `readlink "$HOME/.claude/skills/brain-memory"`

   Oba powinny prowadzić do bieżącego repozytorium. Jeśli istnieje link do innej lokalizacji, nie usuwaj go automatycznie; zgłoś konflikt i nie udawaj poprawnej instalacji. Wróć do `brain-memory/setup/`.

3. Ustal stan MCP bez obchodzenia SSH:
   - sprawdź `ssh-keygen -F macbook-bot-mateusz`;
   - nie dodawaj klucza przez `accept-new` i nie ufaj samemu `ssh-keyscan`;
   - jeśli odcisk klucza hosta nie został wcześniej porównany z wartością otrzymaną zaufanym kanałem, potraktuj MCP jako niegotowy i użyj `--skip-mcp` w tym przebiegu.

4. Uruchom najpierw wyłącznie plan. Gdy MCP nie jest gotowy:
   `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --dry-run --skip-mcp`

   Gdy klucz hosta jest niezależnie zweryfikowany i nie ma konfliktu istniejącego `openclaw_memory`:
   `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --dry-run`

   Przeczytaj wynik przed zapisem. Plan musi wskazać lokalny config `${XDG_CONFIG_HOME:-$HOME/.config}/brain-memory/config.json`, własne hooki/wskaźniki obu klientów, ewentualne kopie zapasowe i stan MCP. Jeśli próbuje nadpisać cały cudzy `hooks.json`, `settings.json`, `AGENTS.md`, `CLAUDE.md` albo wpis MCP o innej konfiguracji, zatrzymaj się i zgłoś problem.

5. Dopiero po pomyślnej kontroli uruchom odpowiedni wariant z `--apply`:
   - bez gotowego MCP: `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --apply --skip-mcp`;
   - po niezależnej weryfikacji klucza hosta i endpointu: `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --apply`.

   Nie używaj nieudokumentowanych flag ani obejść bezpieczeństwa. `--skip-mcp` oznacza poprawną lokalną instalację bez wyszukiwania semantycznego; po późniejszej weryfikacji endpointu uruchom setup ponownie bez tej flagi. Nie ogranicza on świadomego zapisu receiptu: Codex i Claude Code zapisują kwalifikujący się wpis V3 bezpośrednio do lokalnego `AI/Sessions/`, bez hosta OpenClaw, MCP, `Bot/Inbox` ani slotu admission.

6. Uruchom `./doctor.sh`, następnie odczytowe `./doctor.sh --session-quality` i `./doctor.sh --continuation-quality`, oraz — wyłącznie po zweryfikowaniu klucza i VPN/Tailscale — `./doctor.sh --network`. Gdy kontrolujesz wyłącznie nowy kanał kontynuacji, użyj `./doctor.sh --continuation-quality-only`: nie wymaga jeszcze `AI/Sessions/` ani istniejącego `AI/Continuations/` przed pierwszym zapisem. Rozdziel w raporcie:
   - lokalny vault, config i własne hooki;
   - konfigurację MCP per klient;
   - zaufanie kluczowi hosta i dostępność DNS/Tailscale/SSH (`network-unverified` to nie awaria lokalnej pamięci);
   - zaufanie hookowi Codexa;
   - jakość nowych wpisów sesji i osobno append-only `AI/Continuations/` (linters nie zapisują vaultu i nie migrują historii).

7. Codex: po instalacji otwórz nową interaktywną sesję. Człowiek musi wpisać `/hooks`, sprawdzić pełną komendę hooka pamięci i ręcznie nadać zaufanie. Nie próbuj robić tego automatycznie i nigdy nie używaj `--dangerously-bypass-hook-trust`.

8. Claude Code: potwierdź, że ma hook startowy i globalny wskaźnik pamięci. Zapis sesji jest świadomy, nie automatyczny: po decyzji, trwałym fakcie, preferencji/korekcie Mateusza lub ważnym ślepym zaułku agent najpierw destyluje i rutuje wynik, a potem zapisuje jedną nową notatkę **bezpośrednio do lokalnego** `AI/Sessions/` według `AI/Sessions/__manifest.md`. Nie jest to praca OpenClaw: nie wysyłaj jej do `Bot/Inbox`, nie czekaj na pipeline/slot admission i nie wymagaj MCP ani hosta bota. Sam artefakt kwalifikuje się tylko wtedy, gdy potrzebny jest kontekst nieodzyskiwalny z niego samego (powód, ref, dowód, granica live/deploy albo lekcja); notatka jest wskaźnikiem, nigdy kopią raportu ani streamu. Dla kontraktu v3 wpisz też `semantic_summary`, `record_type`, `delivery_state`, rozdzielone źródła/artefakty/dowody i — dla pracy ze stanem dostawy — tabelę `## Stan wykonania i provenance`; plan, implementacja, test i deploy nie są tym samym stanem. Preferencja/korekta idzie do `AI/Working-Agreement`, stabilny fakt do `AI/Owner-Profile` lub `AI/Environment`, bieżąca decyzja/zobowiązanie do `AI/Current-State` albo projektu, a lekcja do właściwej procedury. W notatce zostaw `## Routing pamięci`; nie nadpisuj cudzych notatek, nie zapisuj transkryptu i nie promuj pojedynczej obserwacji do preferencji. Po każdym zakończonym top-level skillu terminal adapter może zapisać dokładnie jeden osobny wskaźnik w `AI/Continuations/` przez `../tools/record-terminal-continuation.py --request /absolutna/sciezka.json`; przekazuje pełny prepared payload routera, nie samo pole `record`. Ten wskaźnik jest append-only i advisory — nie zastępuje ani nie mnoży receiptu V3.

9. Nie konfiguruj zdalnego ChatGPT ani ChatGPT Work w chmurze. Ten bootstrap nie daje im dostępu do lokalnego vaultu ani lokalnego stdio MCP; osobny zdalny MCP / Secure MCP Tunnel wymaga odrębnej decyzji i uprawnień.

10. Na końcu przetestuj lokalny odczyt: przeczytaj w wybranym vaulcie `AI/__manifest.md`, `AI/Working-Agreement.md` i `AI/Owner-Profile.md`. Jeśli ta sesja przyniosła trwały wynik, zapisz jedną własną notatkę jako `YYYY-MM-DD-HHMM-codex-<slug>.md` zgodnie z aktualnym kontraktem manifestu; dla v3 dodaj routing, krótkie semantyczne streszczenie, stan dostarczenia oraz uzasadnienie decyzji i lekcję z triggerem, jeśli dotyczą tej sesji.

W raporcie końcowym podaj oddzielnie: zainstalowane linki do skilla, lokalnie poprawne elementy, otwarte ręczne działania, dokładny stan MCP oraz potwierdzenie, że zdalny ChatGPT jest poza zakresem.
```

## Kryterium poprawnego wyniku

- `${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json` wskazuje właściwy lokalny vault;
- oba klienty mają skill i nieinwazyjnie dodane własne wskaźniki oraz hooki startowe;
- żaden cudzy hook, plik ustawień ani obcy symlink nie został nadpisany;
- hook Codexa jest ręcznie zaufany albo wyraźnie oczekuje na ten krok;
- zapis wartościowych sesji jest świadomy, ma destylację/routing i jest zgodny z `AI/Sessions/__manifest.md`;
- MCP jest oznaczony oddzielnie jako poprawnie skonfigurowany, pominięty, `host-key-unverified` lub `network-unverified`;
- zdalny ChatGPT nie jest przedstawiany jako automatycznie podłączony.
