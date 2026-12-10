"""Run with python3 tests/check_agent_setup.py; no accounts or network required."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import tomllib

repo = Path(__file__).resolve().parents[1]
merge = runpy.run_path(str(repo / "dot_local/scripts/executable_configure-agent-defaults"))["merge"]
defaults = json.loads((repo / "dot_config/agents/codex-defaults.json").read_text())
model_matrix = (repo / "dot_claude/MODEL-MATRIX.md").read_text()
assert "agent-route <class>" in model_matrix
assert "gpt-6.1-sol" in model_matrix and "gpt-6-astra" in model_matrix
# The manifest is a chezmoi template; its directives sit on lines of their own.
manifest_source = (repo / "dot_config/mise/config.toml.tmpl").read_text()
manifest = tomllib.loads("\n".join(l for l in manifest_source.splitlines() if not l.lstrip().startswith("{{")))
for tool in ["npm:pnpm", "ast-grep", "rtk", "npm:@upstash/context7-mcp", "npm:codebase-memory-mcp", "npm:@suatkocar/codegraph", "npm:@playwright/mcp", "npm:nx-mcp", "npm:codeburn", "pipx:ddgs", "pipx:repowise", "pipx:headroom-ai"]:
    assert tool in manifest["tools"]
# Scripts run on Linux/WSL without zsh and on macOS's bash 3.2.
for script in [*(repo / "dot_local/bin").glob("executable_*"), *(repo / "dot_local/scripts").glob("executable_*")]:
    first = script.read_text().splitlines()[0]
    assert "zsh" not in first, f"{script.name} must not require zsh"
assert manifest["tools"]["pipx:repowise"]["uvx_args"] == "--python 3.13"
assert "mcp<2" in manifest["tools"]["pipx:ddgs"]["uvx_args"]
for file in ["executable_bootstrap-ai-toolstack", "executable_bootstrap-ai-toolstack.ps1"]:
    bootstrap = (repo / "dot_local/scripts" / file).read_text()
    assert "npm install -g" not in bootstrap and "uv tool install" not in bootstrap
assert "TOOLSTACK_ENABLE_FFF" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "CLOCKIFY_API_KEY" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "nx-mcp" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "nx-mcp" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack.ps1").read_text()
assert "playwright-mcp" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "have brew" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "mcp-server" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "Claude Desktop MCP" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert "codex_plugin_id superpowers" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
bootstrap_sh = (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
for name, url in [("atlassian", "https://mcp.atlassian.com/v2/mcp"), ("figma", "https://mcp.figma.com/mcp")]:
    assert f"add_codex_remote_mcp {name} {url}" in bootstrap_sh
for profile, server in [("jira", "atlassian"), ("ui", "figma")]:
    assert f"[mcp_servers.{server}]\nenabled = true" in (repo / f"dot_codex/{profile}.config.toml").read_text()
assert "superpowers@claude-plugins-official" in (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack.ps1").read_text()
for file in [
    "agent-ask-codex",
    "agent-ask-claude",
    "agent-ask-gemini",
    "agent-health",
    "agent-quota",
    "agent-route",
    "matrix-evidence",
]:
    assert (repo / "dot_local/bin" / f"executable_{file}").exists()
for file in [
    "AGENT-ROUTES.md",
    "CAVEMAN.md",
    "CODEBURN.md",
    "PONYTAIL.md",
    "REPOWISE.md",
    "RTK.md",
    "SETUP-PROMPTS.md",
    "WHOLE-SETUP.md",
]:
    assert (repo / "dot_claude/agent-routing-toolkit-docs" / file).exists()
for file in [
    "executable_cbm-code-discovery-gate",
    "executable_cbm-session-reminder",
    "executable_route-enforce.sh",
    "executable_route-gate.sh",
    "executable_route_enforce.py",
]:
    assert (repo / "dot_claude/hooks" / file).exists()
source = 'model = "old"\n# preserve me\n[features]\nfoo = true\n[mcp_servers.private]\ncommand = "private-tool"\n'
result = merge(source, defaults)
assert tomllib.loads(result) == tomllib.loads(source) | defaults
assert merge(result, defaults) == result
assert "# preserve me" in result
assert tomllib.loads(merge("", defaults)) == defaults
try:
    merge('model = """\nold\n"""\n', defaults)
except (ValueError, tomllib.TOMLDecodeError):
    pass
else:
    raise AssertionError("Complex TOML must not be silently damaged")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    brief = root / "brief.md"
    brief.write_text("Goal: review only. Files: app.py. Failures: none. Output: findings.")
    fake = root / "claude"
    fake.write_text('#!/usr/bin/env python3\nimport json,os,sys\nif sys.argv[1:3] == ["auth","status"]: sys.exit(int(os.getenv("FAIL_AUTH","0")))\nprint(json.dumps({"args":sys.argv[1:],"cwd":os.getcwd(),"brief":sys.stdin.read()}))\n')
    fake.chmod(0o755)
    quota = root / "agent-quota"
    quota.write_text('#!/bin/sh\nprintf "%s\\n" "codex   : 5h 1%" "claude  : ok" "gemini  : ok"\n')
    quota.chmod(0o755)
    (root / "codex").symlink_to(fake)  # agent-route skips CLIs missing from PATH
    env = os.environ | {"PATH": str(root) + os.pathsep + os.environ["PATH"]}
    command = ["bash", str(repo / "dot_local/bin/executable_agent-ask-claude"), str(brief)]
    response = subprocess.run(command, env=env, capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL)
    data = json.loads(response.stdout)
    assert brief.read_text() in data["args"]
    assert "-p" in data["args"] and "--permission-mode" in data["args"]
    assert subprocess.run(["bash", str(repo / "dot_local/bin/executable_agent-ask-claude")], env=env, capture_output=True, stdin=subprocess.DEVNULL).returncode == 2
    route = ["python3", str(repo / "dot_local/bin/executable_agent-route"), "code"]
    routed = subprocess.run(route, env=env, capture_output=True, text=True, check=True)
    assert "class: code" in routed.stdout and "Codex gpt-6.1-sol" in routed.stdout
    bad_route = subprocess.run(["python3", str(repo / "dot_local/bin/executable_agent-route")], env=env, capture_output=True)
    assert bad_route.returncode == 1
    npm = root / "mise"
    npm.write_text('#!/bin/sh\nprintf "%s\\n" "$FAKE_NPM_ROOT"\n')
    npm.chmod(0o755)
    launcher = ["bash", str(repo / "dot_local/bin/executable_codegraph"), "--version"]
    env["FAKE_NPM_ROOT"] = str(root / "packages")
    assert subprocess.run(launcher, env=env, capture_output=True).returncode == 1
    native = Path(env["FAKE_NPM_ROOT"]) / "lib/node_modules/@suatkocar/codegraph/bin/codegraph-native"
    native.parent.mkdir(parents=True)
    native.write_text('#!/bin/sh\nprintf "%s\\n" "$1"\n')
    native.chmod(0o755)
    assert subprocess.check_output(launcher, env=env, text=True).strip() == "--version"

# Caller-aware routing must work symmetrically without accounts or model calls.
from unittest.mock import patch
import contextlib
import io
router = runpy.run_path(str(repo / "dot_local/bin/executable_agent-route"))
main = router["main"]
for agent in ("codex", "claude"):
    for task in ("code", "review", "hard", "long", "orchestrate"):
        output = io.StringIO()
        with patch.dict(main.__globals__, quota_state=lambda: {}, installed=lambda agent: agent != "gemini"), patch("sys.argv", ["agent-route", task, "--agent", agent]), contextlib.redirect_stdout(output):
            main()
        use = next(line for line in output.getvalue().splitlines() if line.startswith("> USE"))
        assert agent.lower() in use.lower(), (agent, task, output.getvalue())
        assert "stay in this session" in output.getvalue()
assert "ollama" not in str(router["CHAIN"])
assert all(row[3] != "gpt-6.1-terra" for rows in router["CHAIN"].values() for row in rows)


def route(task, *flags, state=None, env=None):
    output = io.StringIO()
    clean = {k: "" for k in ("AGENT_DELEGATION_DEPTH", "AGENT_ALLOW_NESTED", "AGENT_ROUTE_SPILL")}
    with patch.dict(main.__globals__, quota_state=lambda: state or {}, installed=lambda agent: agent != "gemini"), \
            patch.dict(os.environ, clean | (env or {})), patch("sys.argv", ["agent-route", task, *flags]), \
            contextlib.redirect_stdout(output):
        main()
    return output.getvalue()


# Every route line is a runnable helper command, symmetric in both directions.
for caller, peer, helper in (("claude", "codex", "agent-ask-codex"), ("codex", "claude", "agent-ask-claude")):
    out = route("code", "--agent", caller, "--peer")
    assert "stay in this session" not in out and f"{helper} --write --model " in out, out
    assert caller not in out.split("> USE", 1)[1].splitlines()[0].lower(), out
    review = route("review", "--agent", caller, "--peer")
    assert f"{helper} --model " in review and "--write" not in review, review
assert 'agent-ask-claude --write --model claude-haiku-4-5' in route("cheap", "--agent", "codex", "--peer")
# Spill: a caller near its plan cap puts the peer subscription first.
busy = route("code", "--agent", "claude", state={"claude": {"used": 91.0, "exhausted": False}})
assert "agent-ask-codex --write" in busy.split("> USE", 1)[1].splitlines()[1] and "peer first" in busy, busy
calm = route("code", "--agent", "claude", state={"claude": {"used": 40.0, "exhausted": False}})
assert "stay in this session" in calm.split("> USE", 1)[1].splitlines()[1], calm
# A delegated child never routes onward.
nested = route("code", "--agent", "codex", env={"AGENT_DELEGATION_DEPTH": "1"})
assert "agent-ask-claude" not in nested and "no further delegation" in nested, nested

# Helpers: same flags both ways, --write first, child marked, one hop only.
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    for cli in ("claude", "codex"):
        fake = root / cli
        fake.write_text('#!/usr/bin/env python3\nimport json,os,sys\nprint(json.dumps({"args":sys.argv[1:],"agent":os.getenv("AGENT_ROUTING_AGENT"),"depth":os.getenv("AGENT_DELEGATION_DEPTH"),"cwd":os.getcwd()}))\n')
        fake.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AGENT_", "CLAUDE_", "CODEX_"))}
    env["PATH"] = str(root) + os.pathsep + env["PATH"]

    def ask(name, *args, extra=None):
        return subprocess.run(["bash", str(repo / "dot_local/bin" / f"executable_agent-ask-{name}"), *args],
                              env=env | (extra or {}), capture_output=True, text=True, stdin=subprocess.DEVNULL)

    data = json.loads(ask("claude", "--model", "claude-opus-5", "--effort", "low", "hi").stdout)
    assert data["args"][:3] == ["-p", "--permission-mode", "plan"] and "claude-opus-5" in data["args"]
    assert data["agent"] == "claude" and data["depth"] == "1"
    data = json.loads(ask("claude", "--write", "--cd", directory, "hi").stdout)
    assert data["args"][2] == "auto" and os.path.realpath(data["cwd"]) == os.path.realpath(directory)
    data = json.loads(ask("codex", "hi").stdout)
    assert ["--sandbox", "read-only"] == data["args"][3:5] and data["agent"] == "codex" and data["depth"] == "1"
    data = json.loads(ask("codex", "--write", "--model", "gpt-6-astra", "--effort", "high", "hi").stdout)
    assert "workspace-write" in data["args"] and "gpt-6-astra" in data["args"] and 'model_reasoning_effort="high"' in data["args"]
    for name in ("claude", "codex"):
        assert ask(name, "--model", "m", "--write", "hi").returncode == 2      # --write must lead
        assert ask(name, "hi", extra={"AGENT_DELEGATION_DEPTH": "1"}).returncode == 3
        assert ask(name, "hi", extra={"AGENT_DELEGATION_DEPTH": "1", "AGENT_ALLOW_NESTED": "1"}).returncode == 0

    # xreview: blind review goes to the caller's peer, both directions, one hop only.
    def xreview(caller, extra=None):
        return subprocess.run(["bash", str(repo / "dot_local/bin/executable_xreview"), "-"], input="+x = 1  # Claude\n",
                              env=env | {"AGENT_ROUTING_AGENT": caller} | (extra or {}), capture_output=True, text=True)
    review = xreview("codex")
    assert review.returncode == 0 and '"agent": "claude"' in review.stdout and "plan" in review.stdout, review
    assert xreview("claude").returncode == 0  # codex output is filtered after its "codex" banner
    assert xreview("codex", {"AGENT_DELEGATION_DEPTH": "1"}).returncode == 3

# Claude plan % flows: status line -> cache -> agent-quota --json; expired windows do not count.
with tempfile.TemporaryDirectory() as directory:
    import time
    cache = Path(directory) / "rl.json"
    env = os.environ | {"CLAUDE_RATE_LIMITS_CACHE": str(cache), "HOME": directory}
    soon = int(time.time()) + 3600
    payload = {"model": {"display_name": "Opus"}, "rate_limits": {
        "five_hour": {"used_percentage": 97, "resets_at": soon},
        "seven_day": {"used_percentage": 99, "resets_at": int(time.time()) - 10}}}
    line = subprocess.run(["python3", str(repo / "dot_local/bin/executable_claude-statusline-quota")], env=env,
                          input=json.dumps(payload), capture_output=True, text=True, check=True).stdout
    assert "5h 97%" in line and json.loads(cache.read_text()) == payload["rate_limits"]
    state = json.loads(subprocess.run(["python3", str(repo / "dot_local/bin/executable_agent-quota"), "--json"],
                                      env=env, capture_output=True, text=True, check=True).stdout)
    assert state["claude"]["used"] == 97 and state["claude"]["exhausted"] is True
    assert subprocess.run(["python3", str(repo / "dot_local/bin/executable_claude-statusline-quota")], env=env,
                          input="not json", capture_output=True, text=True).returncode == 0

# Plan-then-implement flow ships to both agents and keeps both directions.
workflow = (repo / ".chezmoitemplates/agent-workflow.md").read_text()
assert "agent-ask-codex --write" in workflow and "agent-ask-claude <brief>" in workflow and "Swapped" in workflow
assert "agent-ask-codex|agent-ask-claude --plan" in workflow and "--write --approve" in workflow and ".company-agents.json" in workflow

# Company-guideline repos: plan in one read-only run, implement by resuming that session.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "codex").write_text('#!/bin/sh\necho "session id: 0000-test" >&2\necho "ARGS $*"\n')
    (tmp / "codex").chmod(0o755)
    (tmp / "proj").mkdir()
    (tmp / "proj/.company-agents.json").write_text("{}")
    env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}", "AGENT_DELEGATION_DEPTH": "0"}
    def ask(*argv):
        return subprocess.run(["bash", str(repo / "dot_local/bin/executable_agent-ask-codex"), *argv],
                              env=env, cwd=tmp / "proj", capture_output=True, text=True)
    assert ask("--write", "--plan", "x").returncode == 2
    assert ask("--approve", "0000-test", "approved").returncode == 2
    plan = ask("--plan", "x")
    assert plan.returncode == 0 and "--sandbox read-only" in plan.stdout and "Phase 1 only" in plan.stdout, plan
    assert "--write --approve 0000-test" in plan.stderr, plan.stderr
    env["CODEX_SANDBOX"] = "workspace-write"
    assert "--sandbox read-only" in ask("--plan", "x").stdout
    del env["CODEX_SANDBOX"]
    approve = ask("--write", "--approve", "0000-test", "approved")
    assert "exec resume" in approve.stdout and 'sandbox_mode="workspace-write"' in approve.stdout, approve
    assert approve.stdout.rstrip().endswith("0000-test approved"), approve.stdout
    assert "company agent guidelines" in ask("--write", "x").stderr
    (tmp / "proj/.company-agents.json").unlink()
    assert "company agent guidelines" not in ask("--write", "x").stderr

# Same gate when Claude implements: plan with a fixed session id, then resume it.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "claude").write_text('#!/bin/sh\necho "ARGS $*"\n')
    (tmp / "claude").chmod(0o755)
    (tmp / "proj").mkdir()
    (tmp / "proj/.company-agents.json").write_text("{}")
    env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}", "AGENT_DELEGATION_DEPTH": "0"}
    def ask(*argv, extra=None):
        return subprocess.run(["bash", str(repo / "dot_local/bin/executable_agent-ask-claude"), *argv],
                              env=env | (extra or {}), cwd=tmp / "proj", capture_output=True, text=True)
    assert ask("--write", "--plan", "x").returncode == 2
    assert ask("--approve", "s1", "approved").returncode == 2
    plan = ask("--plan", "x", extra={"CLAUDE_PERMISSION_MODE": "auto"})
    assert plan.returncode == 0 and "--permission-mode plan" in plan.stdout and "AGENTS.md" in plan.stdout, plan
    session = plan.stdout.split("--session-id ")[1].split()[0]
    assert f"--write --approve {session}" in plan.stderr, plan.stderr
    approve = ask("--write", "--approve", session, "approved")
    assert "--permission-mode auto" in approve.stdout and approve.stdout.rstrip().endswith(f"--resume {session} approved"), approve
    assert "company agent guidelines" in ask("--write", "x").stderr
    assert "company agent guidelines" not in ask("x").stderr
for agent_dir in ("dot_claude", "dot_codex"):
    assert "agent-workflow.md" in (repo / agent_dir / "skills/agent-workflow/SKILL.md.tmpl").read_text()

# Codex rules: read-only helpers leave the sandbox, delegated edits prompt.
rules = (repo / "dot_codex/rules/agent-routing.rules").read_text()
assert '"agent-ask-claude", "--write"' in rules and 'decision = "prompt"' in rules
claude_settings = json.loads((repo / "dot_claude/private_settings.json.tmpl").read_text())
assert "Bash(agent-ask-codex --write:*)" in claude_settings["permissions"]["ask"]
assert "claude-statusline-quota" in claude_settings["statusLine"]["command"]

for file in ["executable_agent-route", "executable_agent-quota", "executable_matrix-evidence", "executable_claude-statusline-quota", "../scripts/executable_configure-agent-hooks"]:
    subprocess.run(["python3", "-m", "py_compile", str(repo / "dot_local/bin" / file)], check=True)
subprocess.run(["python3", "-m", "py_compile", str(repo / "dot_claude/hooks/executable_route_enforce.py")], check=True)
for file in ["executable_agent-ask-codex", "executable_agent-ask-claude", "executable_agent-ask-gemini", "executable_agent-health", "executable_xreview"]:
    subprocess.run(["bash", "-n", str(repo / "dot_local/bin" / file)], check=True)
for file in ["executable_route-gate.sh", "executable_route-enforce.sh", "executable_cbm-code-discovery-gate", "executable_cbm-session-reminder"]:
    subprocess.run(["bash", "-n", str(repo / "dot_claude/hooks" / file)], check=True)

# Hooks must be registered in both clients, not merely deployed.
settings = json.loads((repo / "dot_claude/private_settings.json.tmpl").read_text())
claude_hooks = json.dumps(settings["hooks"])
for event, script in [("UserPromptSubmit", "route-gate.sh"), ("Stop", "route-enforce.sh"),
                      ("SessionStart", "cbm-session-reminder"), ("PreToolUse", "cbm-code-discovery-gate")]:
    assert script in json.dumps(settings["hooks"][event]), (event, script)
configure_hooks = runpy.run_path(str(repo / "dot_local/scripts/executable_configure-agent-hooks"))
herdr = {"hooks": [{"type": "command", "command": "bash herdr-agent-state.sh session"}]}
codex_hooks = configure_hooks["merge"]({"hooks": {"SessionStart": [herdr]}})
assert herdr in codex_hooks["hooks"]["SessionStart"]
assert configure_hooks["merge"](json.loads(json.dumps(codex_hooks))) == codex_hooks
for event, script in [("UserPromptSubmit", "route-gate.sh"), ("Stop", "route-enforce.sh"), ("SessionStart", "cbm-session-reminder")]:
    assert json.dumps(codex_hooks["hooks"][event]).count(script) == 2, (event, script)  # guard + run

# Project-scoped MCP servers must stay out of Claude Desktop's cwd-less shared pool.
bootstrap = (repo / "dot_local/scripts/executable_bootstrap-ai-toolstack").read_text()
assert 'DESKTOP_SKIP_MCP="codegraph fff nx-mcp repowise"' in bootstrap
assert "configure-agent-hooks" in bootstrap

# Every codebase-memory client must share one daemon directory outside /tmp.
assert 'MCP_ENV="CBM_RUNTIME_DIR=$HOME/.local/state/cbm" add_mcp codebase-memory' in bootstrap
assert settings["env"]["CBM_RUNTIME_DIR"].endswith("/.local/state/cbm")
assert 'CBM_RUNTIME_DIR="$HOME/.local/state/cbm"' in (repo / "dot_zprofile.tmpl").read_text()
assert (repo / "dot_local/state/private_cbm/.keep").exists()

# Route gate emits valid JSON without jq; enforcer accepts Claude and Codex transcripts.
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    env = os.environ | {"ROUTE_LOG": str(root / "route-log.jsonl"), "TMPDIR": directory}
    gate = subprocess.run(["bash", str(repo / "dot_claude/hooks/executable_route-gate.sh")], env=env, check=True,
                          input=json.dumps({"prompt": "review this", "session_id": "s1"}), capture_output=True, text=True)
    assert "route: <solo|codex|claude|gemini>" in json.loads(gate.stdout)["hookSpecificOutput"]["additionalContext"]
    enforce = [ "python3", str(repo / "dot_claude/hooks/executable_route_enforce.py")]
    codex_transcript = root / "rollout.jsonl"
    codex_transcript.write_text("\n".join(json.dumps(r) for r in [
        {"type": "event_msg", "payload": {"type": "user_message", "message": "review this"}},
        {"type": "response_item", "payload": {"type": "message", "role": "assistant",
         "content": [{"type": "output_text", "text": "route: solo reason=tiny"}]}},
    ]) + "\n")
    stop = {"session_id": "s1", "transcript_path": str(codex_transcript), "last_assistant_message": "done"}
    out = subprocess.run(enforce, env=env, input=json.dumps(stop), capture_output=True, text=True, check=True)
    assert out.stdout == "" and '"event": "route"' in (root / "route-log.jsonl").read_text()
    gate = subprocess.run(["bash", str(repo / "dot_claude/hooks/executable_route-gate.sh")], env=env, check=True,
                          input=json.dumps({"prompt": "review again", "session_id": "s1"}), capture_output=True, text=True)
    stop = {"session_id": "s1", "transcript_path": None, "last_assistant_message": "no decision here"}
    out = subprocess.run(enforce, env=env, input=json.dumps(stop), capture_output=True, text=True, check=True)
    assert json.loads(out.stdout)["decision"] == "block"

# Codex seatbelt cannot reach the host Claude session: fail fast with 77, never call claude.
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root / "claude").write_text("#!/bin/sh\necho CALLED\n")
    (root / "claude").chmod(0o755)
    env = os.environ | {"PATH": f"{root}{os.pathsep}{os.environ['PATH']}", "CODEX_SANDBOX": "seatbelt", "AGENT_DELEGATION_DEPTH": "0"}
    ask = lambda *argv: subprocess.run(["bash", str(repo / "dot_local/bin/executable_agent-ask-claude"), *argv],
                                       env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    blocked = ask("review x")
    assert blocked.returncode == 77 and "require_escalated" in blocked.stderr and "CALLED" not in blocked.stdout, blocked
    assert ask().returncode == 2  # usage still wins
    review = subprocess.run(["bash", str(repo / "dot_local/bin/executable_xreview"), "--peer", "claude", "-"], env=env,
                            input="+x = 1\n", capture_output=True, text=True)
    assert review.returncode == 77 and "CALLED" not in review.stdout, review
    env["CODEX_SANDBOX"] = "workspace-write"
    assert "CALLED" in ask("review x").stdout

# matrix-evidence: a failed/empty Antigravity catalog is unverified, never a removal;
# NO CHANGES still leaves the scheduled external review.
with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    (home / ".claude").mkdir()
    (home / ".codex").mkdir()
    (home / "bin").mkdir()
    import datetime
    (home / ".claude/MODEL-MATRIX.md").write_text(f"<!-- verified: {datetime.date.today()} -->\ngpt-6.1-sol gpt-6-astra gemini-3.8-flash-high\n")
    (home / ".codex/models_cache.json").write_text('{"models": ["gpt-6.1-sol", "gpt-6-astra"]}')
    (home / ".codex/config.toml").write_text('model = "gpt-6.1-sol"\n')
    env = os.environ | {"HOME": directory, "PATH": f"{home / 'bin'}{os.pathsep}{os.environ['PATH']}"}
    def evidence(agy):
        (home / "bin/agy").write_text(f"#!/bin/sh\n{agy}\n")
        (home / "bin/agy").chmod(0o755)
        return subprocess.run(["python3", str(repo / "dot_local/bin/executable_matrix-evidence")], env=env, capture_output=True, text=True)
    for agy in ("echo private error >&2; exit 1", "exit 0"):
        out = evidence(agy)
        assert out.returncode == 1 and "inspection unavailable" in out.stdout, out
        assert "does not offer" not in out.stdout and "private error" not in out.stdout, out.stdout
    out = evidence("echo 'gemini-3.8-flash-high Available'")
    assert out.returncode == 0 and "scheduled external review still required" in out.stdout, out

# Upstream 2026-11/12 rules: peer-limit subagent fallback (not for the pre-PR cross review),
# Codex-to-Claude host execution, optional 6.2 Sol with independent review, temporary Codex Fast.
policy = (repo / ".chezmoitemplates/global-agent-policy.md").read_text()
assert "host-native subagent" in policy and "does not replace this cross-agent review" in policy
assert "require_escalated" in policy and "exit 77" in policy
assert "GPT-6.2 Sol" in policy and "2027-01-01" in policy
workflow = (repo / ".chezmoitemplates/agent-workflow.md").read_text()
assert "host-native subagent" in workflow and "same-provider" in workflow and "gpt-6.2-sol" in workflow
assert "Temporary Fast mode" in model_matrix and "gpt-6.2-sol" in model_matrix and "Peer-limit fallback" in model_matrix
routes_doc = (repo / "dot_claude/agent-routing-toolkit-docs/AGENT-ROUTES.md").read_text()
for section in ("## Peer usage-limit fallback", "## Codex sandbox to Claude", "## Claude login reliability", "Hydrogen"):
    assert section in routes_doc, section

print("ok: config preservation/idempotence and agent-routing-toolkit checks")
