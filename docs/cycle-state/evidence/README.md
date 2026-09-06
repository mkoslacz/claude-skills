# Retained round evidence

- `round-N/` holds delivery round N's small generated JSON and text — captures, collections, tier declarations, terminal receipts, gate lines.
- `python3 tools/round_close.py retain --round N --from <records dir>` writes it, refusing a file above 256 KiB, a suffix outside `.json`, `.txt` and `.md`, and any name resolving outside that records directory.
- `round-N/RETENTION.md` names the records directory the copies came from and how many arrived.
- A round whose records directory is gone is retained as an empty round carrying that one line, never reconstructed from prose.
- These copies are evidence a verifier on another host reads, never a state store: no finding, guide, report or ref resolves through them, and `references/finding_guard.py` derives nothing from here.
