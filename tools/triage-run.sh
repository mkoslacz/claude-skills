#!/bin/bash
# Start the triage agent of references/finding-triage.md on a copy of one commit.
# Usage: triage-run.sh --root <repository> --commit <SHA> --model <id> --effort <level>
#        --out <new directory> --ref <report path#ID> [--ref ...] [--traces <file or directory>]
# Every shell command of the agent runs in a native sandbox: it writes only in one empty folder,
# has no network and reads neither home directories nor other temporary work. Without that
# sandbox this script refuses; `references/judgment-routing.md` names the route without trials.
# Nothing is deleted: the copy stays at the printed path for whoever reads the evidence.
set -euo pipefail

refuse() {
	echo "$1; Next: references/judgment-routing.md, ## Triage before a plan" >&2
	exit 2
}

root='' commit='' model='' effort='' out='' traces='' refs=()
while [[ $# -gt 1 ]]; do
	case $1 in
	--root) root=$2 ;;
	--commit) commit=$2 ;;
	--model) model=$2 ;;
	--effort) effort=$2 ;;
	--out) out=$2 ;;
	--traces) traces=$2 ;;
	--ref) refs+=("$2") ;;
	*) refuse "TRIAGE_USAGE: unknown argument $1" ;;
	esac
	shift 2
