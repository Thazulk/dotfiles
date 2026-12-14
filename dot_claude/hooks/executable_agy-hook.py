#!/usr/bin/env python3
"""Run the shared Claude/Codex routing hooks inside the Antigravity CLI.

agy has its own event names and JSON shapes; this only translates them, so the
routing rules stay in route-gate.sh, route_enforce.py and cbm-session-reminder.
Delegated runs (AGENT_DELEGATION_DEPTH >= 1) are skipped: they cannot route onward.
"""
import json, os, pathlib, subprocess, sys

HOOKS = pathlib.Path(__file__).resolve().parent


def run(name, payload):
    # The executable_ prefix exists only in the chezmoi source tree (tests).
    script = next(p for p in (HOOKS / name, HOOKS / f"executable_{name}") if p.exists())
    runner = "python3" if name.endswith(".py") else "bash"
    return subprocess.run([runner, str(script)], input=json.dumps(payload),
                          capture_output=True, text=True, timeout=8).stdout


def turn_text(path):
    """Assistant text since the last user message in an agy transcript."""
    out = []
    for line in pathlib.Path(path).read_text(errors="replace").splitlines():
        try:
            step = json.loads(line)
        except ValueError:
            continue
        if step.get("type") == "USER_INPUT":
            out = []
        elif step.get("type") == "PLANNER_RESPONSE" and step.get("content"):
            out.append(step["content"])
    return "\n".join(out)


def inject(text):
    return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}


def handle(event, data):
    session = data.get("conversationId") or ""
    if event == "SessionStart":
        return inject(run("cbm-session-reminder", {}))
    if event == "PreInvocation" and data.get("invocationNum") == 0:
        gate = run("route-gate.sh", {"prompt": data.get("lastUserInput") or "", "session_id": session})
        if gate.strip():
            return inject(json.loads(gate)["hookSpecificOutput"]["additionalContext"])
    if event == "Stop":
        verdict = run("route_enforce.py", {"session_id": session, "transcript_path": None,
                                           "last_assistant_message": turn_text(data["transcriptPath"])})
        if verdict.strip() and json.loads(verdict).get("decision") == "block":
            return {"decision": "continue", "reason": json.loads(verdict)["reason"]}
    return {}


if __name__ == "__main__":
    result = {}
    if int(os.environ.get("AGENT_DELEGATION_DEPTH") or 0) < 1:
        try:
            result = handle(sys.argv[1], json.load(sys.stdin))
        except Exception as e:  # a routing nudge must never break the session
            print(f"agy-hook: {e}", file=sys.stderr)
    print(json.dumps(result))
