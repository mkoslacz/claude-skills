"""Account-free subprocess protocol evidence; never a real model or sandbox proof."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from tools import codex_runtime, launch_preconditions


def codex_runtime_fixture(directory: Path, *, version: str = "0.157.1") -> Path:
    """Fresh stdio fixture with observable argv, RPC and native rollout files.

    TERMINAL_FIXTURE_RESULT optionally names a UTF-8 final-message file. Tests may
    supply CODEX_FIXTURE_PAGES as a JSON file of model/list pages and override the
    initialize identity with CODEX_FIXTURE_SERVER_VERSION and its userAgent shape with
    CODEX_FIXTURE_USER_AGENT, where `{version}` names that version. CODEX_FIXTURE_TOOLS
    names JSON item/tool/call parameter objects sent before completion. No model executes.
    """
    directory.mkdir(parents=True, exist_ok=True)
    binary = directory / "codex"
    binary.write_text(
        f"#!{sys.executable}\nVERSION={version!r}\n"
        + r"""import json, os, pathlib, sys, time
if sys.argv[1:] == ["--version"]:
    print("codex-cli " + VERSION)
    raise SystemExit(0)
root = pathlib.Path(__file__).resolve().parent
(root / "fresh-argv.json").write_text(json.dumps(sys.argv))
rollout = root / "rollout.jsonl"
trace = root / "fresh-messages.jsonl"
page_path = os.environ.get("CODEX_FIXTURE_PAGES")
pages = json.loads(pathlib.Path(page_path).read_text()) if page_path else [{"data": [{"model":model,"supportedReasoningEfforts":[{"reasoningEffort":effort} for effort in (["low","medium","high","xhigh","max"] if model.endswith("luna") else ["low","medium","high","xhigh","max","ultra"])]} for model in ["gpt-6.3-astra","gpt-6.2-sol","gpt-6.1-terra","gpt-6.1-sol","gpt-6-luna","gpt-6-astra"]],"nextCursor":None}]
thread = {"id":"thread-fixture", "path":str(rollout), "status":{"type":"idle"}}
def send(value):
    print(json.dumps(value), flush=True)
for line in sys.stdin:
    message = json.loads(line)
    with trace.open("a") as stream: stream.write(json.dumps(message)+"\n")
    method = message.get("method")
    if method == "initialized": continue
    params = message.get("params", {})
    result = {}
    if method == "initialize":
        result = {"userAgent":os.environ.get("CODEX_FIXTURE_USER_AGENT", "Codex Desktop/{version} (fixture)").replace("{version}", os.environ.get("CODEX_FIXTURE_SERVER_VERSION", VERSION))}
    elif method == "model/list": result = pages.pop(0)
    elif method == "thread/start":
        thread.update(params)
        rollout.write_text(json.dumps({"type":"session_meta","timestamp":"2099-01-01T00:00:00Z","payload":{"id":"thread-fixture"}})+"\n")
        result = {"thread":thread}
    elif method == "thread/read": result = {"thread":thread}
    elif method == "thread/list": result = {"data":[], "nextCursor":None}
    elif method == "turn/start":
        final_path = os.environ.get("TERMINAL_FIXTURE_RESULT")
        text = pathlib.Path(final_path).read_text() if final_path else "fixture completed"
        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"turn_context","timestamp":"2099-01-01T00:00:01Z","payload":{"model":params["model"],"effort":params["effort"]}})+"\n")
        tools_path = os.environ.get("CODEX_FIXTURE_TOOLS")
        calls = json.loads(pathlib.Path(tools_path).read_text()) if tools_path else []
        for index, tool_params in enumerate(calls):
            tool_params = {"threadId":"thread-fixture", "turnId":"turn-fixture", "callId":f"call-{index}", **tool_params}
            send({"id":f"tool-{index}", "method":"item/tool/call", "params":tool_params})
            response = json.loads(next(sys.stdin))
            with trace.open("a") as stream: stream.write(json.dumps(response)+"\n")
        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"event_msg","timestamp":"2099-01-01T00:00:02Z","payload":{"type":"task_complete","last_agent_message":text}})+"\n")
        send({"method":"turn/completed","params":{"threadId":"thread-fixture","turn":{"id":"turn-fixture","status":"completed"}}})
        result = {"turn":{"id":"turn-fixture","status":"inProgress"}}
    elif method == "fixture/tool":
        send({"id":"tool-request","method":"item/tool/call","params":{"argument":"fixture"}})
        response = json.loads(next(sys.stdin))
        result = {"response":response}
    elif method == "fixture/error":
        send({"id":message["id"],"error":{"message":"fixture refusal"}})
        continue
    elif method == "fixture/wait":
        time.sleep(5)
    elif method == "fixture/malformed":
        send([])
        continue
    elif method == "fixture/nonobject":
        send({"id":message["id"],"result":[]})
        continue
    send({"id":message["id"],"result":result})