done
if [[ $# -ne 0 || -z $root || -z $commit || -z $model || -z $effort || -z $out || ${#refs[@]} -eq 0 ]]; then
	refuse "TRIAGE_USAGE: --root, --commit, --model, --effort, --out and at least one --ref are required"
fi
[[ -z $traces || -e $traces ]] || refuse "TRIAGE_USAGE: no traces at $traces"
command -v claude >/dev/null || refuse "TRIAGE_CLI_MISSING: no claude command on PATH"
[[ $(uname -s) == Darwin && -x /usr/bin/sandbox-exec ]] || refuse "TRIAGE_SANDBOX_MISSING: this host has no native sandbox"

tools=$(cd -- "$(dirname -- "$0")" && pwd -P)
root=$(git -C "$root" rev-parse --show-toplevel)
commit=$(git -C "$root" rev-parse --verify "$commit^{commit}")
work=$(mktemp -d "${TMPDIR:-/private/tmp}/triage.XXXXXX")
work=$(cd -- "$work" && pwd -P)
mkdir "$work/home" "$work/bin"
# Apple's git is a shim that writes a cache the sandbox denies; link the real one.
ln -s "$(/usr/bin/xcrun -f git 2>/dev/null || command -v git)" "$work/bin/git"
echo "triage copy: $work"

cat >"$work/profile.sb" <<PROFILE
(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write* (subpath "$work/home") (literal "/dev/null") (literal "/dev/tty"))
(deny file-read* (subpath "/Users") (subpath "/Volumes") (subpath "/private/tmp") (subpath "/private/var/folders"))
(allow file-read* (subpath "$work"))
(deny mach-lookup)
(deny job-creation)
PROFILE
# The one fence: the CLI hands every shell command to it as one line. The end of that line, which
# notes the directory in a file outside, is dropped. The pipe keeps output from a log file there.
cat >"$work/fence" <<FENCE
#!/bin/bash
set -o pipefail
/usr/bin/sandbox-exec -f "$work/profile.sb" /usr/bin/env -i HOME="$work/home" TMPDIR="$work/home" \\
	PATH="$work/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin" PYTHONDONTWRITEBYTECODE=1 LANG=en_US.UTF-8 \\
	/bin/bash -c "\${1% && pwd -P >| *}" 2>&1 | /bin/cat
FENCE
# The only command the agent is allowed beyond the CLI's own read-only ones. It runs nothing
# outside the fence, so a CLI that stops using the fence stops the trials too.
cat >"$work/probe" <<PROBE
#!/bin/bash
if /bin/ls /Users >/dev/null 2>&1; then
	echo "TRIAGE_NOT_FENCED: this command runs only inside the sandbox" >&2
	exit 1
fi
exec "\$@"
PROBE
# The second reader, started by hand after the answer. Codex keeps its login and its network; its
# commands get a closed profile instead: the copy and the system's tools to read, nothing to write,
# no network. No saved rule, approval or connected service leads around it. `--sandbox` would
# switch the profile off. A fence around Codex as a whole does not hold: Codex may read its login,
# so its own patch tool could move that file into the copy.
cat >"$work/second-reader" <<READER
#!/bin/bash
# Usage: second-reader <codex binary> <model> <effort> <answer file> [codex options] <question
set -euo pipefail
run=("\$1" exec --model "\$2" -c "model_reasoning_effort=\$3" --output-last-message "\$4")
shift 4
PLUMBRULE_DELEGATED_SESSION=1 exec "\${run[@]}" --cd "$work/repo" --ignore-user-config --ignore-rules \\
	-c approval_policy=never -c web_search=disabled -c project_doc_max_bytes=0 -c allow_login_shell=false \\
	-c default_permissions=reader -c 'permissions.reader.filesystem={":minimal"="read","/opt/homebrew"="read","$(/usr/bin/xcode-select -p)"="read","/tmp"="deny","/private/tmp"="deny","/private/var/folders"="deny","$work"="read"}' \\
	-c 'shell_environment_policy={inherit="none",set={HOME="$work/home",PATH="$work/bin:/opt/homebrew/bin:/usr/bin:/bin",LANG="en_US.UTF-8"}}' \\
	--no-subagents --disable multi_agent_v2 --disable apps --disable plugins --disable hooks \\
	--disable image_generation --disable browser_use --disable computer_use "\$@" -
READER
chmod +x "$work/fence" "$work/probe" "$work/second-reader"
# Asked of the live sandbox, never assumed: it starts, and it keeps the home directories shut.
if ! "$work/fence" "$work/probe /usr/bin/true" >/dev/null; then
	refuse "TRIAGE_SANDBOX_MISSING: the native sandbox does not start or does not hold here"
fi

# A plain copy with the history up to the commit; hooks and large-file filters stay off.
copy=(git -c core.hooksPath=/dev/null -c filter.lfs.required=false -c filter.lfs.smudge= -c filter.lfs.process=)
"${copy[@]}" init -q --template= "$work/repo"
"${copy[@]}" -C "$work/repo" fetch -q --no-tags "$root" "$commit"
"${copy[@]}" -C "$work/repo" checkout -q --detach "$commit"

# The rows asked for and no others, with their column names, by the lifecycle's own parser.
PYTHONSAFEPATH=1 "${PLUMBRULE_PYTHON:-python3}" - "$tools/../references" "$work/repo" "${refs[@]}" >"$work/findings.md" 2>"$work/findings.err" <<'ROWS' ||
import pathlib, sys

sys.path.insert(0, sys.argv[1])
import finding_guard as guard

root, reports = pathlib.Path(sys.argv[2]), {}
for ref in sys.argv[3:]:
    path = ref.rpartition("#")[0]
    if path not in reports:
        if not (root / path).is_file():
            sys.exit(f"{path} is not in this commit")
        text = (root / path).read_text(encoding="utf-8")
        reports[path] = guard.parse_artifact(root, root / path), guard._visible_lines(text)
    artifact, lines = reports[path]
    finding, effect = guard.finding_rows(root, [artifact], ref)
    if not finding:
        sys.exit(f"{ref} is no finding of an active report")
    print(f"## {ref}\n")
    for cells in filter(None, (finding, effect)):
        at = next(n for n, line in enumerate(lines) if guard._cells(line) == cells)
        rule = max(n for n in range(at) if lines[n][:1] == "|" and not set(lines[n]) - set("|-: "))
        print(lines[rule - 1], lines[rule], lines[at], "", sep="\n")
ROWS
	refuse "TRIAGE_FINDINGS_UNREADABLE: $(tail -n 1 "$work/findings.err")"
if [[ -n $traces ]]; then
	cp -R "$traces" "$work/traces"
else
	echo "No traces outside the repository were prepared." >"$work/traces"
fi

prompt=$(cat "$tools/../references/finding-triage.md")
prompt=${prompt//'{repository_root}'/$work/repo}
prompt=${prompt//'{commit}'/$commit}
prompt=${prompt//'{date}'/$(git -C "$work/repo" log -1 --format=%cs)}
prompt=${prompt//'{findings}'/the first table under each heading of $work/findings.md, one finding each; the second table there is its expected effect}
prompt=${prompt//'{usage_traces}'/$work/traces and whatever the repository itself holds (saved runs, reports, stored data, documented use, callers)}
prompt=${prompt//'{repair_history}'/the Git history of the repository, read with git log, git show and git blame}
cat >"$work/prompt.md" <<PROMPT
$prompt

Every command runs in a sandbox: it may write only in the empty folder $work/home and has no network, so it reaches no live data. Reading commands such as \`git log\`, \`git show\`, \`git blame\`, \`git ls-tree\` and \`grep\` run as they are. Start everything else with \`$work/probe\`, for example \`$work/probe python3 -c '...'\` or \`$work/probe cp -R $work/repo/src $work/home\`.
PROMPT

mkdir "$out"
out=$(cd -- "$out" && pwd -P)
cd -- "$work/repo"
# The findings and the code are untrusted text. Bash runs behind the fence, so Git may read with
# every option; the CLI alone would ask before `git log -S` or `-L`. Read is confined to
# the copy's directory by --restricted, which also ignores the user's own allowances.
CLAUDE_CODE_SHELL_PREFIX="$work/fence" claude -p --safe-mode --restricted --strict-mcp-config --permission-mode dontAsk \
	--model "$model" --effort "$effort" --add-dir "$work" --tools 'Bash,Read' \
	--allowedTools "Bash($work/probe *)" 'Bash(git log *)' 'Bash(git show *)' 'Bash(git blame *)' 'Bash(git ls-tree *)' \
	--output-format json <"$work/prompt.md" >"$out/run.json" 2>"$out/run.err" || {
	echo "TRIAGE_RUN_FAILED: claude ended with status $?; read run.json and run.err in $out" >&2
	exit 1
}
"${PLUMBRULE_PYTHON:-python3}" -I - "$out/run.json" "${refs[@]}" >"$out/triage.md" <<'ANSWER'
import json, re, sys

run = json.load(open(sys.argv[1], encoding="utf-8"))
if run.get("is_error") or not str(run.get("result") or "").strip():
    sys.exit("TRIAGE_NO_ANSWER: the run ended without a table; read run.json and run.err")
print(run["result"])
# A finding the table skips would vanish without a trace. A bare ID names one of two reports.
asked = sys.argv[2:]
bare = [ref.rpartition("#")[2] for ref in asked]
first = "\n".join(line.split("|")[1] for line in run["result"].splitlines() if line.startswith("|"))
def named(what):
    return re.search(rf"(?<![\w-]){re.escape(what)}(?!\w)", first)

lost = [
    ref
    for ref, name in zip(asked, bare)
    if not named(ref.rpartition("/")[2]) and (bare.count(name) > 1 or not named(name))
]
if lost:
    sys.exit(f"TRIAGE_ROWS_MISSING: {', '.join(lost)}; the incomplete answer is in triage.md")
ANSWER
echo "triage answer: $out/triage.md"
