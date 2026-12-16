<!-- 2026-12-16: Google AI Ultra 5x active and Codex cancelled (ends 2027-01-13), both user-reported; agy 1.5.31 catalog and quota windows checked; roles reassigned by the user, no benchmark run. -->
<!-- 2026-12-13: Google AI Pro active; Antigravity CLI 1.5.30 catalog, quota windows, read-only enforcement and Neon/Hydrogen generation checked on this account; project reliability unverified. -->
<!-- Partial verification 2026-12-07: local Antigravity catalog and vendor Free-plan availability changed; Flash API/free-tier rates unchanged; candidate inference and comparative project reliability remain unverified. -->
<!-- verified: 2026-09-11 -->
<!-- OpenAI prices and model IDs verified: 2026-09-23; Codex ChatGPT access checked: 2026-09-23 -->
<!-- Claude candidate IDs and prices verified against vendor docs: 2026-09-23; account access unverified -->
<!-- GPT-6.1 Sol specs/prices and local catalog checked: 2026-10-01; CLI inference access unverified -->
<!-- Claude listed-row pricing and Gemini 3.8 Flash pricing/free-tier terms verified: 2026-10-12; full reliability audit not completed -->
<!-- Claude/Gemini listed pricing and vendor lifecycle review verified: 2026-10-19; no account/model benchmark claims refreshed -->
<!-- GPT-6.1 Terra API ID/pricing and installed Codex catalog verified: 2026-11-02; inference access and comparative reliability unverified -->
<!-- Candidate catalog/pricing checked: 2026-11-16; local Claude 2.1.325 IDs and Gemini model metadata verified; inference access and comparative project reliability unverified. -->
# Model Matrix
<!-- Partial review 2026-11-30: GPT-6.2 API/credit rates and local Codex catalog, current Claude/Gemini catalogs/pricing/lifecycle and published coding evidence checked; account inference and comparative project reliability remain unverified. -->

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

Fable/Mythos model IDs, pricing, and migration docs verified: 2026-11-10. Earlier inference checks were blocked by expired OAuth. Claude reauthentication and planning succeeded on 2026-11-16; model-specific entitlement remains unverified.

Shared by Claude Code, Codex and Antigravity. Pick the cheapest row that clears the task's reliability bar, then fall back down the chain when a quota is exhausted. Check with `agent-quota` first; pick with `agent-route <class>`.

## Classes

| Class | Use for | Primary | Fallback 1 | Fallback 2 | Codex (last, until 2027-01-13) |
|---|---|---|---|---|---|
| `cheap` | renames, formatting, boilerplate, log triage, bulk mechanical edits | **Gemini 4 Neon (high)** | Gemini 4 Hydrogen | Claude Haiku 4.5 | gpt-6.1-sol |
| `code` | features, bugfixes, refactors — the default | **Gemini 4 Neon (high)** | Claude Sonnet 5 | — | gpt-6.1-sol, gpt-6-astra |
| `long` | long-running implementation, whole-repo sweeps, long-context reads | **Gemini 4 Neon (high)** | Claude Sonnet 5 | Claude Opus 5 | gpt-6.1-sol |
| `plan` | implementation plans and design decisions, read-only | **Claude Opus 5** | Claude Fable 5.2 | Gemini 4 Neon | gpt-6-astra |
| `review` | code/PR review, final review, regression checks, read-only | **Claude Opus 5** | Gemini 4 Neon | — | gpt-6.1-sol, gpt-6-astra |
| `hard` | architecture, tricky debugging, complex security analysis | **Claude Opus 5** | Claude Fable 5.2 | Gemini 4 Neon | gpt-6-astra, gpt-6.1-sol |
| `orchestrate` | coordinating subagents, implementation/review loops, multi-agent decisions | **Claude Opus 5** | Claude Sonnet 5 | Gemini 4 Neon | gpt-6-astra, gpt-6.1-sol |

User-selected 2026-12-16: execution follows the largest allowance (AI Ultra), not a measured
reliability ranking, so Claude reviews every Gemini diff. Without `agy`, Gemini 3.8 Flash
(API/gemini CLI) stands in read-only for `cheap`, `code` and `long`. `agent-route` drops Codex
after the date in `agent-quota` (`CODEX_PLAN_ENDS`); set it to `None` for a new subscription.
Older notes below that name Codex as the default describe its models, not today's roles.

