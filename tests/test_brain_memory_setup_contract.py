"""Contract tests for the mutating brain-memory setup paths.

`setup.sh --apply` is the riskiest shipped shell code: awk/jq merges that
rewrite the user's CLAUDE.md, AGENTS.md, settings.json, and hooks.json. These
tests drive the real script against throwaway fixture homes via
`--target-home`, always with `--skip-mcp`, so nothing here reads or writes the
operator's real home, config, or vault, and nothing talks to the network.

What the fixtures pin down: a fully successful apply exits 0 (claude-only
included), a second apply changes nothing, user content outside the managed
markers and foreign JSON keys survive every merge, backups appear exactly when
an existing file changes, and the refusal paths refuse without touching the
guarded file.

The `codex`/`claude` binaries are stubbed onto PATH — with `--skip-mcp` the
script only checks for their existence and never invokes them.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path

import yaml

from tests.gate_scope import assertion_subject


ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "brain-memory" / "setup" / "setup.sh"
UNINSTALL = ROOT / "brain-memory" / "setup" / "uninstall.sh"
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "brain-memory"
VAULT = FIXTURES / "setup-vault"


def isolated_yaml_python() -> str:
    candidates = [Path(sys.executable)]
    for parent in Path(yaml.__file__).resolve().parents:
        candidates.extend((parent / "bin" / "python3", parent / "bin" / "python"))
    for candidate in candidates:
        if not candidate.is_file():
            continue
        result = subprocess.run(
            [
                str(candidate),
                "-I",
                "-c",
                "import sys, yaml; assert sys.version_info >= (3, 12); assert hasattr(yaml, 'SafeLoader')",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            return str(candidate)
    raise RuntimeError(
        "tests could not find a Python 3.12+ runtime with isolated PyYAML"
    )


ISOLATED_YAML_PYTHON = isolated_yaml_python()

POINTER_START = "<!-- brain-memory:start -->"
POINTER_END = "<!-- brain-memory:end -->"
# Derived from the template that emits it, never pinned: an installed hook newer
# than this repo is a correct state, and a pinned literal turned that into a
# failure the day the deployed hook reached v3.
MANAGED_MARKER = re.search(
    r"^# brain-memory-managed: v\d+$",
    (
        ROOT / "brain-memory" / "setup" / "templates" / "claude-session-start.sh"
    ).read_text(encoding="utf-8"),
    re.MULTILINE,
).group(0)

# The one accepted-marker pattern lib.sh defines, read by parsing its own
# text rather than spelling a version here — the constant this constant
# checks against is exactly what would drift if doctor.sh/setup.sh/
# uninstall.sh ever grew their own copy again.
_LIB_MARKER_MATCH = re.search(
    r"^BRAIN_MEMORY_MARKER_PATTERN='(.+)'$",
    (ROOT / "brain-memory" / "setup" / "lib.sh").read_text(encoding="utf-8"),
    re.MULTILINE,
)
assert _LIB_MARKER_MATCH is not None, "lib.sh must define BRAIN_MEMORY_MARKER_PATTERN"
LIB_MARKER_PATTERN = _LIB_MARKER_MATCH.group(1)


def tracked_setup_scripts() -> list[Path]:
    """Every tracked `*.sh` directly under brain-memory/setup.

    Excludes `lib.sh` itself (the marker's own definition point, which
    legitimately carries the literal regex) and `templates/` (whose scripts
    legitimately emit a literal marker line, not the check pattern). Derived
    from `git ls-files` rather than hand-listed, so a fourth script dropped
    into the directory is swept the day it exists.
    """
    output = subprocess.run(
        ["git", "ls-files", "-z", "--", "brain-memory/setup/*.sh"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    setup_dir = Path("brain-memory/setup")
    return sorted(
        ROOT / name
        for name in output.split("\0")
        if name and Path(name).parent == setup_dir and Path(name).name != "lib.sh"
    )


def tree_state(root: Path) -> dict[str, tuple[object, ...]]:
    """Full recursive state of a directory: kind, mode, and content.

    mtimes are deliberately excluded — content and permissions are the
    contract; timestamps are not.
    """
    state: dict[str, tuple[object, ...]] = {}
    for path in sorted(root.rglob("*")):
        rel = str(path.relative_to(root))
        if path.is_symlink():
            state[rel] = ("link", os.readlink(path))
        elif path.is_file():
            mode = stat.S_IMODE(path.lstat().st_mode)
            state[rel] = ("file", mode, path.read_bytes())
        else:
            state[rel] = ("dir",)
    return state


class BrainMemorySetupContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("bash") is None:
            raise unittest.SkipTest("setup.sh needs bash")
        if shutil.which("jq") is None:
            raise unittest.SkipTest("setup.sh needs jq")

    def setUp(self) -> None:
        base = tempfile.TemporaryDirectory()
        self.addCleanup(base.cleanup)
        self.base = Path(base.name)
        self.home = self.base / "home"
        self.home.mkdir()
        # A decoy $HOME distinct from --target-home: any write into it means
        # the target-home seam leaked.
        self.decoy_home = self.base / "decoy-home"
        self.decoy_home.mkdir()
        stub_bin = self.base / "bin"
        stub_bin.mkdir()
        for name in ("claude", "codex"):
            stub = stub_bin / name
            stub.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            stub.chmod(0o755)
        env = {
            key: value
            for key, value in os.environ.items()
            if key
            not in {
                "BRAIN_MEMORY_TARGET_HOME",
                "BRAIN_MEMORY_CODEX_BIN",
                "BRAIN_MEMORY_PYTHON",
                "PLUMBRULE_DELEGATED_SESSION",
                "XDG_CONFIG_HOME",
            }
        }
        env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', os.defpath)}"
        env["HOME"] = str(self.decoy_home)
        env["BRAIN_MEMORY_CODEX_BIN"] = str(stub_bin / "codex")
        env["BRAIN_MEMORY_PYTHON"] = ISOLATED_YAML_PYTHON
        self.env = env

    def test_http_migration_registers_both_clients_and_preserves_foreign_entries(
        self,
    ) -> None:
        self.env["HOME"] = str(self.home)
        codex_config = self.home / ".codex/config.toml"
        claude_config = self.home / ".claude.json"
        codex_config.parent.mkdir()
        codex_config.write_text(
            '[mcp_servers.openclaw_memory]\ncommand = "existing"\n', encoding="utf-8"
        )
        claude_config.write_text(
            json.dumps(
                {
                    "mcpServers": {"openclaw_memory": {"command": "existing"}},
                    "keep": True,
                }
            ),
            encoding="utf-8",
        )
        codex = Path(self.env["BRAIN_MEMORY_CODEX_BIN"])
        claude = codex.with_name("claude")
        codex.write_text(
            """#!/bin/bash
[ "$1 $2 $3 $4" = 'mcp add brain-vault --url' ] || exit 3
printf '\\n[mcp_servers.brain-vault]\\nurl = "%s"\\n' "$5" >> "$HOME/.codex/config.toml"
""",
            encoding="utf-8",
        )
        claude.write_text(
            """#!/bin/bash
