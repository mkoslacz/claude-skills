# Przenośna konfiguracja pamięci AI

Ten katalog jest zachowany jako zgodny punkt wejścia dla starego linku. Nie używaj dawnych, host-specyficznych artefaktów: właściwy bootstrap dla **Codexa i Claude Code** znajduje się w [`../setup/`](../setup/).

- pełny prompt dla Codexa na drugiej maszynie: [`../setup/PROMPT-OTHER-MACHINE.md`](../setup/PROMPT-OTHER-MACHINE.md);
- procedura, zakres i kryteria bezpieczeństwa: [`../setup/README.md`](../setup/README.md);
- instalacja samego Codexa przez ten katalog: `./install.sh --vault "/absolutna/sciezka/do/brain" --apply`.

Pierwsze dwa materiały są źródłem prawdy. Wymagają jawnego `--vault`, wykonują najpierw `--dry-run`, zachowują cudze hooki i konfigurują oba lokalne klienty bez zaszywania ścieżki z innego komputera.
