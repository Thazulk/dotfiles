# Agent Routes

## Local policy: equal Codex and Claude entry points

Codex and Claude are equal primary agents. Continue implementation in the current
session with its selected model. Use the other agent for independent advice; never
self-delegate. The upstream routing tables below describe model choices and peer
fallbacks, not a requirement to switch from Claude to Codex.
Use `agent-route <class> --agent codex|claude` (or `AGENT_ROUTING_AGENT`);
session environment is detected when available. Both helpers default to read-only
(Claude plan mode, Codex read-only sandbox); `--write` as the first argument delegates
edits behind an approval rule. `agent-route --peer` prints the peer command; above
`AGENT_ROUTE_SPILL` percent of the caller's plan window the peer goes first. Claude plan
percentages come from the `claude-statusline-quota` status line. Linux and macOS (bash 3.2).
Upstream verification dates describe source evidence, not tests on this machine.

Plan-then-implement (upstream "Claude plans, Codex implements") runs from either host;
see the `agent-workflow` skill. Claude host: plan in-session, delegate implementation with
`agent-ask-codex --write` or `/codex:rescue`. Codex host: plan via `agent-ask-claude`,
implement in-session. Roles swap on request or when `agent-route` puts the peer first.
Upstream Oktatron delivery/`pr-review` skills and review-authority doc, mini `toolkit-sync`,
`agent-failover`/QA standby and `agent-health` v2 are not imported (host/organization specific).



> Windows: follow [WINDOWS.md](WINDOWS.md) before using the Mac commands below.

Fast helpers:

- Health: `agent-health`
- Ask Codex: `agent-ask-codex [--write] [--model M] [--effort E] [--cd DIR] <prompt-or-file>`
- Ask Claude: `agent-ask-claude [--write] [--model M] [--effort E] [--cd DIR] <prompt-or-file>`
- Blind review by the other agent: `xreview [--staged|--range REF] [--peer claude|codex|gemini]` (default peer: the other agent).
- Hand work to the other plan on request: `agent-route <class> --peer`, then run the printed command.
- Permissions: Codex `~/.codex/rules/agent-routing.rules` lets read-only helpers leave the
  sandbox (network, `~/.claude`) and prompts for `agent-ask-claude --write`; Claude settings
  allow the helpers and ask for `agent-ask-codex --write`. Pass flags, not `VAR=value`
  prefixes: env-prefixed commands never match these rules.
- Ask Gemini: `agent-ask-gemini <prompt-or-file>` (default model `gemini-3.8-flash`; API transport with `GEMINI_API_KEY`/`GOOGLE_API_KEY` or macOS Keychain `agent-gemini-api-key`, else the native `gemini` CLI login; `GEMINI_TRANSPORT=api|cli` forces one; home `.env` files are never read)

Routing defaults:

- Cheap sanity: Claude Haiku first; Gemini Flash or Codex as fallbacks.
- Code implementation: Codex first.
- Claude-to-Codex: use `agent-ask-codex` for fast Codex CLI advice/execution from Claude. Default sandbox is read-only; pass `--write` first only when edits are intended.
- Codex-to-Claude: `agent-ask-claude` mirrors it: plan mode by default, `--write` runs Claude in `auto` permission mode (`CLAUDE_WRITE_MODE` overrides).
- Independent planning/review: Claude via `agent-ask-claude`.
- Implementation, review, long-running work, and ordinary Codex fallbacks: GPT-6.1 Sol; hard/orchestrate: GPT-6 Astra. Reviews use read-only mode; select with `agent-route review`.
- Claude's installed Codex plugin uses app-server (`/codex:review --base <base>` read-only, `/codex:rescue` for authorized implementation; keep automatic stop-review off); `agent-ask-codex` is the CLI fallback. Do not configure the removed `codex mcp-server` command. Claude MCP exposes tools, not a live model conversation; use `agent-ask-claude` for an opinion.
- Prefer installed/authenticated CLIs, then available API/MCP connectors; use a browser when these cannot complete the task, login or visual verification requires it, or the user requests it.

