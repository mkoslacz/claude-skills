# Integration receipt — quality and terminal surface repair

- **Previous graph ref:** `repo_claude_skills` / `toolkit` → `sha256:21774813012f9f228218489e993eb6da6a59ed229cb593c7bc2785a8f7029fe7`
- **Result ref:** `repo_claude_skills` / `toolkit` → `sha256:2ffb634ea9da943167028c6b1c18d3bca203b999b2f85b8f2de4b14ae4ca053c`
- **Operation:** `manual_hotfix`, with no attempt or case attribution

## Delivered boundary

`./install.sh` exposed a broken shared-reference surface: `open-threads/references`
was a regular file in the working tree although the tracked tree declares it as the
`../references` symlink. The file was restored exactly to that tracked symlink.
No guide implementation, test, generated artifact, V3 session record, or case state
was changed by this repair.

## Evidence

- `git ls-tree HEAD open-threads/references` declares mode `120000`; the restored
  target is exactly `../references`.
- The previous B integration snapshot is invalid only for
  `SNAPSHOT_CHANGED:open-threads/references`; no other path differs.
- The new canonical snapshot verifies complete at
  `sha256:2ffb634ea9da943167028c6b1c18d3bca203b999b2f85b8f2de4b14ae4ca053c`.
- `./install.sh` succeeds after the restoration, updating the 36 repository-owned
  skill links across Claude and Codex without replacing foreign links.

## Boundary still unverified

This is a traceability repair only. It moves the graph to the real current source
surface without claiming a new implementation attempt, resolving a case, verifying
either guide, or releasing anything. The following `impl-verify` records remain the
only authority for case closure.
