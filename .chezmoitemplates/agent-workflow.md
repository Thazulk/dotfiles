---
name: agent-workflow
description: Shared plan-then-implement flow across Claude, Gemini and Codex (Claude plans and reviews, Gemini implements by default; works from any host, roles swappable), with bounded review. Use for implementation, review fixes, and agent setup updates.
---

# Shared agent workflow

Default roles: **Claude plans → Gemini implements → checks → Claude reviews → handoff.**
Claude, Gemini (`agy`) and Codex are equal hosts: the flow starts from any of them, and the
host session owns the task end to end. Swap roles when the user asks, or when `agent-route`
puts another agent first (plan window at `AGENT_ROUTE_SPILL`, or the default role's quota is
exhausted). Codex is the last fallback while its plan lasts (until 2027-01-13).

| Host | Plan | Implement |
|------|------|-----------|
| Claude | Claude plans in-session | `agent-ask-gemini --write ...` |
| Gemini | `agent-ask-claude <brief>` (plan mode) | Gemini implements in-session |
| Codex | `agent-ask-claude <brief>` (plan mode) | `agent-ask-gemini --write ...` |
| Swapped, Claude host | `agent-ask-gemini <brief>` (read-only) | Claude implements in-session |
| Swapped, Gemini host | Gemini plans in-session | `agent-ask-claude --write ...` |
| Codex implements | Claude plans | `agent-ask-codex --write ...` or `/codex:rescue` |

An edit smaller than its brief stays in the host session.

Get the exact command from `agent-route <class> [--peer]`; `--write` goes first and
asks for approval. A delegated run never delegates again (`AGENT_DELEGATION_DEPTH`).

**Company-guideline repos** (repo root has `.company-agents.json`): the implementer
must present its own plan and receive approval in a later message, so a one-shot
`--write` run only returns a plan. All three helpers take two steps in one peer session:
`agent-ask-codex|agent-ask-claude|agent-ask-gemini --plan <brief>` (read-only; prints the session id) →
show the plan to the developer and stop → after their explicit approval in chat,
`agent-ask-codex|agent-ask-claude|agent-ask-gemini --write --approve <session-id> "<their approval,
verbatim>"`. Never write the approval yourself; requested changes go back as another
plan round, not as approval. An in-session implementer follows the same gate itself.
Other repos keep the one-shot flow.

1. **Inspect, then plan.** Read requirements, affected source and repo rules. Check
   `agent-quota`. The planner returns a short read-only plan: files/contracts,
   acceptance criteria, focused checks, risks and rollback. Send a self-contained
   brief (goal, absolute repo path, files, known failures, answer format); do not
   delegate tiny local checks. If the requested peer hits a confirmed usage limit or
   active cooldown, give the same role to a fresh host-native subagent without asking
   (Codex subagent when Claude is limited, Claude subagent when Codex or Gemini is limited):
   scoped brief, read-only, matrix model; report it, count it within the attempt caps,
   and do not call the limited peer again. An unknown quota estimate is not a limit.
   If the host is limited too, checkpoint and report. Other planner failures: say so
   and ask before replacing it.
2. **Implement.** Gemini: `gemini-4-neon` at high effort. Codex: `gpt-6.1-sol`, Astra for justified hard work; optional
   `gpt-6.2-sol` needs the stricter checks in `~/.claude/MODEL-MATRIX.md`, including an
   independent read-only 6.1 Sol review. Claude: Sonnet 5,
   Opus 5 for hard work. One writer per worktree; preserve unrelated changes. Smallest
   complete scope; leave one runnable regression check for non-trivial logic. Before
   publishing, fetch the base and check `git merge-base --is-ancestor origin/<base> HEAD`;
   if stale, rebase a clean task-owned branch, resolve understood conflicts keeping both
   intents, abort and report ambiguous ones, then rerun checks for the new SHA.
   Force-pushing published history needs explicit owner authorization.
3. **Verify the delegated result.** The host reads the diff and runs the relevant
   checks itself; peer output is advice, not evidence. Never label unrun checks passing.
4. **Bounded review.** Mandatory before every PR, without a separate request: one
   fresh review by the agent that did not implement, whichever agent started
   (`xreview` sends the diff blind; in a Claude session pass `--peer claude` when Gemini
   wrote it, so a fresh Claude run reviews). A same-provider
   subagent does not replace it: if that peer is limited, tell the user and wait for
   the reset. Classify findings as
   fix / already fixed / incorrect / out of scope / needs information, with evidence.
   One fix pass and one follow-up review; do not rotate reviewers to evade the cap.
   Never weaken validation, security, accessibility or tests.
5. **Handoff.** Confirm acceptance criteria and current-head checks. Report skipped or
   unverified scenarios and remaining risk. No merge, deploy or force-push without
   separate authorization. Remove only this flow's clean, fully pushed worktrees.

Report each peer call in one line: `-> <agent>: <task>` / `<- <agent>: <verdict>`.

**Setup upkeep:** change the chezmoi source (`~/.local/share/chezmoi`), run
`python3 tests/check_agent_setup.py`, `chezmoi apply`, then commit. Upstream
`agent-routing-toolkit` updates are merged into chezmoi, keeping this symmetry.