## Cost per 1M tokens (in/out; verification dates above)

| Model | In | Out | Context | Note |
|---|---|---|---|---|
| Codex gpt-6-luna | $0.10 | $0.50 | 1.05M | cheap/high-volume candidate; ChatGPT Codex account returns 400, so not routed |
| Gemini 3.8 Flash | $0.75 | $3.75 | 1M | API/gemini-CLI fallback when `agy` is missing; absent from the Antigravity Pro catalog; intro API pricing through 2026-12-31 |
| Gemini 4 Hydrogen | $1.50 | $7.50 | 1M | `cheap` fallback; on the AI Ultra plan via `agy` |
| Gemini 4 Neon | $3.00 | $15.00 | 1M | default for `cheap`, `code`, `long`; on the AI Ultra plan via `agy`; no API free tier |
| Gemini 4 Carbon | $4.00 | $20.00 | 1M | on the AI Ultra plan, not routed: Neon scores as high for less quota |
| Claude Haiku 4.5 | $1.00 | $5.00 | 200K | only non-1M Claude |
| Codex gpt-6.1-terra | $1.00 | $5.00 | 500K local / 1.05M API | optional scoped-fix/visual-reasoning candidate; not automatically routed |
| Codex gpt-6-sol | $2.00 | $10.00 | 1.05M | optional coding candidate; ChatGPT Codex account returns 400, so not routed |
| Codex gpt-6.1-sol | $2.00 | $10.00 | 1.05M | default for implementation/long-running work; user-selected 2026-10-01; app configured |
| Codex gpt-6.2-sol | $2.00 | $10.00 | 500K local | optional implementation only with the stricter independent review above; not the default |
| Codex gpt-6.2-astra | $8.00 | $40.00 | 272K local | premium candidate only; account inference and project reliability unverified; no automatic routing |
| Gemini 3.1 Pro | $2.00 | $12.00 | 1M | best $/long-context |
| Claude Sonnet 5 | $2.00 | $10.00 | 1M | current standard price |
| Claude Opus 5.5 | $4.00 | $20.00 | 1M | optional coding/review candidate; account access unverified |
| Claude Opus 5 | $5.00 | $25.00 | 1M | coding/agentic default |
| Codex gpt-6-astra | $10.00 | $50.00 | 1.05M | premium Codex model; excellent for implementation, review, and subagent orchestration, but expensive |
| Claude Fable 5.2 | $8.00 | $40.00 | 1M | replaces Fable 5/5.1 for premium Claude escalation; model-specific access unverified |
| Claude Mythos 5.2 | $8.00 | $40.00 | 1M | verified organizations only; entitlement unverified; no automatic routing |

API list prices do not predict subscription quota consumption. Included usage, model effort, speed mode and purchased credits have separate rules; verify the vendor subscription/credit rate card before comparing total task cost.

## Pinned and banned

- **Temporary Fast mode, user-selected 2026-12-03:** Codex only: until 2027-01-01 00:00 Europe/Budapest, always use Fast mode for supported Codex runs, including Codex subagents and Codex calls launched by Claude or another agent. This rule does not apply to Claude or Gemini model execution. Preserve the selected model and reasoning effort; do not substitute Ultrafast. From that date use Standard for Codex unless requested otherwise. If Codex Fast is unavailable, report it and continue in Standard.

- **Codex, when it is used: `gpt-6.1-sol` for implementation, review, long-running work, and ordinary Codex fallbacks.** User-selected; older Codex fallback retired on 2026-10-12. Keep `gpt-6-astra` for premium hard work, orchestration, and review escalation.
- **GPT-6.2 Sol: optional implementation, stricter verification (user-selected 2026-11-27).** `gpt-6.1-sol` remains the default. `gpt-6.2-sol` may implement explicitly scoped work; before acceptance, inspect the complete diff against requirements, run focused tests and applicable project gates, and obtain an independent read-only review from `gpt-6.1-sol` (Astra for justified escalation). Resolve blocking findings and recheck affected behavior; self-review by 6.2 Sol alone is insufficient. Record unrun checks and residual risks. Do not promote it automatically or add unbounded review loops.
- **Codex: avoid `gpt-5.6-*` for now.** Keep the existing instruction-following regression ban until a fix is verified.
- **Claude: `claude-opus-5` for hard work, `claude-sonnet-5` for volume, `claude-haiku-4-5` for cheap.** Never downgrade tier to save cost without the user asking.
- **Fable/Mythos: use `claude-fable-5-2` and `claude-mythos-5-2` instead of their 5/5.1 versions.** User-selected 2026-11-10. Fable is the premium Claude escalation; Mythos requires confirmed organization access and explicit selection. These IDs do not rename the Opus, Sonnet, or Haiku families.
- **Effort is the cheaper lever than model choice.** On Opus 5 / Sonnet 5, `effort: low` for subagents and simple tasks, `high` as the sweet spot, `max` only when correctness beats cost.

