# Agent Routes

## Local policy: equal Codex, Claude and Gemini entry points

Codex, Claude and Gemini (`agy`) have equal access and any of them can host a task; the host
session owns checks and completion. Roles differ (user-selected 2026-12-16): Claude plans,
reviews and orchestrates, Gemini 4 Neon at high effort executes on the AI Ultra plan, and
Codex is the last fallback until its cancelled plan ends on 2027-01-13. Never self-delegate.
Use `agent-route <class> --agent codex|claude|gemini` (or `AGENT_ROUTING_AGENT`);
session environment is detected when available. Both helpers default to read-only
(Claude plan mode, Codex read-only sandbox); `--write` as the first argument delegates
edits behind an approval rule. `agent-route --peer` leaves the caller out; an agent above
`AGENT_ROUTE_SPILL` percent of its plan window moves behind the others. Claude plan
percentages come from the `claude-statusline-quota` status line. Linux and macOS (bash 3.2).
Upstream verification dates describe source evidence, not tests on this machine.

Plan-then-implement (upstream "Claude plans, Codex implements"; here Gemini implements) runs
from any host; see the `agent-workflow` skill. Claude host: plan in-session, delegate with
`agent-ask-gemini --write`. Gemini host: plan via `agent-ask-claude`, implement in-session.
Roles swap on request or when `agent-route` puts another agent first.
Upstream Oktatron delivery/`pr-review` skills and review-authority doc, mini `toolkit-sync`,
`agent-failover`/QA standby and `agent-health` v2 are not imported (host/organization specific).



> Windows: follow [WINDOWS.md](WINDOWS.md) before using the Mac commands below.

Fast helpers:

- Health: `agent-health`
- Ask Codex: `agent-ask-codex [--write] [--model M] [--effort E] [--cd DIR] <prompt-or-file>`
- Ask Claude: `agent-ask-claude [--write] [--model M] [--effort E] [--cd DIR] <prompt-or-file>`
- Blind review by the other agent: `xreview [--staged|--range REF] [--peer claude|codex|gemini]` (default peer: Claude; Gemini from a Claude session, so add `--peer claude` there for a diff Gemini wrote).
- Hand work to another agent on request: `agent-route <class> --peer`, then run the printed command.
- Permissions: Codex `~/.codex/rules/agent-routing.rules` lets read-only helpers leave the
  sandbox (network, `~/.claude`) and prompts for `agent-ask-claude --write`; Claude settings
  allow the helpers and ask for `agent-ask-codex --write`. Pass flags, not `VAR=value`
  prefixes: env-prefixed commands never match these rules.
- Ask Gemini: `agent-ask-gemini [--write] [--plan|--approve ID] [--model M] [--effort E] [--cd DIR] <prompt-or-file>`, read-only unless `--write` comes first (agy only). Uses the Antigravity CLI (`agy`, Google AI Ultra login, default `gemini-4-neon` at high effort) when installed. Otherwise `gemini-3.8-flash` over `GEMINI_API_KEY`/`GOOGLE_API_KEY` or macOS Keychain `agent-gemini-api-key`, else the native `gemini` CLI login (`GEMINI_TRANSPORT=agy|api|cli` forces one; home `.env` files are never read)

Routing defaults:

- Execution (`cheap`, `code`, `long`): Gemini 4 Neon at high effort first, then Gemini 4 Hydrogen (`cheap` only) and Claude.
- Thinking (`plan`, `review`, `hard`, `orchestrate`): Claude Opus 5 first, then Gemini 4 Neon.
- Codex closes every chain and drops out after 2027-01-13; everything else about it stays installed. With a new subscription set `CODEX_PLAN_ENDS = None` in `agent-quota`.
- Claude-to-Codex: use `agent-ask-codex` for fast Codex CLI advice/execution from Claude. Default sandbox is read-only; pass `--write` first only when edits are intended.
- Codex-to-Claude: `agent-ask-claude` mirrors it: plan mode by default, `--write` runs Claude in `auto` permission mode (`CLAUDE_WRITE_MODE` overrides).
- Independent planning/review: Claude via `agent-ask-claude`.
- Codex models when it is the pick: GPT-6.1 Sol for cheap/code/review/long, GPT-6 Astra for plan/hard/orchestrate. Plans and reviews use read-only mode.
- Claude's installed Codex plugin uses app-server (`/codex:review --base <base>` read-only, `/codex:rescue` for authorized implementation; keep automatic stop-review off); `agent-ask-codex` is the CLI fallback. Do not configure the removed `codex mcp-server` command. Claude MCP exposes tools, not a live model conversation; use `agent-ask-claude` for an opinion.
- Prefer installed/authenticated CLIs, then available API/MCP connectors; use a browser when these cannot complete the task, login or visual verification requires it, or the user requests it.

