"""Whether `_collection_integration_heads` reflects a writer-only re-delivery
collection's own reached head, and whether `operator_act_commits` then
misclassifies the writer commits it already covers as operator acts.

Run from the repository root: python3 -B - tools/wave_driver.py < <this file>

Fixture: base B, an integration commit I (role `integration`), then two
ordinary writer commits W1, W2 landed on HEAD afterward (a same-wave
re-delivery). `col_integration` names I as its sole integration receipt;
`col_writer` is a writer-only collection (no `integration`-role worker)
whose own receipt reaches W2.

negative control: with only `col_integration` passed, `--integration-base I`
is accepted exactly as it is today (no writer-only collection in play).
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from tools import wave_driver as w

assert Path(sys.argv[1]).resolve() == Path("tools/wave_driver.py").resolve()

root = Path(tempfile.mkdtemp())
env = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
}


def g(*args: str) -> str:
    import os

    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        env={**os.environ, **env},
    ).stdout.strip()


def commit(name: str, path: str, text: str) -> str:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
    g("add", path)
    g("commit", "-qm", name)
    return g("rev-parse", "HEAD")


g("init", "-q", "-b", "main")
base = commit("seed", "seed.txt", "s\n")
integration_head = commit("integration", "docs/impl-guides/note.md", "integrated\n")
w1 = commit("writer re-delivery 1", "src/w1.py", "1\n")
w2 = commit("writer re-delivery 2", "src/w2.py", "2\n")

col_integration = root / "col-integration.json"
col_integration.write_text(
    json.dumps(
        {
            "writers": [{"owner": "orchestrator:integration-w1", "final_head": integration_head}],
            "receipts": [{"owner": "orchestrator:integration-w1", "final_head": integration_head}],
            "manifest": {"workers": [{"owner": "orchestrator:integration-w1", "role": "integration"}]},
        }
    )
)
col_writer = root / "col-writer-only.json"
col_writer.write_text(
    json.dumps(
        {
            "writers": [{"owner": "writer-x", "final_head": w2}],
            "receipts": [{"owner": "writer-x", "final_head": w2}],
            "manifest": {"workers": [{"owner": "writer-x", "role": "writer"}]},
        }
    )
)

def label(sha: str) -> str:
    return {integration_head: "integration_head", w1: "w1", w2: "w2"}.get(sha, sha)


heads_both = [label(sha) for sha in w._collection_integration_heads(root, [col_integration, col_writer])]
heads_integration_only = [
    label(sha) for sha in w._collection_integration_heads(root, [col_integration])
]

out = [
    f"both-collections-head={heads_both}",
    f"integration-only-head={heads_integration_only}",
]

raw_heads_both = w._collection_integration_heads(root, [col_integration, col_writer])
for base_arg, base_label in ((integration_head, "stale-integration-head"), (w2, "true-reached-head")):
    accepted = bool(raw_heads_both) and base_arg == raw_heads_both[0]
    out.append(f"--integration-base {base_label}: {'accepted' if accepted else 'refused'}")

reader = getattr(w, "_collection_reached_head", None)
start = (
    reader(root, [col_integration, col_writer])
    if reader is not None
    else w._collection_integration_heads(root, [col_integration, col_writer])[0]
)
acts = w.operator_act_commits(root, start, w2)
out.append(
    "operator_act_commits(integration_head, w2) classifies "
    + str([label(act["commit"]) for act in acts])
    + " as operator acts"
)

print("; ".join(out))
