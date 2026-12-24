# Prompt dla Codexa na drugiej maszynie

Wklej tekst poniżej jako pierwszą wiadomość w Codexie uruchomionym w katalogu `brain-memory/setup/` na drugiej maszynie. Zastąp tylko `VAULT` prawidłową **absolutną** ścieżką lokalnej kopii vaultu. Nie przenoś ścieżki z pierwszego Maca.

```text
Skonfiguruj lokalnie wspólną pamięć AI dla Codexa i Claude Code z bieżącego repozytorium. Ta maszyna ma zsynchronizowany vault Obsidiana, ale jego lokalna ścieżka może być inna niż na pozostałych hostach.

Użyj dokładnie tej wartości jako `vault_root` w jawnie wybranym profilu `brain_vault_http`:
VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"

Cel: Codex i Claude Code mają korzystać z `$VAULT/AI/` jako wspólnej pamięci operacyjnej. Nie kopiuj danych z vaultu, nie twórz drugiego vaultu, nie zakładaj dostępności MCP i nie zgaduj ścieżek.

Polecenia terminala mogą uruchamiać się w oddzielnych powłokach. Dlatego przy każdym poleceniu `setup.sh` ustawiaj `VAULT` i wywołuj skrypt w **tym samym** wierszu, dokładnie jak niżej.

Wykonaj kolejno:

1. Kontrola bez zapisu:
   - sprawdź, że wybrana ścieżka vaultu jest absolutna oraz że ma `AI/__manifest.md` i `AI/Sessions/__manifest.md`;
   - przeczytaj `README.md` z bieżącego katalogu oraz `../SKILL.md`;
   - sprawdź obecność lokalnych binarek Codexa i Claude Code;
   - sprawdź, czy w systemie jest `jq`;
   - sprawdź, czy `${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule/config.json` ma namespaced
     `brain_memory`, albo przygotuj jawny profil `brain_vault_http`.

2. Zainstaluj skill dla obu klientów z korzenia repozytorium, nie zastępując cudzych symlinków:
   `cd ../.. && ./install.sh`

   Następnie sprawdź docelowe linki:
   `readlink "$HOME/.codex/skills/brain-memory"`
   `readlink "$HOME/.claude/skills/brain-memory"`

   Oba powinny prowadzić do bieżącego repozytorium. Jeśli istnieje link do innej lokalizacji, nie usuwaj go automatycznie; zgłoś konflikt i nie udawaj poprawnej instalacji. Wróć do `brain-memory/setup/`.

3. Ustal stan MCP `brain-vault`: potrzebny jest adres jego endpointu otrzymany zaufanym kanałem. Bez niego użyj `--skip-mcp` w tym przebiegu.

4. Uruchom najpierw wyłącznie plan. Gdy MCP nie jest gotowy:
   `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --dry-run --skip-mcp`

   Gdy znasz adres endpointu:
   `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --profile brain_vault_http --brain-vault-url "https://TU-WSTAW-ADRES/mcp" --dry-run`

   Przeczytaj wynik przed zapisem. Plan musi wskazać namespaced config `${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule/config.json`, własne hooki/wskaźniki obu klientów, ewentualne kopie zapasowe i stan MCP. Jeśli próbuje nadpisać cały cudzy `hooks.json`, `settings.json`, `AGENTS.md`, `CLAUDE.md` albo wpis MCP o innej konfiguracji, zatrzymaj się i zgłoś problem.

5. Dopiero po pomyślnej kontroli uruchom odpowiedni wariant z `--apply`:
   - bez gotowego MCP: `VAULT="/TU/WSTAW/ABSOLUTNA/SCIEZKE/DO/brain"; ./setup.sh --vault "$VAULT" --agents codex,claude --apply --skip-mcp`;
   - ze znanym adresem endpointu: powtórz plan z profilem `brain_vault_http` i dodaj `--apply`.

   Nie używaj nieudokumentowanych flag ani obejść bezpieczeństwa. `--skip-mcp` oznacza poprawną lokalną instalację bez wyszukiwania semantycznego; po późniejszej weryfikacji endpointu uruchom setup ponownie bez tej flagi.

6. Uruchom `./doctor.sh`, następnie odczytowe `./doctor.sh --session-quality`, oraz `./doctor.sh --network`. Rozdziel w raporcie:
   - lokalny vault, config i własne hooki;
   - konfigurację MCP per klient;
   - dostępność endpointu MCP (`network-unverified` to nie awaria lokalnej pamięci);
   - zaufanie hookowi Codexa;
   - jakość nowych wpisów sesji (linter nie zapisuje vaultu i nie migruje historii).

7. Codex: po instalacji otwórz nową interaktywną sesję. Człowiek musi wpisać `/hooks`, sprawdzić pełną komendę hooka pamięci i ręcznie nadać zaufanie. Nie próbuj robić tego automatycznie i nigdy nie używaj `--dangerously-bypass-hook-trust`.

8. Claude Code: potwierdź, że ma hook startowy i globalny wskaźnik pamięci. Zapis sesji jest świadomy, nie automatyczny; kiedy i gdzie zapisywać, mówi blok wskaźnika.

9. Nie konfiguruj zdalnego ChatGPT ani ChatGPT Work w chmurze. Ten bootstrap nie daje im dostępu do lokalnego vaultu ani lokalnego stdio MCP; osobny zdalny MCP / Secure MCP Tunnel wymaga odrębnej decyzji i uprawnień.

10. Na końcu przetestuj lokalny odczyt: przeczytaj w wybranym vaulcie `AI/__manifest.md`, `AI/Rules/Core.md` i `AI/Owner-Profile.md`. Jeśli ta sesja przyniosła trwały wynik, zapisz jedną własną notatkę według `AI/Sessions/__manifest.md`.

W raporcie końcowym podaj oddzielnie: zainstalowane linki do skilla, lokalnie poprawne elementy, otwarte ręczne działania, dokładny stan MCP oraz potwierdzenie, że zdalny ChatGPT jest poza zakresem.
```

## Kryterium poprawnego wyniku

- `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json` ma `brain_memory.vault_root` właściwego lokalnego vaultu i jawny profil;
- oba klienty mają skill i nieinwazyjnie dodane własne wskaźniki oraz hooki startowe;
- żaden cudzy hook, plik ustawień ani obcy symlink nie został nadpisany;
- hook Codexa jest ręcznie zaufany albo wyraźnie oczekuje na ten krok;
- zapis wartościowych sesji jest świadomy i zgodny z `AI/Sessions/__manifest.md`;
- MCP jest oznaczony oddzielnie jako poprawnie skonfigurowany, pominięty lub `network-unverified`;
- zdalny ChatGPT nie jest przedstawiany jako automatycznie podłączony.