Shared memory:

- Store: `$HOME/.agent-memory/memory.json`
- Guarded server: `$HOME/.agent-memory/.server/bin/memory-server.js`
- Status/doctor: `NPM_CONFIG_CACHE=/private/tmp/codex-npm-cache npx -y github:dan-calin/shared-agent-memory status`
- Never call `read_graph` during normal work. Search 1-3 keywords, save one terse observation at task end.

Gemini notes:

- `agent-route` skips routes whose CLI is missing (Gemini: `agy`, else `node` with an API key, else `gemini`) and makes no model calls (the Gemini quota comes from a short `agy usage` lookup); `AGENT_ROUTE_LIVE_PROBE=1` re-enables the Codex probe when its quota looks exhausted. Exit 1 when no route is available.
- Use `agent-ask-gemini` for reliable headless Gemini advice from Codex or Claude.
- Repair interactive Gemini CLI separately only if interactive Gemini is needed.
- Google AI Ultra (5x) is active since 2026-12-16. Sign in with `agy login`, check with `agy login --status`, `agy models` and `agy usage`; `agent-quota` shows the 5-hour and weekly Gemini windows.
- A signed-out `agy` is an error, not a reason to fall back: Neon over an API key is billed per token.
- Read-only runs block writes and shell with per-run deny rules, not `--mode plan`: plan mode tries to save a plan file instead of answering.
- Read-only runs have file, web and code-intelligence MCP access but no shell: agy's sandbox always leaves the working directory writable. Connectors and servers that change outside state (Atlassian, Figma, Postman, Homebrew, Playwright, Google Workspace) need `--write`.
- `--write` runs `--mode auto`, the counterpart of Claude's auto mode: sandboxed commands with network, git dir read-only, all MCP servers. As with Claude, the file tool is not confined to the repo (a probe could write into `$HOME`), so read the diff and the report.
- A blocked action can end a headless run with exit 0 and no answer; the helper turns that into exit 1. Check `git diff` for partial edits.
- `bootstrap-ai-toolstack` registers the MCP servers in agy, imports the Claude Code plugins (`agy plugin import claude`), installs the RTK command hook (`rtk init -g --agent antigravity`) and allows the routing helpers; delegated `--write` edits ask first. Policy, skills and hooks come from `dot_gemini`.
- Remote connectors need one sign-in each: start `agy`, then `/mcp` for Atlassian (choose the server, Authenticate) and `/plugin` for the Figma and Postman plugins, whose servers are named `figma_figma` and `postman_postman`. claude.ai connectors are tied to that account and do not transfer.
- Google Drive, Docs, Sheets and Slides: [Google's MCP servers](https://developers.google.com/workspace/guides/configure-mcp-servers) need your own OAuth client. Create one in the [personal setup](https://console.cloud.google.com/auth/overview/personal?apis=ws,wsmcp,tasksmcp&clientType=web&isAgent=true) (web application, redirect `https://antigravity.google/oauth-callback`, "Use this client for an AI-powered agent"), run `bootstrap-ai-toolstack` with `GOOGLE_MCP_CLIENT_ID` and `GOOGLE_MCP_CLIENT_SECRET` set, then authenticate each server under `/mcp` in `agy`. Claude Docs has no server outside Claude.
- `~/.claude/hooks/agy-hook.py` translates agy hook events to the shared route gate and is silent in delegated runs.
- `xreview --peer gemini` uses the same helper. It is the default blind-review peer in Claude sessions.
- Opt out of data use in the Antigravity settings before sending private code.

## Peer usage-limit fallback

A confirmed usage limit on the requested peer triggers a fresh **host-native
subagent**, without asking for confirmation: Codex uses a Codex subagent instead
of Claude; Claude uses a Claude subagent instead of Codex or Gemini. This is a host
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