"""
    )
    binary.chmod(0o755)
    return binary


def failed_codex_version_fixture(
    directory: Path, *, stderr: str, exit_code: int
) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    binary = directory / "codex"
    binary.write_text(
        f"#!{sys.executable}\n"
        "import sys\n"
        f"sys.stderr.write({stderr!r})\n"
        f"raise SystemExit({exit_code})\n"
    )
    binary.chmod(0o755)
    return binary


class FreshRuntimeTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.binary = codex_runtime_fixture(self.root)

    def test_turn_input_limit_accepts_the_limit_and_refuses_the_next_character(
        self,
    ) -> None:
        self.assertIsNone(codex_runtime.require_turn_input("x" * 1_048_576))
        with self.assertRaisesRegex(
            ValueError,
            r"^CODEX_INPUT_TOO_LARGE: 1048577 characters exceed the app-server turn input limit 1048576; no thread was started$",
        ):
            codex_runtime.require_turn_input("x" * 1_048_577)

    def test_turn_start_rearms_the_owner_deadline_after_preparation(self) -> None:
        client = object.__new__(codex_runtime.FreshAppServer)
        client.serial = 0
        client.timeout = 7200.0
        client.deadline = 1.0
        client.send = lambda message: None
        client.receive = lambda: {"id": 1, "result": {"turn": {"id": "turn"}}}
        with patch("tools.codex_runtime.time.monotonic", return_value=699.0):
            client.request("turn/start", {"threadId": "thread"})
            self.assertEqual(7200, client.deadline - time.monotonic())

    def test_catalogue_is_complete_and_bound_to_same_owned_process(self) -> None:
        pages = self.root / "pages.json"
        pages.write_text(
            json.dumps(
                [
                    {"data": [{"model": "first"}], "nextCursor": "page-2"},
                    {"data": [{"model": "second"}], "nextCursor": None},
                ]
            )
        )
        log = io.StringIO()
        with (
            patch.dict(os.environ, {"CODEX_FIXTURE_PAGES": str(pages)}),
            closing(codex_runtime.FreshAppServer(self.binary, 5, log)) as client,
        ):
            client.initialize()
            catalogue = client.collect_catalogue()
            codex_runtime.require_catalogue_runtime(
                catalogue, client.runtime_identity()
            )
            self.assertEqual(
                ["first", "second"], [row["model"] for row in catalogue["data"]]
            )
            self.assertEqual(2, catalogue["pages"])
            self.assertEqual(
                "codex-cli 0.157.1", catalogue["runtime"]["server_version"]
            )
            runtime = client.runtime_identity()
        self.assertIsNotNone(client.process.poll())
        replies = [json.loads(line) for line in log.getvalue().splitlines()]
        self.assertEqual(
            replies[0]["result"]["userAgent"], runtime["server_user_agent"]
        )
        messages = [
            json.loads(line)
            for line in (self.root / "fresh-messages.jsonl").read_text().splitlines()
        ]
        self.assertTrue(
            all(
                row["params"]["includeHidden"]
                for row in messages
                if row.get("method") == "model/list"
            )
        )
        with closing(codex_runtime.FreshAppServer(self.binary, 5)) as second:
            second.initialize()
            self.assertNotEqual(
                runtime["process_nonce"], second.runtime_identity()["process_nonce"]
            )
            with self.assertRaisesRegex(ValueError, "CODEX_CATALOGUE_RUNTIME"):
                codex_runtime.require_catalogue_runtime(
                    catalogue, second.runtime_identity()
                )

    def test_running_server_version_must_match_launcher(self) -> None:
        with (
            patch.dict(os.environ, {"CODEX_FIXTURE_SERVER_VERSION": "0.154.0"}),
            closing(codex_runtime.FreshAppServer(self.binary, 5)) as client,
            self.assertRaisesRegex(ValueError, "CODEX_RUNTIME_CHANGED"),
        ):
            client.initialize()

    def test_a_host_without_an_originator_override_names_this_client(self) -> None:
        measured = "plumbrule/{version} (Mac OS 15.7.7; x86_64) tmux-256color (plumbrule; 1.0.0)"
        with (
            patch.dict(os.environ, {"CODEX_FIXTURE_USER_AGENT": measured}),
            closing(codex_runtime.FreshAppServer(self.binary, 5)) as client,
        ):
            client.initialize()
            identity = client.runtime_identity()
        self.assertEqual("codex-cli 0.157.1", identity["server_version"])
        self.assertEqual(
            "plumbrule/0.157.1 (Mac OS 15.7.7; x86_64) tmux-256color (plumbrule; 1.0.0)",
            identity["server_user_agent"],
        )
        for environment, refusal in (
            (
                {
                    "CODEX_FIXTURE_USER_AGENT": measured,
                    "CODEX_FIXTURE_SERVER_VERSION": "0.157.2",
                },
                "CODEX_RUNTIME_CHANGED",
            ),
            (
                {
                    "CODEX_FIXTURE_USER_AGENT": "otherclient/{version} (plumbrule; 1.0.0)"
                },
                "CODEX_RUNTIME_IDENTITY_UNAVAILABLE",
            ),
        ):
            with (
                self.subTest(environment=environment),
                patch.dict(os.environ, environment),
                closing(codex_runtime.FreshAppServer(self.binary, 5)) as client,
                self.assertRaisesRegex(ValueError, refusal),
            ):
                client.initialize()

    def test_a_prerelease_identity_is_compared_whole(self) -> None:
        # Measured 2026-10-24: the ChatGPT.app bundled codex-cli prints
        # `codex-cli 0.162.0-alpha.2` and its server names
        # `plumbrule/0.162.0-alpha.2 (...)`; a core-only capture refused that one
        # binary and admitted a release launcher beside a prerelease server.
        measured = "plumbrule/{version} (Mac OS 15.7.7; x86_64) Apple_Terminal (plumbrule; 1.0.0)"
        for launcher, server, refusal in (
            ("0.162.0-alpha.2", "0.162.0-alpha.2", None),
            ("0.162.0+build.7", "0.162.0+build.7", None),
            ("0.162.0-alpha.2", "0.162.0-alpha.3", "CODEX_RUNTIME_CHANGED"),
            ("0.162.0-alpha.2", "0.162.0", "CODEX_RUNTIME_CHANGED"),
            ("0.162.0", "0.162.0-alpha.2", "CODEX_RUNTIME_CHANGED"),
        ):
            binary = codex_runtime_fixture(
                self.root / f"{launcher}-{server}", version=launcher
            )
            environment = {
                "CODEX_FIXTURE_USER_AGENT": measured,
                "CODEX_FIXTURE_SERVER_VERSION": server,
            }
            with (
                self.subTest(launcher=launcher, server=server),
                patch.dict(os.environ, environment),
                closing(codex_runtime.FreshAppServer(binary, 5)) as client,
            ):
                if refusal is not None:
                    with self.assertRaisesRegex(ValueError, refusal):
                        client.initialize()
                    continue
                client.initialize()
                identity = client.runtime_identity()
                self.assertEqual(f"codex-cli {launcher}", identity["version"])
                self.assertEqual(identity["version"], identity["server_version"])

    def test_wrong_installation_and_unbound_historical_catalogue_refuse(self) -> None:
        with closing(codex_runtime.FreshAppServer(self.binary, 5)) as client:
            with self.assertRaisesRegex(ValueError, "initialize first"):
                client.collect_catalogue()
            client.initialize()
            catalogue = client.collect_catalogue()
            identity = client.runtime_identity()
            for mutation in (
                {},
                {**identity, "binary": "/old/bin/codex"},
                {**identity, "version": "codex-cli 0.154.0"},
            ):
                with (
                    self.subTest(runtime=mutation),
                    self.assertRaisesRegex(ValueError, "CODEX_CATALOGUE_RUNTIME"),
                ):
                    codex_runtime.require_catalogue_runtime(catalogue, mutation)
            launch_preconditions.codex_preflight(
                identity["version"], catalogue, "gpt-6.1-sol", "ultra"
            )
            for pair in (("missing", "max"), ("gpt-6-luna", "ultra")):
                with self.assertRaisesRegex(ValueError, "DELEGATED_MODEL_UNREACHABLE"):
                    launch_preconditions.codex_preflight(
                        identity["version"], catalogue, *pair
                    )

    def test_server_requests_are_refused_or_explicitly_handled(self) -> None:
        with closing(codex_runtime.FreshAppServer(self.binary, 5)) as client:
            client.initialize()
            self.assertIn("error", client.request("fixture/tool", {})["response"])
            client.on_request = lambda method, params: {"accepted": params["argument"]}
            self.assertEqual(
                {"accepted": "fixture"},
                client.request("fixture/tool", {})["response"]["result"],
            )

            def refuse(method, params):
                raise ValueError("bad tool")

            client.on_request = refuse
            self.assertIn(
                "bad tool",
                client.request("fixture/tool", {})["response"]["error"]["message"],
            )

    def test_rpc_protocol_errors_and_timeout_are_bounded(self) -> None:
        for method, error in (
            ("fixture/error", "CODEX_RUNTIME_RPC"),
            ("fixture/nonobject", "CODEX_RUNTIME_PROTOCOL"),
            ("fixture/malformed", "CODEX_RUNTIME_PROTOCOL"),
            ("fixture/wait", "CODEX_RUNTIME_TIMEOUT"),
        ):
            with (
                self.subTest(method=method),
                closing(codex_runtime.FreshAppServer(self.binary, 5)) as client,
            ):
                client.initialize()
                if method == "fixture/wait":
                    # Bound the stalled request, not Python fixture startup.
                    client.deadline = time.monotonic() + 0.2
                with self.assertRaisesRegex(ValueError, error):
                    client.request(method, {})
        with self.assertRaisesRegex(ValueError, "CODEX_RUNTIME_BOUND"):
            codex_runtime.FreshAppServer(self.binary, 0)

    def test_invalid_pagination_is_not_partial_availability(self) -> None:
        for data in (
            [{"data": [], "nextCursor": "same"}] * 2,
            [{"data": [None], "nextCursor": None}],
        ):
            pages = self.root / "pages.json"
            pages.write_text(json.dumps(data))
            with (
                patch.dict(os.environ, {"CODEX_FIXTURE_PAGES": str(pages)}),
                closing(codex_runtime.FreshAppServer(self.binary, 5)) as client,
            ):
                client.initialize()
                with self.assertRaisesRegex(ValueError, "CODEX_CATALOGUE_RUNTIME"):
                    client.collect_catalogue()


class RuntimeSelectionTests(unittest.TestCase):
    def test_failed_version_probe_includes_exit_and_first_stderr_line(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            binary = failed_codex_version_fixture(
                Path(directory), stderr="dyld[1]: x\nsecond line\n", exit_code=134
            )
            with self.assertRaises(ValueError) as raised:
                launch_preconditions.installed_codex_version(binary)

        self.assertTrue(str(raised.exception).endswith("(exit 134: dyld[1]: x)"))

    def test_failed_version_probe_without_stderr_says_no_stderr(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            binary = failed_codex_version_fixture(
                Path(directory), stderr="", exit_code=9
            )
            with self.assertRaises(ValueError) as raised:
                launch_preconditions.installed_codex_version(binary)

        self.assertTrue(str(raised.exception).endswith("(exit 9: no stderr)"))

    def test_unreadable_candidate_refusal_names_path_and_diagnostic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            message = "dyld[1]: Library not loaded: /usr/lib/libexample.dylib"
            candidate = failed_codex_version_fixture(
                root / "npm", stderr=f"{message}\n", exit_code=134
            )
            with (
                patch.dict(
                    os.environ,
                    {
                        "PATH": str(candidate.parent),
                        "CODEX_HOME": str(root / "codex-home"),
                        "PLUMBRULE_CODEX_BINARY": "",
                    },
                ),
                self.assertRaises(ValueError) as raised,
            ):
                launch_preconditions.resolved_codex_path()

        self.assertEqual(
            str(raised.exception),
            "CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation"
            f"; {candidate.resolve()}: DELEGATED_MODEL_UNREACHABLE: "
            "installed codex-cli version is unreadable "
            f"(exit 134: {message})",
        )

    def test_older_candidate_is_selected_after_newer_candidate_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            failed_codex_version_fixture(
                root / "npm", stderr="dyld[1]: Library not loaded\n", exit_code=134
            )
            older = codex_runtime_fixture(
                root / "packages/standalone/current/bin", version="0.154.0"
            )
            with patch.dict(
                os.environ,
                {
                    "PATH": os.pathsep.join((str(root / "npm"), str(older.parent))),
                    "CODEX_HOME": str(root),
                    "PLUMBRULE_CODEX_BINARY": "",
                },
            ):
                self.assertEqual(
                    older.resolve(), launch_preconditions.resolved_codex_path()
                )

    def test_no_candidates_keeps_bare_refusal(self) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(
                os.environ,
                {
                    "PATH": str(Path(launch_preconditions.__file__).parent),
                    "CODEX_HOME": directory,
                    "PLUMBRULE_CODEX_BINARY": "",
                },
            ),
            self.assertRaises(ValueError) as raised,
        ):
            launch_preconditions.resolved_codex_path()

        self.assertEqual(
            str(raised.exception),
            "CODEX_RUNTIME_UNAVAILABLE: no executable Codex installation",
        )

    def test_newer_npm_candidate_wins_over_stale_standalone_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = codex_runtime_fixture(
                root / "packages/standalone/current/bin", version="0.154.0"
            )
            new = codex_runtime_fixture(root / "npm", version="0.157.1")
            with patch.dict(
                os.environ,
                {
                    "PATH": os.pathsep.join((str(old.parent), str(new.parent))),
                    "CODEX_HOME": str(root),
                    "PLUMBRULE_CODEX_BINARY": "",
                },
            ):
                self.assertEqual(
                    new.resolve(), launch_preconditions.resolved_codex_path()
                )
            with patch.dict(os.environ, {"PLUMBRULE_CODEX_BINARY": str(old)}):
                self.assertEqual(
                    old.resolve(), launch_preconditions.resolved_codex_path()
                )
            with (
                patch.dict(
                    os.environ, {"PLUMBRULE_CODEX_BINARY": str(root / "absent")}
                ),
                self.assertRaisesRegex(ValueError, "configured binary absent"),
            ):
                launch_preconditions.resolved_codex_path()

    def test_npm_launcher_is_admitted_with_exact_installed_observation(self) -> None:
        from tests.test_launch_preconditions import probe_launch_fixture
        from tools.round_evidence import read_calls

        for route in ("exec", "app-server"):
            with self.subTest(route=route), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                binary, context = probe_launch_fixture(root)
                npm = binary.with_name("codex.js")
                binary.rename(npm)
                argv = (
                    [
                        str(npm),
                        "exec",
                        "--model",
                        "gpt-6-luna",
                        "-c",
                        "model_reasoning_effort=max",
                    ]
                    if route == "exec"
                    else [
                        sys.executable,
                        str(
                            Path(launch_preconditions.__file__).with_name(
                                "codex_thread.py"
                            )
                        ),
                        "--model",
                        "gpt-6-luna",
                        "--effort",
                        "max",
                    ]
                )
                with patch.dict(os.environ, {"PLUMBRULE_CODEX_BINARY": str(npm)}):
                    launch_preconditions.record_launch(
                        context, argv, route=route, task_class="probe"
                    )
                calls = next(root.glob("launch-calls-*.json"))
                call = read_calls(calls)[0]
                self.assertEqual(str(npm), call["launcher"]["installed_cli"]["binary"])
                if route == "app-server":
                    self.assertIsNone(call["launcher"]["execution_runtime"]["version"])
                call["launcher"]["installed_cli"]["file_identity"][2] += 1
                calls.write_text(json.dumps([call]))
                with self.assertRaisesRegex(ValueError, "CODEX_LAUNCHER_IDENTITY"):
                    read_calls(calls)

    def test_toolkit_wrapper_is_never_recursively_selected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                patch.dict(
                    os.environ,
                    {
                        "PATH": str(Path(launch_preconditions.__file__).parent),
                        "CODEX_HOME": str(root),
                        "PLUMBRULE_CODEX_BINARY": "",
                    },
                ),
                self.assertRaisesRegex(ValueError, "no executable Codex"),
            ):
                launch_preconditions.resolved_codex_path()


class CodexPreflightCLITests(unittest.TestCase):
    """The public readiness command obtains availability from its live subprocess."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.binary = codex_runtime_fixture(self.root / "runtime")
        self.environment = {
            **os.environ,
            "PLUMBRULE_CODEX_BINARY": str(self.binary),
        }
        self.environment.pop("CODEX_FIXTURE_PAGES", None)
        self.environment.pop("CODEX_FIXTURE_SERVER_VERSION", None)

    def run_cli(self, catalogue=None, *, model="gpt-6.1-sol", effort="ultra"):
        command = [
            sys.executable,
            str(Path(launch_preconditions.__file__)),
            "codex-preflight",
            "--model",
            model,
            "--effort",
            effort,
        ]
        if catalogue is not None:
            path = self.root / "prior-catalogue.json"
            path.write_text(json.dumps(catalogue))
            command.extend(["--catalogue", str(path)])
        return subprocess.run(
            command,
            env=self.environment,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_optional_prior_catalogue_cannot_replace_fresh_availability(self) -> None:
        for prior in (None, {"data": [], "nextCursor": None}):
            with self.subTest(prior=prior):
                result = self.run_cli(prior)
                self.assertEqual(result.returncode, 0, result.stderr)
                output = json.loads(result.stdout)
                self.assertEqual("ready", output["status"])
                self.assertEqual(0, output["model_turns_started"])
                self.assertTrue(output["dispatch_requires_fresh_recheck"])
                self.assertEqual(
                    str(self.binary.resolve()), output["runtime"]["binary"]
                )
                self.assertIn(
                    "gpt-6.1-sol", [row["model"] for row in output["catalogue"]["data"]]
                )
                codex_runtime.require_catalogue_runtime(
                    output["catalogue"], output["runtime"]
                )

    def test_historical_advertised_model_does_not_make_missing_live_pair_available(
        self,
    ) -> None:
        from tests.test_launch_preconditions import model_catalogue_fixture

        pages = self.root / "live-pages.json"
        pages.write_text(json.dumps([{"data": [], "nextCursor": None}]))
        self.environment["CODEX_FIXTURE_PAGES"] = str(pages)
        result = self.run_cli(model_catalogue_fixture())
        self.assertEqual(1, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertIn("DELEGATED_MODEL_UNREACHABLE", result.stderr)
        self.environment.pop("CODEX_FIXTURE_PAGES")
        result = self.run_cli(
            model_catalogue_fixture(), model="gpt-6-luna", effort="ultra"
        )
        self.assertEqual(1, result.returncode)
        self.assertIn("resolved effort 'ultra' is unavailable", result.stderr)

    def test_foreign_bound_installation_refuses_and_same_installation_is_requeried(
        self,
    ) -> None:
        prior = json.loads(self.run_cli().stdout)["catalogue"]
        for fields in (
            {"binary": str(self.root / "old-standalone" / "codex")},
            {"version": "codex-cli 0.154.0", "server_version": "codex-cli 0.154.0"},
        ):
            foreign = {**prior, "runtime": {**prior["runtime"], **fields}}
            result = self.run_cli(foreign)
            self.assertEqual(1, result.returncode)
            self.assertIn("another installation", result.stderr)
        result = self.run_cli(prior)
        self.assertEqual(0, result.returncode, result.stderr)
        live = json.loads(result.stdout)
        self.assertNotEqual(
            prior["runtime"]["process_nonce"], live["runtime"]["process_nonce"]
        )

    def test_a_prerelease_cli_is_ready_and_a_prerelease_of_the_minimum_is_not(
        self,
    ) -> None:
        minimum = ".".join(map(str, launch_preconditions.MINIMUM_CODEX_VERSION))
        for version, refusal in (
            ("0.162.0-alpha.2", None),
            (f"{minimum}-alpha.1", f"requires codex-cli {minimum} or newer"),
        ):
            with self.subTest(version=version):
                self.environment["PLUMBRULE_CODEX_BINARY"] = str(
                    codex_runtime_fixture(self.root / version, version=version)
                )
                result = self.run_cli()
                if refusal is not None:
                    self.assertEqual(1, result.returncode)
                    self.assertIn(refusal, result.stderr)
                    continue
                self.assertEqual(0, result.returncode, result.stderr)
                runtime = json.loads(result.stdout)["runtime"]
                self.assertEqual(f"codex-cli {version}", runtime["server_version"])

    def test_malformed_reference_binding_is_not_ignored(self) -> None:
        for prior in ([], {"runtime": None}, {"runtime": {}}):
            result = self.run_cli(prior)
            self.assertEqual(1, result.returncode)
            self.assertIn("CODEX_CATALOGUE_RUNTIME", result.stderr)


if __name__ == "__main__":
    unittest.main()
