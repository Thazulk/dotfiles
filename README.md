# dotfiles

Personal workstation configuration managed with [chezmoi](https://www.chezmoi.io/) and [mise](https://mise.jdx.dev/): shell, terminal, editor, and a portable AI agent toolstack.

A magyar tooling-összefoglaló és a közös agentmunkafolyamat: [AI-TOOLING.md](AI-TOOLING.md).

Targets macOS and Linux/WSL. Native Windows is best-effort (PowerShell profiles and Cursor settings only).

## Install on a clean machine

### 1. System prerequisites

| Platform | Install first |
| --- | --- |
| All | `git`, `curl` |
| macOS | Xcode Command Line Tools: `xcode-select --install` |
| Debian/Ubuntu/WSL | `build-essential`, `unzip`, `xclip` |
| Windows | WSL2 recommended; native setup covers PowerShell profiles only |

Optional, only needed by parts of the config: Cursor or VS Code, Docker or Rancher Desktop, `kubectl`, Android SDK.

### 2. Clone and apply

If you have no tooling at all, the chezmoi installer does everything in one step:

```bash
sh -c "$(curl -fsLS get.chezmoi.io)" -- init --apply https://github.com/Thazulk/dotfiles.git
```

Use the `git@github.com:Thazulk/dotfiles.git` URL instead if an SSH key is already set up on the machine. The `setup` script in this repo is the same one-liner, for bootstrapping from an existing checkout.

To install mise first and take chezmoi from it:

```bash
curl https://mise.jdx.dev/install.sh | sh
exec $SHELL -l
mise install chezmoi
chezmoi init --apply https://github.com/Thazulk/dotfiles.git
```

### 3. Install runtimes and CLIs

```bash
mise install
```

`mise install` reads `~/.config/mise/config.toml` and installs every pinned runtime and CLI listed under [Tools](#tools). Open a new shell afterwards so `.zshrc` and mise activation pick up the new binaries.

### 4. Bootstrap the AI toolstack

Not run by `chezmoi apply`; it downloads packages and edits assistant configuration:

```bash
bootstrap-ai-toolstack
check-ai-toolstack
```

It installs mise tools, registers MCP servers with Codex and Claude, installs agent plugins, and merges shared defaults and routing hooks into `~/.codex/`. In Codex, trust the hooks once via `/hooks`.

Claude Desktop starts its shared MCP pool without a project directory, so project-scoped servers (`codegraph`, `fff`, `nx-mcp`, `repowise`) are registered for Claude Code and Codex only, and stale Desktop entries are removed.

Sign in to the assistants separately:

```bash
codex login
claude auth login
```

Verify the result:

```bash
python3 ~/.local/share/chezmoi/tests/check_agent_setup.py
agent-health
agent-route code
```

Optional integrations are off by default and enabled through environment variables:

| Variable | Effect |
| --- | --- |
| `TOOLSTACK_SKIP_MISE=1` | Refresh client config without reinstalling mise tools |
| `TOOLSTACK_ENABLE_FFF=1` | Install and register the `fff` file-finder MCP |
| `TOOLSTACK_ENABLE_RTK=1` | Run `rtk init --global --codex` |
| `TOOLSTACK_ENABLE_HEADROOM=1` | Run `headroom install apply` |
| `TOOLSTACK_NX_WORKSPACE=<path>` | Pin the `nx-mcp` server to a workspace |
| `CLOCKIFY_API_KEY=<key>` | Register the Clockify MCP server |
| `GEMINI_API_KEY=<key>` | Fallback for `agent-ask-gemini` without `agy` (also read from the keychain) |

On macOS, `~/Library/LaunchAgents/com.thazulk.ai-toolstack-update.plist` runs the refresh every morning at 08:30.

### 5. First launches

```bash
nvim   # LazyVim installs editor plugins on first start
herdr
```

## Omarchy

On [Omarchy](https://omarchy.org/) (detected by `/usr/share/omarchy`), the templates adapt so Omarchy keeps working and its defaults win where both sides configure the same thing:

| Area | Behaviour on Omarchy |
| --- | --- |
| Desktop, terminal, theme | Omarchy's; only the files listed under *Omarchy customizations* are tracked |
| `~/.bashrc` | Omarchy's rc is sourced first, then `~/.config/shell/common.sh` and the bash key bindings; Omarchy's inputrc is kept in vi mode |
| git | Omarchy keeps `~/.config/git/config`; the delta and merge settings go to `~/.gitconfig`, which git reads as well |
| herdr | Merged into Omarchy's `config.toml` by a `modify_` script; keys Omarchy already sets are left alone |
| mise | Adds `claude`, `codex` and `gemini`, which Omarchy's `~/.local/bin` wrappers pin with `mise use -g` |

### Omarchy customizations

Only Omarchy files that differ from its defaults are tracked, so Omarchy
updates and migrations keep improving everything else. They apply on Omarchy
only.

| File | Notes |
| --- | --- |
| `~/.config/hypr/monitors.lua` | Per host: `.chezmoitemplates/monitors/<hostname>.lua`; hosts without one keep Omarchy's generated file |
| `~/.config/omarchy/defaults/agent` | Default agent for Omarchy's agent menu |
| `~/.config/hypr/bindings.lua` | `CTRL + ALT + SPACE` toggles the keyboard layout; `SUPER + ALT + C` opens the Claude web app |
| `~/.config/hypr/input.lua` | US + Hungarian layouts (`us,hu`), Right Alt stays AltGr |
| `~/.config/hypr/hyprland.lua` | Gothic II (Steam 39510) window rules; loads hyprmoncfg's generated monitor rules last |
| `~/.config/omarchy/shell.json` | Bar: transparent, Tailscale and hyprmoncfg widgets |
| `~/.config/hyprmoncfg/profiles/` | hyprmoncfg monitor profiles; `hdr-10-bit` is the KTC M27P6 in 10-bit HDR with gamma 2.2 SDR, 0.005–250 nits, 1.1 saturation. Edit the JSON, then `hyprmoncfg apply "hdr 10 bit"` |
| `~/.config/omarchy/shell.toml` | Shell font base size |
| `~/.config/kitty/kitty.conf` | Kitty font size |
| `~/.local/bin/kb-layout-toggle` | Keeps every keyboard on the same layout index so the bar stays in sync |

After customizing another Omarchy file (for example `~/.config/hypr/bindings.lua`
or `~/.config/omarchy/shell.json`), record it with `chezmoi add <file>`. To
record a monitor layout for a new machine, copy its `monitors.lua` to
`.chezmoitemplates/monitors/$(hostname).lua`.

## Daily use

```bash
chezmoi update          # pull the repo and apply
chezmoi diff            # preview what apply would change
chezmoi edit ~/.zshrc   # edit through the source state
chezmoi re-add ~/.foo   # pull a locally changed file back into the repo
```

After changing tracked agent defaults:

```bash
chezmoi apply
TOOLSTACK_SKIP_MISE=1 bootstrap-ai-toolstack
```

## Tools

### Dotfile management

| Tool | Why it is here |
| --- | --- |
| `chezmoi` | Applies and templates the dotfiles; handles per-OS differences |
| `mise` | Single source of pinned runtimes and CLIs, so machines match |
| `setup` | Fallback bootstrap when chezmoi is not installed yet |

### Shell and navigation

| Tool | Why it is here |
| --- | --- |
| `~/.config/shell/common.sh` | Aliases, editor, `PATH` and Go setup shared by both shells |
| `zsh` + Pure prompt | macOS shell: vi mode, completion, fzf-tab, sessionizer keys |
| `bash` | Linux and WSL shell (Omarchy's default): vi mode, the same sessionizer keys, and the systemd user `ssh-agent` socket when it exists |
| `herdr` | Terminal workspace: workspaces, tabs and panes |
| `fzf-dir` | Directory picker behind the sessionizers and `Ctrl-f`: any depth under the roots in `sessionizer-paths.conf` (default `~`), directories only, hidden and `.gitignore`d trees skipped |
| `herdr-sessionizer` | `Ctrl-h`: open or focus a Herdr workspace for a picked directory |
| `vscode-sessionizer` | `Alt-f`: open a picked directory in VS Code |

### Editor and terminal

| Tool | Why it is here |
| --- | --- |
| `nvim` / LazyVim | Main editor; plugin set pinned by `lazy-lock.json` |
| `lazygit` | Terminal git UI, themed to match |
| `superfile`, `mc` | File managers |

### CLI utilities

| Tool | Why it is here |
| --- | --- |
| `ripgrep`, `fd`, `fzf` | Search and fuzzy selection; back the sessionizers |
| `bat`, `lsd`, `delta` | Readable previews, listings, and git diffs |
| `gh` | GitHub workflow from the terminal |
| `ast-grep` | Syntax-aware search and mechanical rewrites |
| `rtk` | Filtered shell output for agent sessions |
| `usage` | CLI spec tool mise uses for completions |

### Language and build tooling

| Tool | Why it is here |
| --- | --- |
| `node`, `python`, `go`, `rust`, `java`, `zig` | Pinned language runtimes |
| `npm`, `pnpm`, `corepack`, `uv`, `maven` | Package managers used across projects |
| `nx` | Monorepo task runner |
| `nest` (`@nestjs/cli`) | NestJS project scaffolding |
| `postgres` | Local database runtime |

### AI agent toolstack

| Tool | Why it is here |
| --- | --- |
| `bootstrap-ai-toolstack` | Installs and refreshes AI CLIs, MCP servers, plugins, defaults, hooks |
| `bootstrap-ai-toolstack.ps1` | Native Windows equivalent |
| `update-ai-toolstack` | Refreshes Codex/Claude plugin marketplaces and client config |
| `check-ai-toolstack` | Read-only check of installed files, commands, and MCP entries |
| `agent-health` | Live smoke test of routing, Codex, Gemini, Claude MCP, and hooks |
| `agent-quota` | Shows Codex/Claude/Gemini quota and token-burn signals before a paid run |
| `agent-route` | Picks the agent/model class: `cheap`, `code`, `long` go to Gemini, `plan`, `review`, `hard`, `orchestrate` to Claude, Codex last; `--peer` leaves the caller out, an agent with high plan usage moves back |
| `agent-ask-codex` | Scoped headless Codex call; read-only unless `--write` comes first |
| `agent-ask-claude` | Scoped headless Claude call; plan mode unless `--write` comes first |
| `claude-statusline-quota` | Claude Code status line that caches plan usage for `agent-quota` |
| `agent-ask-gemini` | Scoped headless Gemini call through `agy` (run `agy login` once); read-only unless `--write` comes first |
| `codegraph`, `codeburn` | Wrappers that run the mise-installed binaries; `codegraph` bypasses the npm 0.2.1 launcher, which recurses |
| `matrix-evidence` | Offline freshness check for `~/.claude/MODEL-MATRIX.md` |
| `configure-agent-defaults` | Merges tracked Codex defaults into local config |
| `configure-agent-hooks` | Registers shared hooks in Codex without dropping unrelated ones |
| `agy-hook.py` | Runs the shared routing hooks below inside the Antigravity CLI |
| `route-gate.sh`, `route_enforce.py`, `cbm-*` | Hooks that force a routing decision and code-discovery order |

### MCP servers

| Server | Why it is here |
| --- | --- |
| `context7` | Current library and framework documentation |
| `codebase-memory` | Indexed project graph: symbols, call paths, architecture |
| `codegraph` | AST and code-graph analysis across languages |
| `repowise` | Repo docs, architecture, impact, and health context |
| `playwright` | Browser automation and UI testing |
| `nx-mcp` | Nx workspace graph, tasks, and docs |
| `ddgs` | Web, news, and image search |
| `homebrew` | Homebrew queries and installs on macOS |
| `codeburn` | Codebase analysis helper |
| `headroom-ai` | Context/headroom accounting |
| `fff` | Optional fast, frecency-ranked file finder |
| `clockify` | Optional time tracking; needs `CLOCKIFY_API_KEY` |

### Toolstack maintenance

`update-ai-toolstack` refreshes Codex marketplaces and every user-scoped Claude
plugin, then installs the versions declared in the mise manifest and re-registers
MCP launchers. Disabled Claude plugins stay disabled. `TOOLSTACK_SKIP_MISE=1`
skips package installation; pinned versions are advanced explicitly in the manifest.
Failures produce a nonzero exit status. Authentication remains machine-local.

The bootstrap installs Superpowers for both clients and the official
`codex@openai-codex` and `ponytail@ponytail` plugins for Claude Code.
Reload plugins or restart running clients after an update. If Claude Desktop is
running, quit it and rerun `TOOLSTACK_SKIP_MISE=1 bootstrap-ai-toolstack` to persist
its MCP config; the app can otherwise overwrite edits from its in-memory copy.

CodeGraph requires an existing `.codegraph/codegraph.db` in the current project;
its connection closing in an unindexed directory is expected. Checks and bootstrap
never create project indexes. `check-ai-toolstack` also warns when old npm globals
shadow the mise versions of Codebase Memory or ast-grep. Remove only the obsolete
npm copies after confirming the declared mise installations are present.
