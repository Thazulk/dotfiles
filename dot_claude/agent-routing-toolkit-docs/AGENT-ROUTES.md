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
Upstream Oktatron delivery skills, mini `toolkit-sync`, `agent-failover`/QA standby and
`agent-health` v2 are not imported (host/organization specific).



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