[ "$1 $2 $3 $4 $5 $6 $7" = 'mcp add --scope user --transport http brain-vault' ] || exit 3
jq --arg url "$8" '.mcpServers["brain-vault"] = {type:"http",url:$url}' "$HOME/.claude.json" > "$HOME/claude-new.json"
mv "$HOME/claude-new.json" "$HOME/.claude.json"
""",
            encoding="utf-8",
        )
        base = ["bash", str(SETUP), "--vault", str(VAULT), "--agents", "codex,claude"]
        legacy = subprocess.run(
            [
                *base,
                "--profile",
                "local_stdio",
                "--local-server",
                "/tmp/server/ssh_memory_server.py",
                "--skip-mcp",
                "--apply",
            ],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assert_applied(legacy)
        shared = self.home / ".config/plumbrule/config.json"
        initial = json.loads(shared.read_text(encoding="utf-8"))
        initial["skills_root"] = str(ROOT)
        initial["other_tool"] = {"keep": True}
        shared.write_text(json.dumps(initial), encoding="utf-8")
        url = "https://example.test/mcp"
        http = [
            *base,
            "--profile",
            "brain_vault_http",
            "--brain-vault-url",
            url,
            "--brain-vault-timeout",
            "45",
        ]
        before = tree_state(self.home)
        dry = subprocess.run(
            http, env=self.env, capture_output=True, text=True, check=False
        )
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertEqual(tree_state(self.home), before)
        for _ in range(2):
            self.assert_applied(
                subprocess.run(
                    [*http, "--apply"],
                    env=self.env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
            )
        data = json.loads(shared.read_text(encoding="utf-8"))
        self.assertEqual(data["other_tool"], initial["other_tool"])
        self.assertEqual(
            data["brain_memory"]["brain_vault_http"], {"timeout": 45, "url": url}
        )
        self.assertEqual(
            set(data["brain_memory"]),
            {"schema_version", "vault_root", "profile", "brain_vault_http"},
        )
        self.assertEqual(data["installed_agents"], ["codex", "claude"])
        servers = tomllib.loads(codex_config.read_text(encoding="utf-8"))["mcp_servers"]
        self.assertEqual(servers["openclaw_memory"], {"command": "existing"})
        self.assertEqual(servers["brain-vault"], {"url": url})
        registered = json.loads(claude_config.read_text(encoding="utf-8"))
        self.assertTrue(registered["keep"])
        self.assertEqual(
            registered["mcpServers"]["openclaw_memory"], {"command": "existing"}
        )
        self.assertEqual(
            registered["mcpServers"]["brain-vault"], {"url": url, "type": "http"}
        )
        for pointer in (self.claude_pointer, self.home / ".codex/AGENTS.md"):
            text = pointer.read_text(encoding="utf-8")
            self.assertEqual(text.count("`brain-vault`"), 1)
        codex_text = (self.home / ".codex/AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(
            codex_text.count(
                "`brain-memory/setup/doctor.sh --session-quality --note <basename>`"
            ),
            1,
        )
        before = tree_state(self.home)
        conflict = subprocess.run(
            [
                *base,
                "--profile",
                "brain_vault_http",
                "--brain-vault-url",
                url + "/foreign",
                "--apply",
            ],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(conflict.returncode, 0)
        self.assertTrue(
            conflict.stderr.splitlines()[-1].startswith(
                "Błąd: codex ma istniejący, inny MCP 'brain-vault'"
            ),
            conflict.stderr,
        )
        self.assertEqual(tree_state(self.home), before)
        offline = subprocess.run(
            ["bash", str(ROOT / "brain-memory/setup/doctor.sh")],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(offline.returncode, 0, offline.stdout + offline.stderr)
        self.assertEqual(
            [
                line
                for line in offline.stdout.splitlines()
                if "MCP transport HTTP:" in line
            ],
            ["WARN MCP transport HTTP: network-unverified (uruchom z --network)"],
        )

    def test_explicit_legacy_profile_reuses_its_stored_endpoint(self) -> None:
        def setup(profile: str, *args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [
                    "bash",
                    str(SETUP),
                    "--vault",
                    str(VAULT),
                    "--target-home",
                    str(self.home),
                    "--agents",
                    "codex",
                    "--skip-mcp",
                    "--apply",
                    "--profile",
                    profile,
                    *args,
                ],
                env=self.env,
                capture_output=True,
                text=True,
                check=False,
            )

        for profile, option in (
            ("local_stdio", "--local-server"),
            ("remote_ssh", "--remote-server"),
        ):
            with self.subTest(profile=profile):
                missing = setup(profile)
                self.assertNotEqual(missing.returncode, 0)
                self.assertIn(option, missing.stderr)
                self.assert_applied(
                    setup(profile, option, "/tmp/server/ssh_memory_server.py")
                )
                stored = (self.home / ".config/plumbrule/config.json").read_bytes()
                self.assert_applied(setup(profile))
                self.assertEqual(
                    (self.home / ".config/plumbrule/config.json").read_bytes(), stored
                )

    def test_http_doctor_uses_only_the_configured_endpoint_and_session(self) -> None:
        from http.server import BaseHTTPRequestHandler, HTTPServer
        from threading import Thread

        calls: list[tuple[str, str, str | None, str | None]] = []
        overrides: dict[str, dict[str, object]] = {}
        acknowledgement = (202, b"")

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                request = json.loads(
                    self.rfile.read(int(self.headers["Content-Length"]))
                )
                method = request["method"]
                calls.append(
                    (
                        self.path,
                        method,
                        self.headers.get("MCP-Session-Id"),
                        self.headers.get("MCP-Protocol-Version"),
                    )
                )
                if method == "notifications/initialized":
                    status, body = acknowledgement
                    self.send_response(status)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(body)
                    return
                result = {"structuredContent": {"ready": True}}
                if method == "initialize":
                    result = {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "serverInfo": {"name": "fixture", "version": "1"},
                    }
                elif request["params"]["name"] != "memory_status":
                    self.send_error(400)
                    return
                payload = json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": request["id"],
                        "result": overrides.get(method, result),
                    }
                )
                self.send_response(200)
                self.send_header(
                    "Content-Type",
                    "application/json"
                    if method == "initialize"
                    else "text/event-stream",
                )
                if method == "initialize":
                    self.send_header("MCP-Session-Id", "fixture-session")
                else:
                    payload = f"event: message\ndata: {payload}\n\n"
                self.end_headers()
                self.wfile.write(payload.encode())

            def log_message(self, format: str, *args: object) -> None:
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                setup = subprocess.run(
                    [
                        "bash",
                        str(SETUP),
                        "--vault",
                        str(VAULT),
                        "--target-home",
                        str(self.home),
                        "--agents",
                        "codex",
                        "--skip-mcp",
                        "--profile",
                        "brain_vault_http",
                        "--brain-vault-url",
                        f"http://127.0.0.1:{server.server_port}/only",
                        "--apply",
                    ],
                    env=self.env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assert_applied(setup)
                self.assertFalse((self.home / ".claude").exists())
                doctor = [
                    "bash",
                    str(ROOT / "brain-memory/setup/doctor.sh"),
                    "--target-home",
                    str(self.home),
                ]
                offline = subprocess.run(
                    doctor, env=self.env, capture_output=True, text=True, check=False
                )
                self.assertEqual(offline.returncode, 0, offline.stdout + offline.stderr)
                self.assertEqual(calls, [])
                online = subprocess.run(
                    [*doctor, "--network"],
                    env=self.env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(online.returncode, 0, online.stdout + online.stderr)
                self.assertIn("initialize i memory_status", online.stdout)
                self.assertEqual(
                    calls,
                    [
                        ("/only", "initialize", None, None),
                        (
                            "/only",
                            "notifications/initialized",
                            "fixture-session",
                            "2025-03-26",
                        ),
                        ("/only", "tools/call", "fixture-session", "2025-03-26"),
                    ],
                )
                expected_calls = calls.copy()
                error_body = b'{"jsonrpc":"2.0","id":null,"error":{"code":-32600,"message":"invalid"}}'
                for acknowledgement in (
                    (200, error_body),
                    (202, error_body),
                    (202, b"{"),
                ):
                    with self.subTest(acknowledgement=acknowledgement):
                        calls.clear()
                        failed = subprocess.run(
                            [*doctor, "--network"],
                            env=self.env,
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                        self.assertEqual(failed.returncode, 0, failed.stderr)
                        self.assertIn("OK   vault:", failed.stdout)
                        self.assertIn("network-unverified", failed.stdout)
                        self.assertIn("niepoprawna odpowiedź", failed.stdout)
                        self.assertNotIn("initialize i memory_status", failed.stdout)
                        self.assertEqual(calls, expected_calls[:2])
                acknowledgement = (202, b"")
                for method, result, request_count in (
                    ("initialize", {"protocolVersion": []}, 1),
                    (
                        "initialize",
                        {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {},
                            "serverInfo": {},
                        },
                        1,
                    ),
                    ("tools/call", {"content": [{"type": "text"}]}, 3),
                ):
                    with self.subTest(method=method, result=result):
                        calls.clear()
                        overrides.clear()
                        overrides[method] = result
                        failed = subprocess.run(
                            [*doctor, "--network"],
                            env=self.env,
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                        self.assertEqual(failed.returncode, 0, failed.stderr)
                        self.assertIn("OK   vault:", failed.stdout)
                        self.assertIn("network-unverified", failed.stdout)
                        self.assertNotIn("initialize i memory_status", failed.stdout)
                        self.assertEqual(calls, expected_calls[:request_count])
                calls.clear()
                overrides["tools/call"] = {"content": [{"type": "text", "text": "OK"}]}
                text_status = subprocess.run(
                    [*doctor, "--network"],
                    env=self.env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertIn("initialize i memory_status", text_status.stdout)
                self.assertEqual(calls, expected_calls)
            finally:
                server.shutdown()
                thread.join()

    def test_post_write_validates_actual_notes_and_preserves_foreign_handler(
        self,
    ) -> None:
        vault = self.base / "vault with spaces"
        shutil.copytree(VAULT.parent / "contract3-vault", vault)
        sessions = vault / "AI/Sessions"
        malformed_notes = {
            "2026-12-16-1000-claude-timestamp.md": "!!timestamp test",
            "2026-12-16-1001-claude-bool.md": "!!bool not-a-bool",
        }
        for name, value in malformed_notes.items():
            (sessions / name).write_text(
                f"---\ntopic: {value}\n---\n", encoding="utf-8"
            )
        unusual_name = sessions / "-bad.md"
        unusual_name.write_text("---\ntopic: A\n---\n", encoding="utf-8")
        vault_before = tree_state(vault)
        self.claude_settings.parent.mkdir()
        foreign = {
            "matcher": "Write|Edit",
            "hooks": [{"type": "command", "command": "foreign"}],
        }
        self.claude_settings.write_text(
            json.dumps({"model": "opus", "hooks": {"PostToolUse": [foreign]}}),
            encoding="utf-8",
        )
        for _ in range(2):
            setup = subprocess.run(
                [
                    "bash",
                    str(SETUP),
                    "--vault",
                    str(vault),
                    "--target-home",
                    str(self.home),
                    "--agents",
                    "codex,claude",
                    "--skip-mcp",
                    "--apply",
                ],
                env=self.env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assert_applied(setup)
        installed_skill = self.install_skill()
        post = self.claude_hook_script.with_name(
            "brain-memory-claude-session-post-write.sh"
        )
        settings = json.loads(self.claude_settings.read_text(encoding="utf-8"))
        handlers = settings["hooks"]["PostToolUse"]
        self.assertEqual(len(handlers), 2)
        self.assertIn(foreign, handlers)
        self.assertEqual(handlers[1]["hooks"][0]["command"], str(post))
        env = {**self.env, "HOME": str(self.home)}
        valid = sessions / "2026-07-25-1000-claude-poprawna-v3.md"
        invalid = sessions / "2026-07-25-1200-codex-bez-routingu.md"

        def hook(event: object, *, delegated: bool = False) -> str:
            result = subprocess.run(
                [str(post)],
                input=json.dumps(event) if not isinstance(event, str) else event,
                env={**env, "PLUMBRULE_DELEGATED_SESSION": "1" if delegated else "0"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            return result.stdout

        def event(tool: str, key: str, path: Path) -> dict[str, object]:
            return {
                "hook_event_name": "PostToolUse",
                "tool_name": tool,
                "tool_input": {key: str(path)},
            }

        self.assertEqual(hook(event("Write", "file_path", valid)), "")
        error_event = event("Edit", "filePath", invalid)
        feedback = json.loads(hook(error_event))["hookSpecificOutput"]
        self.assertEqual(feedback["hookEventName"], "PostToolUse")
        self.assertEqual(
            feedback["additionalContext"].splitlines(),
            [
                f"FAIL sesja {invalid.name}: brak ## Routing pamięci",
                f"FAIL sesja {invalid.name}: ## Routing pamięci nie ma tabeli i co najmniej jednego wpisu",
            ],
        )
        for excluded in [
            "{",
            {},
            event("Read", "filePath", invalid),
            event("Write", "file_path", sessions / "__manifest.md"),
            event("Edit", "filePath", sessions / "__index.md"),
            event("Edit", "file_path", sessions / "nested" / invalid.name),
            event("Write", "filePath", sessions.parent / invalid.name),
            event("Write", "file_path", invalid.with_suffix(".txt")),
        ]:
            self.assertEqual(hook(excluded), "")
        self.assertEqual(hook(error_event, delegated=True), "")
        for name in malformed_notes:
            with self.subTest(note=name):
                response = json.loads(
                    hook(event("Write", "file_path", sessions / name))
                )
                output = response["hookSpecificOutput"]
                self.assertEqual(output["hookEventName"], "PostToolUse")
                self.assertEqual(
                    output["additionalContext"].splitlines(),
                    [
                        f"FAIL sesja {name}: niepoprawny YAML: invalid explicitly typed YAML scalar"
                    ],
                )
        rejected_name = json.loads(hook(event("Write", "file_path", unusual_name)))
        self.assertEqual(
            rejected_name["hookSpecificOutput"],
            {
                "hookEventName": "PostToolUse",
                "additionalContext": "FAIL sesje: --note requires one existing session basename and excludes --since",
            },
        )
        env["BRAIN_MEMORY_PYTHON"] = str(self.base / "unavailable-python")
        self.assertEqual(hook(error_event), "")
        env["BRAIN_MEMORY_PYTHON"] = ISOLATED_YAML_PYTHON
        installed_skill.unlink()
        self.assertEqual(hook(error_event), "")
        self.assertEqual(tree_state(vault), vault_before)
        settings["hooks"]["PostToolUse"] = [foreign]
        self.claude_settings.write_text(json.dumps(settings), encoding="utf-8")
        doctor = subprocess.run(
            [
                "bash",
                str(ROOT / "brain-memory/setup/doctor.sh"),
                "--target-home",
                str(self.home),
            ],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(doctor.returncode, 0)
        self.assertEqual(
            doctor.stdout.splitlines().count(
                "FAIL handler PostToolUse Claude'a: brak lub niepoprawny"
            ),
            1,
        )
        settings["hooks"]["PostToolUse"] = handlers
        self.claude_settings.write_text(json.dumps(settings), encoding="utf-8")
        uninstall = self.run_uninstall(agents="claude")
        self.assertEqual(uninstall.returncode, 0, uninstall.stdout + uninstall.stderr)
        self.assertFalse(post.exists())
        cleaned = json.loads(self.claude_settings.read_text(encoding="utf-8"))
        self.assertEqual(cleaned["hooks"]["PostToolUse"], [foreign])
        self.assertEqual(cleaned["model"], "opus")

    def test_post_write_passes_one_basename_and_escapes_doctor_feedback(self) -> None:
        vault = self.base / "fixture vault"
        sessions = vault / "AI/Sessions"
        sessions.mkdir(parents=True)
        note = sessions / "2026-12-16-1000-claude-note with spaces.md"
        note.write_text("fixture", encoding="utf-8")
        doctor = self.home / ".claude/skills/brain-memory/setup/doctor.sh"
        doctor.parent.mkdir(parents=True)
        doctor.write_text(
            "#!/bin/bash\n"
            'printf "%s\\n" "$@" >> "$HOME/doctor-args"\n'
            "printf '%s\\n' 'OK   hidden' 'FAIL \"quoted\" issue' 'FAIL next issue'\n"
            "exit 1\n",
            encoding="utf-8",
        )
        shared = self.home / ".config/plumbrule/config.json"
        shared.parent.mkdir(parents=True)
        shared.write_text(
            json.dumps({"brain_memory": {"vault_root": str(vault)}}),
            encoding="utf-8",
        )
        env = {**self.env, "HOME": str(self.home)}
        template = self.TEMPLATE_DIR / "claude-session-post-write.sh"
        excluded = subprocess.run(
            [str(template)],
            input=json.dumps(
                {
                    "tool_name": "Write",
                    "tool_input": {"file_path": str(vault / note.name)},
                }
            ),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual((excluded.returncode, excluded.stdout), (0, ""))
        calls = self.home / "doctor-args"
        self.assertFalse(calls.exists())

        def select_note() -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [str(template)],
                input=json.dumps(
                    {"tool_name": "Edit", "tool_input": {"filePath": str(note)}}
                ),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

        selected = select_note()
        self.assertEqual(selected.returncode, 0, selected.stderr)
        self.assertEqual(
            calls.read_text(encoding="utf-8").splitlines(),
            ["--session-quality", "--note", note.name],
        )
        self.assertEqual(
            json.loads(selected.stdout),
            {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": 'FAIL "quoted" issue\nFAIL next issue',
                }
            },
        )
        doctor.write_text(
            "#!/bin/bash\nprintf '%s\\n' 'unstructured error' >&2\nexit 1\n",
            encoding="utf-8",
        )
        unexpected = select_note()
        self.assertEqual((unexpected.returncode, unexpected.stderr), (0, ""))
        output = json.loads(unexpected.stdout)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PostToolUse")
        self.assertEqual(
            output["additionalContext"].splitlines(),
            [
                "FAIL kontrola sesji: uruchom ponownie doctor.sh --session-quality --note "
                "z nazwą tej notatki i sprawdź komunikat błędu."
            ],
        )

    def install_skill(self) -> Path:
        """Link the skill the way the toolkit's installer does."""
        link = self.home / ".claude/skills/brain-memory"
        link.parent.mkdir(parents=True)
        link.symlink_to(ROOT / "brain-memory")
        return link

    def test_post_write_needs_only_the_installed_skill(self) -> None:
        self.assert_applied(self.run_setup(agents="claude"))
        self.install_skill()
        vault = self.base / "format-4-vault"
        sessions = vault / "AI/Sessions"
        sessions.mkdir(parents=True)
        (sessions / "__manifest.md").write_text(
            "---\nsession_contract: 4\nsession_contract_cutover: 2026-12-24-0000\n---\n",
            encoding="utf-8",
        )
        config = json.loads(self.config_file.read_text(encoding="utf-8"))
        config["vault_root"] = str(vault)
        self.config_file.write_text(json.dumps(config), encoding="utf-8")
        shared = self.home / ".config/plumbrule/config.json"
        self.assertFalse(shared.exists(), "no config here may name a toolkit path")
        summary = "semantic_summary: Wymyślone streszczenie.\n"
        correct = (
            "---\ntype: ai-session\nsession_contract: 4\n"
            "occurred_at: 2026-12-24T19:00:00+01:00\ntool: claude\n"
            "topic: wymyślony przykład\noutcome: done\n"
            f"delivery_state: not-applicable\n{summary}"
            "retrieval: [wymyślony system, zmiana, wynik]\n---\n\n"
            "## Cel\nPrzykład.\n\n## Co ustalono\n- Wynik.\n\n"
            "## Dowody i źródła\n- Wymyślona próba.\n"
        )
        note = sessions / "2026-12-24-2000-claude-przyklad.md"
        env = {**self.env, "HOME": str(self.home)}
        # The interpreter comes from the config setup wrote, as in a real session.
        env.pop("BRAIN_MEMORY_PYTHON")

        def write(text: str) -> str:
            note.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [str(self.claude_post_script)],
                input=json.dumps(
                    {"tool_name": "Write", "tool_input": {"file_path": str(note)}}
                ),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            return result.stdout

        self.assertEqual(write(correct), "")
        feedback = write(correct.replace(summary, ""))
        self.assertTrue(feedback, "the hook stayed silent about a defective note")
        self.assertEqual(
            json.loads(feedback)["hookSpecificOutput"]["additionalContext"],
            f"FAIL sesja {note.name}: brak lub niepoprawne pole semantic_summary "
            "(oczekiwano non-empty string)",
        )

    def test_post_write_refuses_to_replace_unowned_script(self) -> None:
        post = self.claude_hook_script.with_name(
            "brain-memory-claude-session-post-write.sh"
        )
        post.parent.mkdir(parents=True)
        post.write_text("#!/bin/bash\nexit 0\n", encoding="utf-8")
        result = self.run_setup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(
            result.stderr.splitlines()[0],
            f"Błąd: {post} już istnieje, ale nie jest skryptem brain-memory. Nie nadpisuję go.",
        )
        self.assertEqual(post.read_text(encoding="utf-8"), "#!/bin/bash\nexit 0\n")

    # --- helpers -------------------------------------------------------------

    def run_setup(
        self, *, agents: str = "claude", apply: bool = True
    ) -> subprocess.CompletedProcess[str]:
        argv = [
            "bash",
            str(SETUP),
            "--vault",
            str(VAULT),
            "--agents",
            agents,
            "--skip-mcp",
            "--target-home",
            str(self.home),
        ]
        if apply:
            argv.append("--apply")
        return subprocess.run(
            argv, capture_output=True, text=True, check=False, env=self.env
        )

    def build_pyyaml_wheel(self) -> Path:
        wheel_dir = self.base / "wheels"
        wheel_dir.mkdir()
        wheel = wheel_dir / "PyYAML-6.0.3-py3-none-any.whl"
        package = Path(yaml.__file__).resolve().parent
        members: list[str] = []
        with zipfile.ZipFile(wheel, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for source in sorted(package.rglob("*.py")):
                member = (Path("yaml") / source.relative_to(package)).as_posix()
                archive.write(source, member)
                members.append(member)
            metadata = "PyYAML-6.0.3.dist-info"
            records = {
                f"{metadata}/METADATA": (
                    "Metadata-Version: 2.1\nName: PyYAML\nVersion: 6.0.3\n"
                ),
                f"{metadata}/WHEEL": (
                    "Wheel-Version: 1.0\nGenerator: brain-memory-test\n"
                    "Root-Is-Purelib: true\nTag: py3-none-any\n"
                ),
                f"{metadata}/top_level.txt": "yaml\n",
            }
            for member, content in records.items():
                archive.writestr(member, content)
                members.append(member)
            record = f"{metadata}/RECORD"
            archive.writestr(
                record,
                "".join(f"{member},,\n" for member in [*members, record]),
            )
        return wheel_dir

    def assert_session_quality_runs(self, env: dict[str, str]) -> None:
        """The retained interpreter still parses session notes in a later shell."""
        result = subprocess.run(
            [
                "bash",
                str(ROOT / "brain-memory/setup/doctor.sh"),
                "--target-home",
                str(self.home),
                "--session-quality",
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            sum(
                line.startswith("OK   sesje: sprawdzono ")
                for line in result.stdout.splitlines()
            ),
            1,
            result.stdout,
        )

    def test_setup_resolves_pyyaml_from_the_selected_portable_runtime(self) -> None:
        self.env["BRAIN_MEMORY_PYTHON"] = ISOLATED_YAML_PYTHON
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        config = json.loads(self.config_file.read_text(encoding="utf-8"))
        retained = config["brain_memory_session_quality_python"]
        self.assertTrue(Path(retained).is_absolute())

        later_env = dict(self.env)
        later_env.pop("BRAIN_MEMORY_PYTHON")
        self.assert_session_quality_runs(later_env)

    def test_inherited_yaml_is_not_admitted_and_private_runtime_survives_setup(
        self,
    ) -> None:
        bootstrap = self.base / "bootstrap"
        subprocess.run(
            [sys.executable, "-m", "venv", str(bootstrap)],
            check=True,
            capture_output=True,
            text=True,
        )
        inherited = self.base / "inherited"
        shutil.copytree(Path(yaml.__file__).resolve().parent, inherited / "yaml")
        bootstrap_python = bootstrap / "bin" / "python"
        self.env["BRAIN_MEMORY_PYTHON"] = str(bootstrap_python)
        self.env["PYTHONPATH"] = str(inherited)
        inherited_control = subprocess.run(
            [str(bootstrap_python), "-c", "import yaml"],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        isolated_control = subprocess.run(
            [str(bootstrap_python), "-I", "-c", "import yaml"],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(inherited_control.returncode, 0, inherited_control.stderr)
        self.assertNotEqual(isolated_control.returncode, 0)

        self.env["PIP_NO_INDEX"] = "1"
        self.env["PIP_FIND_LINKS"] = str(self.build_pyyaml_wheel())
        setup = self.run_setup()
        self.assertEqual(setup.returncode, 0, setup.stdout + setup.stderr)
        config = json.loads(self.config_file.read_text(encoding="utf-8"))
        runtime = Path(config["brain_memory_session_quality_python"])
        self.assertEqual(runtime, self.home / ".config/brain-memory/runtime/bin/python")
        self.assertTrue(runtime.is_file())

        later_env = dict(self.env)
        later_env.pop("BRAIN_MEMORY_PYTHON")
        later_env.pop("PYTHONPATH")
        self.assert_session_quality_runs(later_env)

    def test_missing_pyyaml_refuses_before_setup_writes(self) -> None:
        interpreter = self.base / "python-without-yaml"
        interpreter.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        interpreter.chmod(0o755)
        self.env["BRAIN_MEMORY_PYTHON"] = str(interpreter)
        before = tree_state(self.home)
        result = self.run_setup()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("PyYAML", result.stderr)
        self.assertIn("BRAIN_MEMORY_PYTHON", result.stderr)
        self.assertEqual(tree_state(self.home), before)

    def run_uninstall(
        self, *, agents: str = "claude", apply: bool = True
    ) -> subprocess.CompletedProcess[str]:
        argv = [
            "bash",
            str(UNINSTALL),
            "--agents",
            agents,
            "--target-home",
            str(self.home),
        ]
        if apply:
            argv.append("--apply")
        return subprocess.run(
            argv, capture_output=True, text=True, check=False, env=self.env
        )

    def assert_applied(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(
            result.returncode,
            0,
            f"apply should succeed; stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )

    @property
    def config_file(self) -> Path:
        return self.home / ".config" / "brain-memory" / "config.json"

    @property
    def claude_pointer(self) -> Path:
        return self.home / ".claude" / "CLAUDE.md"

    @property
    def claude_settings(self) -> Path:
        return self.home / ".claude" / "settings.json"

    @property
    def claude_hook_script(self) -> Path:
        return self.home / ".claude" / "hooks" / "brain-memory-claude-session-start.sh"

    @property
    def claude_post_script(self) -> Path:
        return self.claude_hook_script.with_name(
            "brain-memory-claude-session-post-write.sh"
        )

    @property
    def codex_pointer(self) -> Path:
        return self.home / ".codex" / "AGENTS.md"

    @property
    def codex_hooks_file(self) -> Path:
        return self.home / ".codex" / "hooks.json"

    @property
    def codex_hook_script(self) -> Path:
        return self.home / ".codex" / "hooks" / "brain-memory-codex-session-start.sh"

    def backups(self) -> list[Path]:
        return sorted(self.home.rglob("*.brain-memory-backup-*"))

    def session_start_commands(self, settings: dict[str, object]) -> list[str]:
        hooks = settings["hooks"]
        assert isinstance(hooks, dict)
        return [
            hook.get("command")
            for entry in hooks.get("SessionStart", [])
            for hook in entry.get("hooks", [])
        ]

    FOREIGN_CLAUDE_MD = "# Moje zasady\n\nZawsze odpowiadaj po polsku.\n"
    FOREIGN_AGENTS_MD = "# Reguły Codexa\n\nTego pliku nie wolno nadpisać.\n"

    def build_foreign_home(self) -> dict[Path, bytes]:
        """A home with user-owned content that every merge must preserve."""
        (self.home / ".claude" / "hooks").mkdir(parents=True)
        (self.home / ".codex" / "hooks").mkdir(parents=True)
        self.claude_pointer.write_text(self.FOREIGN_CLAUDE_MD, encoding="utf-8")
        self.codex_pointer.write_text(self.FOREIGN_AGENTS_MD, encoding="utf-8")
        self.claude_settings.write_text(
            json.dumps(
                {
                    "model": "opus",
                    "permissions": {"allow": ["Bash(ls:*)"]},
                    "hooks": {
                        "SessionStart": [
                            {
                                "hooks": [
                                    {
                                        "type": "command",
                                        "command": "/usr/local/bin/foreign-session-hook.sh",
                                    }
                                ]
                            }
                        ],
                        "PreToolUse": [
                            {
                                "matcher": "Bash",
                                "hooks": [
                                    {
                                        "type": "command",
                                        "command": "/usr/local/bin/foreign-guard.sh",
                                    }
                                ],
                            }
                        ],
                    },
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        self.codex_hooks_file.write_text(
            json.dumps(
                {
                    "hooks": {
                        "SessionStart": [
                            {
                                "matcher": "startup",
                                "hooks": [
                                    {
                                        "type": "command",
                                        "command": "/opt/foreign/codex-hook.sh",
                                    }
                                ],
                            }
                        ]
                    }
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return {
            path: path.read_bytes()
            for path in (
                self.claude_pointer,
                self.codex_pointer,
                self.claude_settings,
                self.codex_hooks_file,
            )
        }

    # --- exit codes (CR-19) --------------------------------------------------

    def test_successful_claude_only_apply_exits_zero(self) -> None:
        result = self.run_setup(agents="claude")
        self.assertIn("Setup zakończony", result.stdout)
        self.assert_applied(result)

    def test_codex_present_apply_exits_zero_and_keeps_the_hooks_reminder(self) -> None:
        result = self.run_setup(agents="codex,claude")
        self.assertIn("/hooks", result.stdout)
        self.assert_applied(result)

    def test_a_second_codex_apply_that_writes_no_hook_drops_the_hooks_reminder(
        self,
    ) -> None:
        def reminders(result: subprocess.CompletedProcess[str]) -> list[str]:
            return [
                line for line in result.stdout.splitlines() if line.endswith(" /hooks.")
            ]

        first = self.run_setup(agents="codex,claude")
        self.assert_applied(first)
        hooks_before = tree_state(self.home)[".codex/hooks.json"]
        self.assertEqual(len(reminders(first)), 1)

        second = self.run_setup(agents="codex,claude")
        self.assert_applied(second)
        self.assertEqual(tree_state(self.home)[".codex/hooks.json"], hooks_before)
        self.assertEqual(reminders(second), [])

    def test_dry_run_exits_zero_and_writes_nothing(self) -> None:
        result = self.run_setup(agents="claude", apply=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Tryb bez zapisu", result.stdout)
        self.assertEqual(tree_state(self.home), {}, "dry run must not touch the home")

    # --- fresh home (no configs) ---------------------------------------------

    def test_fresh_home_apply_installs_the_documented_tree(self) -> None:
        self.assert_applied(self.run_setup(agents="claude"))

        config = json.loads(self.config_file.read_text(encoding="utf-8"))
        self.assertEqual(config["schema_version"], 1)
        self.assertEqual(Path(config["vault_root"]).resolve(), VAULT.resolve())
        self.assertEqual(config["installed_agents"], ["claude"])
        self.assertFalse(config["mcp_configured"])

        script = self.claude_hook_script
        self.assertEqual(stat.S_IMODE(script.stat().st_mode), 0o700)
        self.assertIn(MANAGED_MARKER, script.read_text(encoding="utf-8"))

        settings = json.loads(self.claude_settings.read_text(encoding="utf-8"))
        self.assertIn(str(script), self.session_start_commands(settings))
        self.assertEqual(stat.S_IMODE(self.claude_settings.stat().st_mode), 0o600)

        pointer = self.claude_pointer.read_text(encoding="utf-8")
        self.assertIn(POINTER_START, pointer)
        self.assertIn(POINTER_END, pointer)
        self.assertIn(str(self.config_file), pointer)

        self.assertEqual(self.backups(), [], "a fresh home has nothing to back up")
        self.assertEqual(
            tree_state(self.decoy_home), {}, "only --target-home may change"
        )

    def test_second_apply_changes_nothing(self) -> None:
        self.assert_applied(self.run_setup(agents="codex,claude"))
        before = tree_state(self.home)
        self.assert_applied(self.run_setup(agents="codex,claude"))
        self.assertEqual(tree_state(self.home), before)
        self.assertEqual(self.backups(), [])

    # --- marked home (previous install present) ------------------------------

    def test_marked_home_refreshes_a_stale_managed_block_and_backs_it_up(self) -> None:
        self.assert_applied(self.run_setup(agents="claude"))
        stale = (
            "# Notatki użytkownika\n\nTa linia jest moja.\n\n"
            f"{POINTER_START}\nSTALE OLD MANAGED BLOCK\n{POINTER_END}\n\n"
            "Stopka użytkownika.\n"
        )
        self.claude_pointer.write_text(stale, encoding="utf-8")

        self.assert_applied(self.run_setup(agents="claude"))

        refreshed = self.claude_pointer.read_text(encoding="utf-8")
        self.assertTrue(refreshed.startswith("# Notatki użytkownika"))
        self.assertIn("Ta linia jest moja.", refreshed)
        self.assertIn("Stopka użytkownika.", refreshed)
        self.assertNotIn("STALE OLD MANAGED BLOCK", refreshed)
        self.assertIn("Wspólna pamięć operacyjna", refreshed)

        backups = [path for path in self.backups() if "CLAUDE.md" in path.name]
        self.assertEqual(len(backups), 1, self.backups())
        self.assertEqual(backups[0].read_text(encoding="utf-8"), stale)

    def session_texts(self, agent: str) -> tuple[str, str]:
        """What one new session receives: its hook context and its managed block."""
        script = (
            self.claude_hook_script if agent == "claude" else self.codex_hook_script
        )
        pointer = self.claude_pointer if agent == "claude" else self.codex_pointer
        hook = subprocess.run(
            [str(script)],
            capture_output=True,
            text=True,
            check=True,
            env={**self.env, "HOME": str(self.home)},
            stdin=subprocess.DEVNULL,
        )
        context = json.loads(hook.stdout)["hookSpecificOutput"]["additionalContext"]
        text = pointer.read_text(encoding="utf-8")
        self.assertEqual((text.count(POINTER_START), text.count(POINTER_END)), (1, 1))
        return context, text[text.index(POINTER_START) :].split(POINTER_END)[
            0
        ] + POINTER_END

    def test_hook_and_block_are_short_and_carry_no_retired_instruction(self) -> None:
        self.assert_applied(self.run_setup(agents="codex,claude"))
        for agent in ("claude", "codex"):
            with self.subTest(agent=agent):
                hook, block = self.session_texts(agent)
                self.assertEqual(
                    block.count(
                        "Gdy notatki nie da się zapisać, zgłoś to i podaj dokładną "
                        "przyczynę."
                    ),
                    1,
                )
                # A fixture path is longer than a real one; count typical paths.
                received = (hook + block).replace(str(self.home), "/Users/example")
                received = received.replace(str(VAULT), "/Users/example/vaults/brain")
                self.assertLessEqual(len(received), 2_000)
                self.assertEqual(
                    [
                        retired
                        for retired in (
                            "openclaw",
                            "bot/inbox",
                            "pipeline",
                            "slot admission",
                            "v3",
                            "session_contract",
                            "__index",
                        )
                        if retired in received.casefold()
                    ],
                    [],
                )

    def test_refresh_replaces_an_old_hook_and_block_instead_of_adding_a_second(
        self,
    ) -> None:
        self.assert_applied(self.run_setup(agents="codex,claude"))
        fresh = {agent: self.session_texts(agent) for agent in ("claude", "codex")}
        settings = {
            path: path.read_bytes()
            for path in (self.claude_settings, self.codex_hooks_file)
        }
        post = self.claude_post_script.read_bytes()
        for script, version in (
            (self.claude_hook_script, 4),
            (self.codex_hook_script, 4),
            (self.claude_post_script, 1),
        ):
            script.write_text(
                f"#!/bin/sh\n# brain-memory-managed: v{version}\necho STARY HOOK\n",
                encoding="utf-8",
            )
        for pointer in (self.claude_pointer, self.codex_pointer):
            pointer.write_text(
                f"Moja linia.\n\n{POINTER_START}\nSTARY BLOK\n{POINTER_END}\n",
                encoding="utf-8",
            )

        self.assert_applied(self.run_setup(agents="codex,claude"))

        for agent, expected in fresh.items():
            with self.subTest(agent=agent):
                self.assertEqual(self.session_texts(agent), expected)
        self.assertEqual(self.claude_post_script.read_bytes(), post)
        for path, before in settings.items():
            self.assertEqual(path.read_bytes(), before)
        for pointer in (self.claude_pointer, self.codex_pointer):
            text = pointer.read_text(encoding="utf-8")
            self.assertEqual(text.split(POINTER_START)[0], "Moja linia.\n\n")
            self.assertEqual(text.count("STARY"), 0)

    # --- foreign home (user content must survive) -----------------------------

    def test_foreign_home_user_content_survives_every_merge(self) -> None:
        originals = self.build_foreign_home()
        self.assert_applied(self.run_setup(agents="codex,claude"))

        claude_md = self.claude_pointer.read_text(encoding="utf-8")
        self.assertTrue(claude_md.startswith(self.FOREIGN_CLAUDE_MD))
        self.assertIn(POINTER_START, claude_md)
        agents_md = self.codex_pointer.read_text(encoding="utf-8")
        self.assertTrue(agents_md.startswith(self.FOREIGN_AGENTS_MD))
        self.assertIn(POINTER_START, agents_md)

        settings = json.loads(self.claude_settings.read_text(encoding="utf-8"))
        self.assertEqual(settings["model"], "opus")
        self.assertEqual(settings["permissions"], {"allow": ["Bash(ls:*)"]})
        hooks = settings["hooks"]
        self.assertEqual(
            hooks["PreToolUse"][0]["hooks"][0]["command"],
            "/usr/local/bin/foreign-guard.sh",
        )
        commands = self.session_start_commands(settings)
        self.assertIn("/usr/local/bin/foreign-session-hook.sh", commands)
        self.assertIn(str(self.claude_hook_script), commands)

        codex_hooks = json.loads(self.codex_hooks_file.read_text(encoding="utf-8"))
        codex_commands = [
            hook["command"]
            for entry in codex_hooks["hooks"]["SessionStart"]
            for hook in entry["hooks"]
        ]
        self.assertIn("/opt/foreign/codex-hook.sh", codex_commands)
        self.assertIn(str(self.codex_hook_script), codex_commands)

        for path, original in originals.items():
            with self.subTest(backup_of=path.name):
                matching = [
                    backup
                    for backup in self.backups()
                    if backup.name.startswith(f"{path.name}.brain-memory-backup-")
                ]
                self.assertEqual(len(matching), 1, f"expected one backup of {path}")
                self.assertEqual(matching[0].read_bytes(), original)

    def test_foreign_home_second_apply_is_idempotent(self) -> None:
        self.build_foreign_home()
        self.assert_applied(self.run_setup(agents="codex,claude"))
        before = tree_state(self.home)

        self.assert_applied(self.run_setup(agents="codex,claude"))

        self.assertEqual(tree_state(self.home), before)
        settings = json.loads(self.claude_settings.read_text(encoding="utf-8"))
        own = [
            command
            for command in self.session_start_commands(settings)
            if command == str(self.claude_hook_script)
        ]
        self.assertEqual(len(own), 1, "the managed handler must not duplicate")

    # --- inconsistent home (partial install) and refusal paths -----------------

    def test_refuses_a_foreign_file_at_the_managed_hook_path(self) -> None:
        self.claude_hook_script.parent.mkdir(parents=True)
        foreign = "#!/bin/bash\necho 'my own hook'\n"
        self.claude_hook_script.write_text(foreign, encoding="utf-8")

        result = self.run_setup(agents="claude")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("nie jest skryptem brain-memory", result.stderr)
        self.assertEqual(
            self.claude_hook_script.read_text(encoding="utf-8"),
            foreign,
            "the refused file must stay untouched",
        )

    def test_refuses_a_malformed_settings_json(self) -> None:
        self.claude_settings.parent.mkdir(parents=True)
        malformed = json.dumps({"hooks": {"SessionStart": {"not": "an array"}}})
        self.claude_settings.write_text(malformed, encoding="utf-8")

        result = self.run_setup(agents="claude")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Niepoprawny", result.stderr)
        self.assertEqual(self.claude_settings.read_text(encoding="utf-8"), malformed)
        self.assertEqual(
            [path for path in self.backups() if "settings.json" in path.name], []
        )
        # Zero backups were collected before this refusal (a fresh home has
        # nothing to back up yet): die() must print no extra line beyond the
        # one "Błąd:" line above.
        self.assertNotIn("Kopia zapasowa", result.stderr)

    def test_setup_doctor_and_uninstall_refuse_malformed_claude_hook_settings(
        self,
    ) -> None:
        self.assert_applied(self.run_setup(agents="claude"))
        original = self.claude_settings.read_text(encoding="utf-8")
        doctor = [
            "bash",
            str(ROOT / "brain-memory/setup/doctor.sh"),
            "--target-home",
            str(self.home),
        ]
        for malformed in (
            original + "{}",
            json.dumps({"hooks": False}),
            json.dumps({"hooks": {"SessionStart": None}}),
            json.dumps({"hooks": {"PostToolUse": False}}),
            json.dumps({"hooks": {"PostToolUse": [{"hooks": False}]}}),
        ):
            with self.subTest(settings=malformed):
                self.claude_settings.write_text(malformed, encoding="utf-8")
                diagnosis = subprocess.run(
                    doctor,
                    env=self.env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(diagnosis.returncode, 0)
                failures = {
                    line
                    for line in diagnosis.stdout.splitlines()
                    if line.startswith("FAIL ")
                }
                self.assertTrue(
                    failures
                    & {
                        "FAIL hook startu Claude'a: brak lub niepoprawny",
                        "FAIL handler PostToolUse Claude'a: brak lub niepoprawny",
                    },
                    diagnosis.stdout,
                )
                for apply in (
                    self.run_setup,
                    self.run_uninstall,
                ):
                    result = apply(agents="claude")
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertEqual(
                        self.claude_settings.read_text(encoding="utf-8"), malformed
                    )

    # --- CR-45: die() names every backup it collected before it -------------

    def test_die_names_every_backup_collected_before_it(self) -> None:
        self.assert_applied(self.run_setup(agents="claude"))

        # Edit the deployed hook script's content (keeping its marker line
        # intact) so the next apply's install_managed_script backs it up
        # before continuing — this must happen before the die() below.
        script = self.claude_hook_script
        script.write_text(
            script.read_text(encoding="utf-8") + "# local edit\n", encoding="utf-8"
        )
        # Malform settings.json so merge_claude_settings — which runs right
        # after install_managed_script for the claude branch — refuses.
        self.claude_settings.write_text(
            json.dumps({"hooks": {"SessionStart": {"not": "an array"}}}),
            encoding="utf-8",
        )

        result = self.run_setup(agents="claude")

        self.assertNotEqual(result.returncode, 0)
        backups = self.backups()
        self.assertTrue(backups, "expected at least one backup before the refusal")
        for backup in backups:
            with self.subTest(backup=backup.name):
                self.assertIn(str(backup), result.stderr)

    def test_refuses_an_unclosed_pointer_marker(self) -> None:
        self.claude_pointer.parent.mkdir(parents=True)
        broken = f"# Plik użytkownika\n\n{POINTER_START}\nbez domknięcia\n"
        self.claude_pointer.write_text(broken, encoding="utf-8")

        result = self.run_setup(agents="claude")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Niespójne markery", result.stderr)
        self.assertEqual(self.claude_pointer.read_text(encoding="utf-8"), broken)

    def test_refuses_a_duplicated_start_marker(self) -> None:
        self.claude_pointer.parent.mkdir(parents=True)
        broken = (
            f"{POINTER_START}\nstary blok\n{POINTER_END}\n\n"
            f"{POINTER_START}\ndrugi blok\n{POINTER_END}\n"
        )
        self.claude_pointer.write_text(broken, encoding="utf-8")

        result = self.run_setup(agents="claude")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Niespójne markery", result.stderr)
        self.assertEqual(self.claude_pointer.read_text(encoding="utf-8"), broken)

    # --- CR-25: uninstall.sh must accept what setup.sh just installed -------

    def test_setup_then_uninstall_round_trips_cleanly(self) -> None:
        """A script `setup.sh --apply` just installed must not be foreign to
        `uninstall.sh` — the exact residue `v[12]` left in `owned_script`
        while `doctor.sh`/`setup.sh` had already moved to the derived
        `v[0-9]+` pattern (both now read from the one `lib.sh` constant).
        """
        self.assert_applied(self.run_setup(agents="codex,claude"))
        codex_script = self.codex_hook_script
        claude_script = self.claude_hook_script
        self.assertTrue(codex_script.exists())
        self.assertTrue(claude_script.exists())

        result = self.run_uninstall(agents="codex,claude")

        self.assertEqual(
            result.returncode,
            0,
            f"uninstall should succeed; stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}",
        )
        self.assertFalse(
            codex_script.exists(), "the hook script setup installed must be gone"
        )
        self.assertFalse(
            claude_script.exists(), "the hook script setup installed must be gone"
        )
        self.assertEqual(
            tree_state(self.decoy_home), {}, "uninstall must only touch --target-home"
        )

    # --- partial migration ------------------------------------------------
    #
    # Both hooks used to resolve the vault with an either/or: read the shared
    # `plumbrule/config.json` if the FILE exists, otherwise the legacy one.
    # That file belongs to other skills too, so on a host carrying it without
    # the `brain_memory` namespace the legacy branch was never reached and the
    # hook died silently - memory switched off with no message anywhere.

    TEMPLATE_DIR = ROOT / "brain-memory" / "setup" / "templates"
    TEMPLATES = ("claude-session-start.sh", "codex-session-start.sh")

    def hook_home(
        self,
        *,
        shared: dict[str, object] | None,
        legacy: bool,
        legacy_vault: Path | None = None,
    ) -> Path:
        home = self.base / "hook-home"
        home.mkdir()
        if shared is not None:
            shared_dir = home / ".config" / "plumbrule"
            shared_dir.mkdir(parents=True)
            (shared_dir / "config.json").write_text(
                json.dumps(shared), encoding="utf-8"
            )
        if legacy:
            legacy_dir = home / ".config" / "brain-memory"
            legacy_dir.mkdir(parents=True)
            (legacy_dir / "config.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str(legacy_vault or VAULT),
                    }
                ),
                encoding="utf-8",
            )
        return home

    def spare_vault(self) -> Path:
        """A second, distinguishable vault, so precedence is observable."""
        vault = self.base / "spare-vault"
        (vault / "AI").mkdir(parents=True)
        (vault / "AI" / "__manifest.md").write_text("# spare\n", encoding="utf-8")
        return vault

    def run_template(
        self, template: str, home: Path
    ) -> subprocess.CompletedProcess[str]:
        env = dict(self.env)
        env["HOME"] = str(home)
        env.pop("XDG_CONFIG_HOME", None)
        return subprocess.run(
            ["bash", str(self.TEMPLATE_DIR / template)],
            capture_output=True,
            text=True,
            check=False,
            env=env,
            stdin=subprocess.DEVNULL,
        )

    def test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent(
        self,
    ) -> None:
        home = self.hook_home(shared={"skills_root": str(ROOT)}, legacy=True)
        before_home = tree_state(home)
        before_vault = tree_state(VAULT)
        before_decoy = tree_state(self.decoy_home)
        for template in self.TEMPLATES:
            with self.subTest(template=template):
                result = self.run_template(template, home)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                payload = json.loads(result.stdout)
                self.assertEqual(
                    payload["hookSpecificOutput"]["hookEventName"], "SessionStart"
                )
                self.assertIn(str(VAULT), result.stdout)
        # No hook ever writes: not to the vault, not to either config file.
        self.assertEqual(tree_state(home), before_home)
        self.assertEqual(tree_state(VAULT), before_vault)
        self.assertEqual(tree_state(self.decoy_home), before_decoy)

    def test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty(
        self,
    ) -> None:
        home = self.hook_home(shared={"skills_root": str(ROOT)}, legacy=False)
        shared_path = str(home / ".config" / "plumbrule" / "config.json")
        before_home = tree_state(home)
        before_decoy = tree_state(self.decoy_home)
        for template in self.TEMPLATES:
            with self.subTest(template=template):
                result = self.run_template(template, home)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "")
                lines = [line for line in result.stderr.splitlines() if line.strip()]
                self.assertEqual(len(lines), 1, result.stderr)
                self.assertIn(shared_path, lines[0])
                self.assertIn("brain_memory.vault_root", lines[0])
        self.assertEqual(tree_state(home), before_home)
        self.assertEqual(tree_state(self.decoy_home), before_decoy)

    def test_hooks_stay_silent_on_a_host_with_no_config_file_at_all(self) -> None:
        # An uninstalled host is not a partial migration: no diagnostic.
        home = self.hook_home(shared=None, legacy=False)
        before_home = tree_state(home)
        before_decoy = tree_state(self.decoy_home)
        for template in self.TEMPLATES:
            with self.subTest(template=template):
                result = self.run_template(template, home)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr, "")
        self.assertEqual(tree_state(home), before_home)
        self.assertEqual(tree_state(self.decoy_home), before_decoy)

    def test_hooks_emit_no_diagnostic_after_a_real_migration(self) -> None:
        # A real migration is the one that writes the `brain_memory` namespace,
        # which needs an explicit --profile; `run_setup` deliberately does not
        # choose a transport, so this test spells the invocation out.
        setup = subprocess.run(
            [
                "bash",
                str(SETUP),
                "--vault",
                str(VAULT),
                "--agents",
                "claude",
                "--profile",
                "local_stdio",
                "--local-server",
                "/Users/example/.openclaw/workspace/python/openclaw_runtime/mcp/ssh_memory_server.py",
                "--skip-mcp",
                "--target-home",
                str(self.home),
                "--apply",
            ],
            capture_output=True,
            text=True,
            check=False,
            env=self.env,
        )
        self.assertEqual(setup.returncode, 0, setup.stdout + setup.stderr)
        self.assertIsNotNone(
            json.loads(
                (self.home / ".config/plumbrule/config.json").read_text(
                    encoding="utf-8"
                )
            ).get("brain_memory"),
            "the migration must write the namespace this test depends on",
        )
        doctor = subprocess.run(
            [
                "bash",
                str(ROOT / "brain-memory" / "setup" / "doctor.sh"),
                "--target-home",
                str(self.home),
            ],
            capture_output=True,
            text=True,
            check=False,
            env=self.env,
        )
        # A migrated home takes the namespaced path: the legacy nudge, which is
        # the fallback's own marker, must not appear.
        self.assertNotIn("legacy config nie wybiera transportu", doctor.stdout)
        self.assertIn(f"vault: {VAULT}", doctor.stdout, doctor.stdout)
        before_decoy = tree_state(self.decoy_home)
        for template in self.TEMPLATES:
            with self.subTest(template=template):
                result = self.run_template(template, self.home)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                payload = json.loads(result.stdout)
                self.assertEqual(
                    payload["hookSpecificOutput"]["hookEventName"], "SessionStart"
                )
        self.assertEqual(tree_state(self.decoy_home), before_decoy)

    def test_no_template_resolves_the_vault_with_an_either_or_branch(self) -> None:
        # The defect's exact shape: an `else` arm reached only when the shared
        # config FILE is missing. Resolution must be a sequence instead.
        for template in self.TEMPLATES:
            text = (self.TEMPLATE_DIR / template).read_text(encoding="utf-8")
            with self.subTest(template=template):
                self.assertNotIn('"$CONFIG_FILE" 2>/dev/null)" || exit 0', text)
                self.assertIn("LEGACY_CONFIG_FILE", text)
        codex = (self.TEMPLATE_DIR / "codex-session-start.sh").read_text(
            encoding="utf-8"
        )
        # POSIX only: the Codex hook runs under /bin/sh.
        self.assertTrue(codex.startswith("#!/bin/sh\n"), codex[:20])
        self.assertNotIn("[[", codex)
        # A sequence has an order, and reading the source cannot show it. Drive
        # a fixture home where BOTH configs resolve, to different vaults: the
        # namespaced shared config is the first step, so it must win. An
        # either/or inverted into "legacy last wins" reads identically in the
        # source and only shows up here.
        spare = self.spare_vault()
        home = self.hook_home(
            shared={
                "skills_root": str(ROOT),
                "brain_memory": {"vault_root": str(VAULT)},
            },
            legacy=True,
            legacy_vault=spare,
        )
        before_decoy = tree_state(self.decoy_home)
        for template in self.TEMPLATES:
            with self.subTest(template=template, stage="precedence"):
                result = self.run_template(template, home)
                self.assertEqual(result.returncode, 0, result.stderr)
                context = json.loads(result.stdout)["hookSpecificOutput"][
                    "additionalContext"
                ]
                self.assertIn(str(VAULT), context)
                self.assertNotIn(str(spare), context)
        self.assertEqual(tree_state(self.decoy_home), before_decoy)


if __name__ == "__main__":
    unittest.main()


class SelectiveSessionNoteContractTests(unittest.TestCase):
    """Every writer prompt applies the vault's selective note gate.

    A configured vault is only the destination. A decision, non-obvious outcome
    or provenance that cannot be recovered from the artifact qualifies the task;
    purely executional work recoverable from its artifacts does not. Once the
    gate passes, the task gets exactly one receipt.

    Three surfaces carry the rule and must not drift apart: the two skills and the
    managed block `setup.sh` injects into `~/.claude/CLAUDE.md` and
    `~/.codex/AGENTS.md`. The two `SessionStart` hooks only point at that block.
    """

    SKILLS = {
        "session-wrap-up": (
            "**Qualification — decide before writing.**",
            "Write exactly one session note for a qualifying top-level task",
            "a decision, settled direction, preference or correction;",
            "a non-obvious outcome or a failure whose reason would save later investigation;",
            "provenance or context the next session needs",
            "Purely executional changes whose result and context are recoverable "
            "from the artifacts produce no note.",
        ),
        "brain-memory": (
            "**Qualification gate.**",
            "Each qualifying top-level task produces exactly one note.",
            "Decisions, non-obvious outcomes, useful failure reasons, preferences "
            "and needed provenance qualify.",
            "Purely executional changes whose result and context are recoverable "
            "from the artifacts produce no note.",
        ),
    }
    RUNTIME_RULES = (
        "kwalifikującego się zadania",
        "gdy zapadła decyzja lub korekta",
        "powstał nieoczywisty wynik",
        "potrzebuje provenance",
        "nie odzyska z samego artefaktu",
        "zapisz dokładnie jedną notatkę",
        "Czysto wykonawcza zmiana",
        "nie tworzy notatki",
    )
    # A hook states this rule only in a comment beside the guard that silences it.
    DELEGATED_SESSION_RULE = (
        "Sesja uruchomiona z briefem writera lub stage'a Plumbrule nie czyta vaulta "
        "ani nie zapisuje notatki sesyjnej; koordynator cyklu jest właścicielem "
        "pamięci."
    )
    # The guard block however its condition is spelled: the `if` line naming the
    # variable through its `fi`.
    DELEGATED_SESSION_GUARD = re.compile(
        r"^if [^\n]*PLUMBRULE_DELEGATED_SESSION[^\n]*\n(?:[^\n]*\n)*?fi\n",
        re.MULTILINE,
    )

    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    @staticmethod
    def normalized(text: str) -> str:
        return " ".join(text.split())

    def test_both_skills_state_the_selective_gate(self) -> None:
        for skill, required in self.SKILLS.items():
            text = self.normalized(self.read(f"{skill}/SKILL.md"))
            for phrase in required:
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)

    @assertion_subject("prose-contract")
    def test_both_skills_decide_the_length_only_after_qualification(self) -> None:
        for skill in self.SKILLS:
            text = self.normalized(self.read(f"{skill}/SKILL.md"))
            with self.subTest(skill=skill):
                self.assertIn(
                    "Decide how much it says only after the qualification gate", text
                )

    @assertion_subject("prose-contract")
    def test_the_injected_pointer_block_applies_the_selective_gate(self) -> None:
        setup = self.read("brain-memory/setup/setup.sh")
        block = setup[setup.index(POINTER_START) : setup.index(POINTER_END)]
        for required in self.RUNTIME_RULES:
            with self.subTest(required=required):
                self.assertIn(required, block)
        # The selective gate must not cost the other rules of the block: local
        # receipt routing, concise notes and the live/deploy boundary.
        for kept in (
            "bezpośrednio lokalnie",
            "nie kopiuj treści artefaktu ani streamu",
            "granicę live/deploy",
        ):
            with self.subTest(kept=kept):
                self.assertIn(kept, block)

    @assertion_subject("prose-contract")
    def test_both_session_start_hooks_point_at_the_block_and_repeat_no_rule(
        self,
    ) -> None:
        setup = self.read("brain-memory/setup/setup.sh")
        heading = setup[setup.index(POINTER_START) :].splitlines()[1]
        for template in ("claude-session-start.sh", "codex-session-start.sh"):
            text = self.read(f"brain-memory/setup/templates/{template}")
            with self.subTest(template=template):
                self.assertEqual(
                    [rule for rule in self.RUNTIME_RULES if rule in text], []
                )
                self.assertIn(heading.removeprefix("## "), text)
                self.assertIn("skillu brain-memory", text)
                self.assertIn("# brain-memory-managed: v5", text)

    @assertion_subject("prose-contract")
    def test_the_block_and_both_hooks_state_the_delegated_session_rule(self) -> None:
        setup = self.read("brain-memory/setup/setup.sh")
        block = setup[setup.index(POINTER_START) : setup.index(POINTER_END)]
        self.assertIn(self.DELEGATED_SESSION_RULE, block)
        for template in ("claude-session-start.sh", "codex-session-start.sh"):
            text = self.read(f"brain-memory/setup/templates/{template}")
            with self.subTest(template=template):
                self.assertIn(self.DELEGATED_SESSION_RULE, text)
                # The guard runs before the hook resolves any config or vault path.
                guard = self.DELEGATED_SESSION_GUARD.search(text)
                self.assertIsNotNone(guard)
                self.assertLess(guard.start(), text.index("CONFIG_DIR="))

    def test_a_delegated_writer_or_stage_session_writes_no_session_note(self) -> None:
        with tempfile.TemporaryDirectory(prefix="delegated-session-hook-") as temporary:
            root = Path(temporary)
            home = root / "home"
            vault = root / "vault"
            (vault / "AI").mkdir(parents=True)
            (vault / "AI" / "__manifest.md").write_text("# fixture\n", encoding="utf-8")
            config = home / ".config" / "plumbrule" / "config.json"
            config.parent.mkdir(parents=True)
            config.write_text(
                json.dumps({"brain_memory": {"vault_root": str(vault)}}),
                encoding="utf-8",
            )
            base_env = dict(os.environ)
            base_env["HOME"] = str(home)
            base_env.pop("XDG_CONFIG_HOME", None)
            base_env.pop("PLUMBRULE_DELEGATED_SESSION", None)
            vault_before = tree_state(vault / "AI")

            for template in ("claude-session-start.sh", "codex-session-start.sh"):
                with self.subTest(template=template):
                    # The undelegated baseline is this hook without its guard, so the
                    # comparison follows any later intended change to its context.
                    source = self.read(f"brain-memory/setup/templates/{template}")
                    unguarded, guards = self.DELEGATED_SESSION_GUARD.subn("", source)
                    self.assertEqual(guards, 1)
                    baseline_script = root / f"before-{template}"
                    baseline_script.write_text(unguarded, encoding="utf-8")
                    before = subprocess.run(
                        ["bash", str(baseline_script)],
                        capture_output=True,
                        text=True,
                        check=False,
                        env=base_env,
                        stdin=subprocess.DEVNULL,
                    )
                    normal = subprocess.run(
                        ["bash", str(ROOT / "brain-memory/setup/templates" / template)],
                        capture_output=True,
                        text=True,
                        check=False,
                        env=base_env,
                        stdin=subprocess.DEVNULL,
                    )
                    self.assertEqual(normal.returncode, 0, normal.stderr)
                    self.assertTrue(normal.stdout)
                    self.assertEqual(normal.stderr, "")
                    self.assertEqual(
                        (normal.returncode, normal.stdout, normal.stderr),
                        (before.returncode, before.stdout, before.stderr),
                    )

                    delegated_env = dict(base_env)
                    delegated_env["PLUMBRULE_DELEGATED_SESSION"] = "1"
                    delegated = subprocess.run(
                        ["bash", str(ROOT / "brain-memory/setup/templates" / template)],
                        capture_output=True,
                        text=True,
                        check=False,
                        env=delegated_env,
                        stdin=subprocess.DEVNULL,
                    )
                    self.assertEqual(delegated.returncode, 0, delegated.stderr)
                    self.assertEqual((delegated.stdout, delegated.stderr), ("", ""))
                    self.assertEqual(tree_state(vault / "AI"), vault_before)
            self.assertFalse((vault / "AI" / "Sessions").exists())

    def test_the_template_marker_matches_the_pattern_lib_sh_defines(self) -> None:
        # Both sides are derived, not hand-typed: MANAGED_MARKER comes from
        # the template file, LIB_MARKER_PATTERN from lib.sh's own text — no
        # version number is spelled out anywhere in this test body.
        self.assertRegex(MANAGED_MARKER, LIB_MARKER_PATTERN)

    @assertion_subject("prose-contract")
    def test_the_marker_check_is_derived_rather_than_pinned_to_one_version(
        self,
    ) -> None:
        lib = self.read("brain-memory/setup/lib.sh")
        self.assertIn("BRAIN_MEMORY_MARKER_PATTERN=", lib)
        self.assertIn("^# brain-memory-managed: v[0-9]+$", lib)

        scripts = tracked_setup_scripts()
        # doctor.sh, setup.sh, uninstall.sh today; grows the day a fourth
        # script is added to the directory.
        self.assertGreaterEqual(len(scripts), 3, scripts)
        for script in scripts:
            text = script.read_text(encoding="utf-8")
            with self.subTest(script=script.name):
                # Each references the one lib.sh constant instead of
                # carrying its own copy of the regex ...
                self.assertIn("BRAIN_MEMORY_MARKER_PATTERN", text)
                # ... so none of them can carry a pinned-version residue,
                # inline or otherwise, ever again.
                for pinned in ("v[12]", "brain-memory-managed"):
                    with self.subTest(pinned=pinned):
                        self.assertNotIn(pinned, text)