Shared memory:

- Store: `$HOME/.agent-memory/memory.json`
- Guarded server: `$HOME/.agent-memory/.server/bin/memory-server.js`
- Status/doctor: `NPM_CONFIG_CACHE=/private/tmp/codex-npm-cache npx -y github:dan-calin/shared-agent-memory status`
- Never call `read_graph` during normal work. Search 1-3 keywords, save one terse observation at task end.

Gemini notes:

- `agent-route` skips routes whose CLI is missing (Gemini: `node` with an API key, else `gemini`) and makes no live provider calls; `AGENT_ROUTE_LIVE_PROBE=1` re-enables the Codex probe when its quota looks exhausted. Exit 1 when no route is available.
- Use `agent-ask-gemini` for reliable headless Gemini advice from Codex or Claude.
- Repair interactive Gemini CLI separately only if interactive Gemini is needed.
- Antigravity Free now lists Hydrogen only (local catalog/vendor docs checked 2026-12-07). Do not call the removed Antigravity Flash slugs. `agent-ask-gemini` and `xreview --peer gemini` keep their existing Flash API/CLI default; catalog visibility does not prove generation quota or project reliability. Hydrogen remains a validation candidate, not an automatic route replacement. No Pro/Neon billing change.

## Peer usage-limit fallback

A confirmed usage limit on the requested peer triggers a fresh **host-native
subagent**, without asking for confirmation: Codex uses a Codex subagent instead
of Claude; Claude uses a Claude subagent instead of Codex. This is a host
delegation rule, not a shell helper pretending to spawn a native subagent.
An unknown quota estimate alone is not a confirmed limit. Honor active limit
cooldowns; do not repeatedly probe the blocked peer. Give the subagent the
original role and a self-contained brief; planning/review is read-only. Keep
matrix models, attempt caps and required CI/QA/external review gates. Report
the substitution. If the host is limited too or cannot spawn a subagent, preserve
a checkpoint and report the blocker. Do not enable a new paid route.

Local rule: the mandatory pre-PR blind review by the agent that did not implement
is cross-provider evidence, so a same-provider subagent does not replace it. If
that peer is limited, tell the user and wait for its reset.

## Codex sandbox to Claude

Codex runs `agent-ask-claude` outside its sandbox: plain-flag calls match
`~/.codex/rules/agent-routing.rules`; otherwise use approved host execution
(`sandbox_permissions="require_escalated"`). Keep Claude in read-only plan mode
unless `--write` was approved. On macOS, the seatbelt sandbox cannot access the
host Claude session; `agent-ask-claude` and `xreview`'s Claude peer return **77**
before launching Claude, with an explicit escalation instruction. No arguments
still returns usage exit **2**. The helpers do not self-escape or remove sandbox
environment flags; host execution remains subject to approval.

A sandboxed `claude auth status` can falsely report signed out. Treat that as
unverified and check status through authorized host execution before requesting
login. Do not copy Keychain values, tokens or auth files into the sandbox, change
credentials, or start automatic login/refresh loops. If approved execution is
unavailable or denied, report the access blocker; preserve the peer quota
fallback and project authorization gates. A metadata check is not an inference test.

## Claude login reliability

Use the [supported native CLI](https://code.claude.com/docs/en/setup), not a
launcher into Claude Desktop's private bundled executable. Preserve existing
settings and Keychain credentials; authenticate separately on each device.
Native CLI and Desktop may still share login state, so this does not establish
that an upstream refresh failure is fixed. `claude auth status` reports stored
login metadata only; it does not verify inference or candidate-model access.
Avoid periodic login-status polling or custom token-refresh loops; diagnose a
failed normal request instead. After repairing a login, restart stale idle
sessions before retrying; do not kill active work or delete credentials. MCP
service authorization is separate from Claude login.
