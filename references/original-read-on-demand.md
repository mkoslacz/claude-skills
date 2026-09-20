# Original reads on demand

Read this only when selecting or consuming protected-dispatch-request-v2.

An explicit `protected-dispatch-request-v2` uses the same request fields, complete ordered
`source_paths`, full protocol and `protected-payload-binding-v1` as v1. It adds an original-reading
entry, not a packet-only transport or a weaker verdict owner. v1 remains supported and unchanged.
After native admission, the independent owner can read one bound original in full with:

```text
python3 <resolved-toolkit>/tools/context_packet.py read-source --context <launch-context.json> --payload-binding <binding.json> --source <exact-original-path>
```

Adding `--selector '## Card verification'` or `--selector IMPL-1` selects an exact heading or ID;
the reader emits original plaintext spans and their required source dependencies. It recomputes
the request/binding and verifies whole-file identity against the clean pinned checkout before
reading. Unsafe, missing, stale or unbound inputs refuse; unsupported or ambiguous selectors
require complete original reads. The selector belongs to the independent owner, not the parent:
the parent may neither omit originals from the ordinary source tuple nor replace them with a
summary. No excerpt allowlist, lifecycle store or base64 content is added to the prompt.

Read the governing criteria, package identity, source relationships and relevant results before
choosing further sections. Read every card/finding needed by the assigned skill, expand to full
originals wherever context or dependencies are uncertain, and inspect the current artifact as that
skill requires. A terminal reader must still check the complete target proof and terminal
conditions. Hashing an unread report establishes identity only; the reader owns the adequacy of
its evidence. Independence, model/effort admission, holistic verification, effect semantics and
closure conditions are unchanged. This opt-in entry claims neither token/quota savings nor model
equivalence; emitted original-content bytes can be measured separately.