## Routing rules

Peer-limit fallback (user-authorized 2026-11-27): when a requested peer is usage-limited, the host automatically delegates that role to a fresh native subagent: Codex substitutes a Codex subagent for Claude; Claude substitutes a Claude subagent for Codex or Gemini. Use the selected task model, scoped brief and existing attempt caps. Planning/review stays read-only; do not retry a confirmed-limited peer, enable new paid billing, or bypass required external review/CI/QA. Report the substitution; if the host cannot delegate, checkpoint and report the blocker. Local rule: the mandatory pre-PR blind review by the non-implementing agent is not replaced by a same-provider subagent; if that peer is limited, tell the user and wait for its reset.

Review default, user-selected 2026-12-16 (replaces GPT-6.1 Sol from 2026-10-09): `agent-route review`, Claude Opus 5, read-only. Review alone does not imply the `hard` class.

1. Run `agent-quota`, then `agent-route <class>`. EXHAUSTED is a cost signal, not a wall: purchased Codex credits may still serve. Routing uses local evidence by default; a live one-word probe runs only with explicitly authorized `AGENT_ROUTE_LIVE_PROBE=1`. Catalog visibility and an offline route are not proof of inference access.
1b. **Top-up costs real money; quota does not.** When Codex quota is spent, `agent-route` demotes Codex below already-paid options but keeps the selected class's Codex model. Inside quota, `code` and `long` use `gpt-6.1-sol`; `hard` and `orchestrate` intentionally use `gpt-6-astra`.
2. **Capability floor beats per-token price.** Downgrading only pays where the task is genuinely easy. Use Astra for hard implementation, review, and orchestration when one strong run is cheaper than multiple weaker retries.
3. Match the model to the goal, not the budget. Pick the class by what the task actually is; let the router handle cost inside that class. Downgrading the class itself to save money is how a 10-minute task becomes an afternoon.
4. Start at the right class, then escalate only when output fails a real check.
5. Prefer one well-scoped call at high effort over three retries at low effort; retries cost more than the tier upgrade.

2026-12-16 Google AI Ultra 5x (user-reported, replaces AI Pro): [Google](https://antigravity.google/docs/plans/) gives Ultra the highest five-hour and weekly limits, so there still is a weekly window; `agent-quota` shows both. The page gives no absolute numbers. AI credit overages are a switch in agy `/config`; our helper keeps them off per run.

2026-12-13 Google AI Pro (user-selected subscription; supersedes the Antigravity parts of the 2026-12-07 note below): `agy models` lists `gemini-4-neon`, `gemini-4-carbon`, `gemini-4-hydrogen` (low/medium/high, Neon and Hydrogen also xhigh), `gemini-pro-orchestrator`, `gemini-pro-orchestrator-neon`, `gemini-pro-orchestrator-argon`, and Claude Opus/Sonnet 5.5. Gemini models share one 5-hour and one weekly window, and the Claude models have their own; cheaper models drain a window more slowly. `agent-quota` reads these from `agy usage --json`. Neon is the Gemini default because [Artificial Analysis](https://artificialanalysis.ai/models/gemini-4-neon) rates it 62 at xhigh and 60 at high versus 60 for [Carbon](https://artificialanalysis.ai/models/gemini-4-carbon) at high, at a lower [list price](https://aistudio.google.com/docs/pricing). These are vendor-neutral aggregates, not results on our projects, so Codex and Claude keep the primary routes. `agent-ask-gemini` is read-only by default; `--write` runs agy's auto mode with network and all MCP servers, checked on macOS with agy 1.5.30. Purchased AI credits stay off. The [Antigravity terms](https://antigravity.google/terms) let Google use interactions to improve its models unless the account opts out in settings; check that before sending private code.

2026-12-07 surface-specific availability: the installed `agy models` catalog now lists only `gemini-4-hydrogen-low`, `gemini-4-hydrogen-medium`, `gemini-4-hydrogen-high` and `gemini-4-hydrogen-xhigh`; the former Antigravity Flash slugs are absent. [Google's model table](https://antigravity.google/docs/models/) places Flash on Enterprise only and Hydrogen on Free/Plus, with a capacity-dependent weekly quota described in [Plans](https://antigravity.google/docs/plans/). Do not request the removed Antigravity Flash slugs. Keep the existing `gemini-3.8-flash` API/helper route: Antigravity catalog absence is not API retirement. Hydrogen is a potential read-first replacement, not an automatic promotion; validate project reliability before changing that route. No Pro/Neon billing change is authorized.

OpenAI Standard short-context prices above are per 1M input/output tokens. GPT-6 Sol and Luna are listed in the local cache and official API catalog, but neither is usable through this machine's current ChatGPT-backed Codex CLI. The cache is not proof of account access.

## Optional candidates (not automatic routes)

| Exact model ID | Consider for | Local evidence (2026-09-23 unless noted) |
|---|---|---|
| `gpt-6.2-sol` | optional scoped implementation with stricter verification above | 2026-11-30: exact ID in installed Codex catalog; Standard API $2 input / $10 output per MTok rechecked; user permits implementation with independent review; account inference and comparative project reliability unverified; no automatic routing |
| `gpt-6.2-astra` | possible premium replacement only after representative reliability checks and user approval | 2026-11-30: exact ID in installed Codex 0.167.0 catalog; Standard API $8 input / $40 output per MTok versus current Astra $10/$50; account inference and comparative project reliability unverified; keep current hard/orchestrate routes |
| `gpt-6.1-terra` | scoped fixes with runnable checks, visual reasoning, bounded computer use, writing | 2026-11-02: exact ID in installed Codex 0.162.1 catalog; 500K context, low default effort; inference access and comparative reliability unverified |
| `gpt-6-sol` | preferred alternative for implementation and long-running tasks | cached; CLI returned HTTP 400: unsupported with this ChatGPT account; enable only after access verification |
| `gpt-6-luna` | cheap mechanical work with deterministic validation | cached; same CLI account rejection |
| `claude-opus-5-5` | independent planning, coding, review | 2026-11-16: exact ID present in installed Claude 2.1.325; $4 input / $20 output per MTok; inference/account access and comparative project reliability unverified |
| `claude-sonnet-5-5` | ordinary Claude coding/review fallback after a representative comparison | 2026-11-16: exact ID present in installed Claude 2.1.325; $2 input / $10 output per MTok; no automatic route change; inference/account access and project reliability unverified |
| `claude-haiku-5-5` | bounded cheap tasks with deterministic validation | 2026-11-16: exact ID present in installed Claude 2.1.325; $0.10 input / $0.50 output per MTok up to 100K input, $0.50 / $2.50 above 100K; inference/account access and project reliability unverified |
| `gemini-4-hydrogen` | read-first analysis and a potential Flash peer replacement after matched-task checks | 2026-11-16: account Models API GET returns the exact ID with generateContent support; API free tier listed, paid $1.50 input / $7.50 output per MTok; 2026-12-07: exact Antigravity low/medium/high/xhigh slugs in local catalog; vendor lists Free-plan access with weekly limits; remaining account allocation, generation and project reliability unverified; 2026-12-13: generation works on AI Pro; now the `cheap` fallback |
| `claude-fable-5-2` | difficult reasoning or long-running work where existing choices fall short | 2026-11-16: login repaired and planning works; this exact model's generation access remains unverified; routed as requested |
| `claude-mythos-5-2` | corresponding Mythos work for verified organizations | 2026-11-16: login repaired; organization/model entitlement unverified; explicit selection only |

2026-11-16 candidate review: [Claude catalog](https://platform.claude.com/docs/en/models/overview) and [pricing](https://platform.claude.com/docs/en/about-claude/pricing) confirm the 5.5 IDs/rates above. Listed cache-read prices per MTok are $0.20 for Opus 5.5, $0.10 for Sonnet 5.5, and $0.01 for Haiku 5.5 up to 100K input ($0.05 above). Haiku's short-input API rates are 90% below Haiku 4.5; this is not a measured subscription quota saving. Claude was reauthenticated on November 16 and the planning call succeeded; individual candidate generation access and comparative project reliability remain unverified. Preserve Fable/Mythos 5.2 and the current automatic routes.

[Google's November 12 Hydrogen announcement](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) and [API pricing](https://aistudio.google.com/docs/pricing#gemini-4-hydrogen) distinguish API free-tier access from paid Antigravity availability. Paid Hydrogen costs twice the promotional 3.8 Flash input/output rates through December 31; both list $1.50/$7.50 from January 1. Free API content may be used to improve Google's products; do not send private project content without checking applicable terms. [Artificial Analysis, checked November 16](https://artificialanalysis.ai/models/gemini-4-hydrogen), reports Intelligence Index 51/high and 54/xhigh versus 31 for 3.8 Flash, but xhigh is slower and more verbose. This aggregate score does not establish equal or better reliability on our coding tasks. [A November 6 cross-provider code-review preprint](https://arxiv.org/abs/2611.10098) found no hidden-test pass/fail improvement among 40 completed workflows in a small 12-issue study; it does not justify automatic extra review loops or a blanket model ranking. No paid generation or local benchmark was run for this refresh. Partial verification does not reset the full-reliability datestamp.

Choose a candidate only after an account-access check and a representative task check. Keep existing class routes until reliability is demonstrated; never silently replace the hard/orchestrate model with a cheaper candidate. User-reported Sol/Luna reliability concerns are a reason for caution, not a verified regression claim.

Fable/Mythos 5.2: 1M API context, 128K max output, adaptive thinking always on, default high effort. Standard API prices per 1M tokens: $8 input, $40 output, $0.20 cache reads, $10 five-minute cache writes, $16 one-hour writes. [Fable docs](https://platform.claude.com/docs/en/models/fable-5-2/overview), [Mythos docs](https://platform.claude.com/docs/en/models/mythos-5-2/overview), [migration guide](https://platform.claude.com/docs/en/models/fable-5-2/migration-guide). No representative local reliability benchmark was run. Claude was reauthenticated on 2026-11-16; successful planning is not evidence of entitlement to both 5.2 models.

GPT-6.1 Terra, checked 2026-11-02: [vendor model docs](https://developers.openai.com/api/docs/models/gpt-6.1-terra) list Standard short-context prices per 1M tokens: $1 input, $0.05 cached input, $1.25 30-minute cache writes ($2.50 for 12 hours), $5 output. Above 272K input, full-request input/cache rates double and output is 1.5x. API context is 1.05M and max output 128K; the installed Codex catalog advertises 500K context. [Vendor selection guidance](https://developers.openai.com/api/docs/guides/model-selection) calls for matched-task comparisons with Sol. No evidence here establishes equal coding reliability, so Sol and Astra routes remain pinned.

GPT-6.1 Sol, checked 2026-10-01: Standard API prices per 1M tokens are $2 input, $0.10 cached input, $2.50 cache writes, $10 output for prompts up to 272K input tokens. Above 272K, the full request costs $4/$0.20/$5/$15 respectively. API context is 1.05M, max output 128K; API reasoning efforts are low/medium/high/xhigh/max (medium default; none/minimal unsupported). App-specific limits and efforts may differ. User selected this as the default on 2026-10-01 and reports GPT-6 works well; no controlled reliability benchmark or CLI inference test was run. The 5.6 ban remains unchanged. [Official GPT-6.1 Sol documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol).

Sources for newly checked IDs/prices: [OpenAI pricing](https://developers.openai.com/api/docs/pricing), [OpenAI models](https://developers.openai.com/api/docs/models), [Claude models](https://platform.claude.com/docs/en/models/overview), [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing). These are API prices, not measured subscription quota multipliers; older rows and reliability claims were not re-verified.

2026-10-12 refresh: existing Claude price rows are unchanged. [Google pricing](https://ai.google.dev/gemini-api/docs/pricing) confirms Gemini 3.8 Flash API free-tier input/output and paid $0.75/$3.75 through 2026-12-31, then $1.50/$7.50 from 2027-01-01. API free-tier content may be used to improve Google's products; do not assume Antigravity has identical terms or account limits. Account quotas, current regression reports, and end-to-end model reliability were not re-verified; retain current routes and the original full-verification datestamp.

## Cost tiers the router enforces

2026-10-19 lifecycle review: current routed Claude models remain active in the [vendor lifecycle table](https://platform.claude.com/docs/en/about-claude/model-deprecations); listed Claude and Gemini Flash prices are unchanged. [Google release notes](https://ai.google.dev/gemini-api/docs/changelog) state that deprecated Gemini 3.7 Flash requests now route to 3.8 Flash, so the helper no longer retries the same backend under that old ID. Gemini 4 Argon has no API free tier and is not adopted. No replacement earned a reliability promotion; current routes and bans stay in place. Independent regression coverage and representative local benchmarks remain unverified, so the original full-verification datestamp is retained.

| Tier | Meaning | Members |
|---|---|---|
| `paid-for` | subscription already bought; marginal cost zero until exhausted | Claude Code, Codex **inside quota**, Gemini |
| `COSTS $` | real per-token spend | Codex **on top-up** — always last within a class; Astra is the expensive premium Codex route |

### Partial scheduled review: 2026-11-30

[OpenAI API rates](https://developers.openai.com/api/docs/pricing) are $8/$40 for
6.2 Astra versus $10/$50 for Astra, a 20% input/output reduction; cache reads are
$0.40 versus $1 per MTok. Sol 6.2 and 6.1 both cost $2/$10 with $0.10 cache reads.
For 6.2, 30-minute/12-hour cache writes cost $10/$20 (Astra), $2.50/$5 (Sol).
Above 272K input, full-request input/cache rates double and output is 1.5x.
These API rates are not included-subscription usage measurements.
[The current credit card](https://learn.chatgpt.com/docs/pricing) lists identical
Standard 6.1/6.2 Sol rates: 50 input, 2.5 cached, 250 output credits per MTok.
Do not infer a blanket 6.2 Sol subscription saving from launch anecdotes.

[VulcanBench, November 19](https://vulcanbench.com/models/gpt-6-2-sol.html)
reports all hidden tests passed across 115 runs on 23 tasks at five efforts;
6.2 Sol matched 6.1 at higher effort and led by 2.2-2.5 points at Low/Medium.
Runtime ranged 2.8-11.3 minutes per task; $0.23-$0.55 is solver-only API-equivalent
cost, excluding review/retries. This suite is not our projects.
[Artificial Analysis, checked November 30](https://artificialanalysis.ai/models/gpt-6-2-astra)
places 6.2 Astra Max among leading intelligence models but slower than average
per task; aggregate intelligence does not establish coding or orchestration
reliability. Keep 6.1 Sol as default, 6.2 Sol optional with independent review,
and Astra as premium. A 6.2 Astra promotion needs matched-task evidence and approval.

[Claude's current catalog](https://platform.claude.com/docs/en/models/overview)
and [pricing](https://platform.claude.com/docs/en/about-claude/pricing) retain
Fable/Mythos 5.2 and the listed 5.5 candidates/rates. No route promotion is earned
without project evidence. [Google pricing](https://aistudio.google.com/docs/pricing)
still lists Hydrogen API free tier, while Neon has no free tier; neither replaces
the verified Flash route. Flash's paid introductory rates still end December 31.
No paid benchmark or candidate inference probe was run. Full-verification date
remains unchanged; partial checks do not prove account access or project reliability.

2026-12-07 partial review: current vendor catalogs and listed model prices do not
justify changes to the selected Codex or Claude routes. [sudo L7 v3, December 2](https://arxiv.org/abs/2611.30517)
reports Sonnet 5.5 ahead of Opus 5.5 on 60 difficult tasks, but uses different
harnesses and three attempts per task; this is evidence to retain Sonnet 5.5 as
an evaluation candidate, not proof on our projects. Flash API rates remain
$0.75/$3.75 per MTok until December 31, then $1.50/$7.50; Hydrogen API rates are
$1.50/$7.50 with a listed free tier ([Google pricing](https://aistudio.google.com/docs/pricing)).
Antigravity's Free-plan migration is an availability correction, not a measured
speed, quality or token-saving claim. No candidate inference or benchmark was run;
retain the original full-audit datestamp and existing route defaults.
