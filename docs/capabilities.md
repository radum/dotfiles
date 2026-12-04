# Dotfiles Capabilities & Reference

A living guide to what these dotfiles can do once installed — organized by capability so you can quickly recall shortcuts, aliases, tools, and workflows, and so an AI agent can keep it updated as your configs evolve.

> **Scope:** Reflects active configurations in `configs/` and `taskfiles/` (excluding `_clean/`). Optional/dormant setups are clearly marked in [Optional & Dormant Extras](#optional--dormant-extras).

## Contents

- [Quick Reference (Everyday Cheatsheet)](#quick-reference-everyday-cheatsheet)
- [1. Interactive Fuzzy Finding & Search (Television)](#1-interactive-fuzzy-finding--search-television)
- [2. Directory Navigation & Filesystem](#2-directory-navigation--filesystem)
- [3. Shell Editing, Assistance & Prompt](#3-shell-editing-assistance--prompt)
- [4. Shell History & Command Logging](#4-shell-history--command-logging)
- [5. Version Control (Git & Jujutsu)](#5-version-control-git--jujutsu)
- [6. Terminal, Editor & Appearance](#6-terminal-editor--appearance)
- [7. AI Coding Agent Tooling (Pi, Herdr & OpenCode)](#7-ai-coding-agent-tooling-pi-herdr--opencode)
- [8. Runtimes, Package Managers & Dev Utilities](#8-runtimes-package-managers--dev-utilities)
- [9. macOS Utilities](#9-macos-utilities)
- [10. Dotfiles Automation & Local Overrides](#10-dotfiles-automation--local-overrides)
- [Optional & Dormant Extras](#optional--dormant-extras)
- [Maintenance Guide (For Agents)](#maintenance-guide-for-agents)

---

## Quick Reference (Everyday Cheatsheet)

| Trigger / Command | What it does | Powered by |
| --- | --- | --- |
| `Ctrl+T` | Context-aware fuzzy autocomplete for files, dirs, git branches/diffs, docker images, etc. | Television |
| `Ctrl+R` / `↑` | Fuzzy search full SQLite shell history (`Enter` runs, `Tab` edits) | Atuin |
| `z <name>` / `zi` | Jump to frecently visited directory / interactive jump | Zoxide |
| `Alt+←` / `Alt+→` | Walk directory history back/forward (on empty prompt) or move by word | Zephyr `editor` |
| `f` | Fix the previous failed command interactively | `pay-respects` |
| `Ctrl+X Ctrl+E` | Edit the current command line in `nvim` | Zephyr `editor` |
| `Ctrl+X Ctrl+S` | Prepend `sudo` to the current command | Zephyr `editor` |
| `Ctrl+X Ctrl+C` | Copy current command line to clipboard | Zephyr `editor` |
| `Ctrl+Z` | Background current app, or press again at prompt to `fg` it back | Zephyr `editor` |
| `Ctrl+Space` | Expand the alias under your cursor | Zephyr `editor` |
| `alz` | Fuzzy-search all your Zsh aliases | Alias + Television |
| `preview` | Fuzzy-browse files with syntax-highlighted `bat` preview | Alias + Television |
| `l` / `lt` | Detailed file list with Git status / 2-level directory tree | `lsd` |
| `cat <file>` | Syntax-highlighted file viewer with Git diff markers | `bat` |
| `extract <file>` | Extract almost any archive format (`.tar.gz`, `.zip`, `.7z`, etc.) | Zinit `OMZP::extract` |
| `git s` / `git d` / `git l` | Short status / diff with stat / 20-commit graph | Git aliases + `hunk` |
| `git go <branch>` | Switch to branch (creating it if needed) | Git alias |
| `git undo` / `git forget` | Undo last commit (keep changes) / discard unstaged changes | Git aliases |
| `tv opencode-sessions` | Browse and resume (or delete) OpenCode sessions | Television cable |
| `/find` / `/find-all` | Search current or all Pi coding-agent sessions (Telescope-style) | Pi `session-finder` |

---

## 1. Interactive Fuzzy Finding & Search (Television)

> **Sources:** `configs/television/config.toml`, `configs/television/cable/`, `configs/zsh/.zshrc`, `configs/zsh/zsh-aliases.zsh`

[Television (`tv`)](https://github.com/alexpasmantier/television) is your primary fuzzy-finder TUI, styled with the **Catppuccin** theme in landscape split layout (50% preview pane).

### Shell Smart Autocomplete (`Ctrl+T`)

Type a command and press **`Ctrl+T`** to launch a context-matched Television channel automatically:

| Command prefix you type | Channel opened |
| --- | --- |
| `cd`, `ls`, `rmdir`, `z` | `dirs` |
| `cat`, `bat`, `less`, `head`, `tail`, `vim`, `nano`, `cp`, `mv`, `rm`, `touch`, `chmod`, `chown`, `ln`, `tar`, `zip`, `unzip`, `gzip`, `gunzip`, `xz` | `files` |
| `git checkout`, `git switch`, `git branch`, `git merge`, `git rebase`, `git pull`, `git push` | `git-branch` |
| `git add`, `git restore` | `git-diff` |
| `git log`, `git show` | `git-log` |
| `nvim`, `code`, `hx`, `git clone` | `git-repos` |
| `docker run` | `docker-images` |
| `alias`, `unalias` | `alias` |
| `export`, `unset` | `env` |
| Anything else | `files` (fallback) |

> **Keybinding note:** Television configures `Ctrl+R` for shell history, but **Atuin** initializes after `tv` in `configs/zsh/.zshrc` and takes over `Ctrl+R` (and `↑`). Television owns `Ctrl+T`.

### Direct Commands & Aliases

| Command | What it does |
| --- | --- |
| `preview` | Alias for `tv files` — browse files with `bat` syntax preview |
| `alz` | Alias for `alias \| tv` — fuzzy-search all Zsh aliases |
| `tv <channel>` | Open any cable channel directly (e.g. `tv text`, `tv zoxide`, `tv git-repos`) |
| `tv list-channels` | List all installed channels |
| `tv update-channels` | Pull the latest community cable channel definitions |

### Inside Television: Keybindings

| Key | Action |
| --- | --- |
| `↑`/`↓`, `Ctrl+P`/`Ctrl+N`, `Ctrl+K`/`Ctrl+J` | Move selection |
| `Tab` / `Shift+Tab` | Multi-select items |
| `Enter` | Confirm selection (or run channel's default action) |
| `Ctrl+T` | Toggle Remote Control (switch channels on the fly) |
| `Ctrl+X` | Toggle Action Picker (see channel-specific actions) |
| `Ctrl+S` | Cycle channel sources (e.g. normal vs. hidden files in `files`/`dirs`/`text`) |
| `Ctrl+Y` | Copy selected entry to clipboard |
| `Ctrl+O` | Toggle preview panel |
| `PgUp` / `PgDn` | Scroll preview panel half-page |
| `Ctrl+F` | Cycle preview modes |
| `Ctrl+L` | Toggle landscape/portrait layout |
| `Ctrl+R` | Reload source |
| `Ctrl+H` | Toggle help panel |
| `F12` | Toggle status bar (`files` channel overrides `F12` to open in `$EDITOR`) |
| `Ctrl+↑` / `Ctrl+↓` | Previous/next search query in channel history (`files` channel binds `Ctrl+↑` to go to parent dir) |
| `F1` / `F2` / `F3` / `F4` | Quick-switch to `files` / `dirs` / `env` / `opencode-sessions` |

### Notable Pre-Installed Channels (`configs/television/cable/`)

Over 90 cable channels are symlinked into `~/.config/television/cable`:

- **Files & Code:** `files`, `dirs`, `text` (ripgrep + open at line in `$EDITOR`), `todo-comments` (find `TODO`/`FIXME`/`HACK`/`BUG` and jump to line), `recent-files`, `dotfiles` (browse & edit `~/.config`), `downloads`, `pdf-files`, `images`
- **Git & GitHub:** `git-repos` (`Enter` shell, `Ctrl+E` editor), `git-branch`, `git-diff`, `git-log`, `git-reflog`, `git-stash`, `git-files`, `git-worktrees`, `git-tags`, `git-remotes`, `git-deletions`, `git-submodules`, `gh-prs`, `gh-issues`
- **Jujutsu (`jj`):** `jj-log`, `jj-diff`, `jj-bookmark`, `jj-files`, `jj-workspaces`, `jj-op-log`, `jj-remotes`
- **Shell & System:** `zoxide` (`Enter` cd, `Ctrl+D` remove from zoxide), `alias`, `env`, `path`, `procs`, `ports`, `man-pages`, `tldr`, `brew-packages`, `ssh-hosts`, `launchd-services`, `diskutil`, `wifi`, `trash`
- **Containers, Cloud & Build:** `docker-containers`, `docker-images`, `docker-compose`, `docker-volumes`, `docker-networks`, `k8s-pods`, `k8s-services`, `k8s-deployments`, `k8s-contexts`, `aws-profiles`, `aws-buckets`, `aws-instances`, `tailscale-exit-node`, `npm-scripts`, `make-targets`, `just-recipes`, `cargo-commands`
- **AI & Sessions:** `opencode-sessions` (`Enter` resumes session, `Ctrl+D` deletes session), `tmux-sessions`, `tmux-windows`, `sesh`

---

## 2. Directory Navigation & Filesystem

> **Sources:** `configs/zsh/.zshrc`, `configs/zsh/zsh-aliases.zsh`, `configs/homebrew/Brewfile`, Zephyr `directory` plugin

### Smart Jumping (Zoxide)

- `z <query>` — jump to your highest-ranked (frecent) matching directory.
- `zi <query>` — interactive directory picker.
- `z -` — jump back to the previous directory.
- `z <query><Space><Tab>` — interactive Zsh completion powered by Zoxide.
- `tv zoxide` — browse Zoxide history with `ls` preview (`Ctrl+D` removes stale entries).

### Directory Aliases & Dirstack (Custom + Zephyr `directory`)

Every `cd` automatically pushes onto Zsh's directory stack (`auto_pushd`, `pushd_ignore_dups`, `pushd_minus`).

| Command | What it does |
| --- | --- |
| `~` | `cd ~` |
| `dt` | `~/Desktop` |
| `dl` | `~/Downloads` |
| `dof` | `~/.dotfiles` |
| `-` | `cd -` (previous directory) |
| `dirh` | Show numbered directory stack (`dirs -v`) |
| `1` .. `9` | Jump to entry `1`..`9` in the directory stack (`cd -1` .. `cd -9`) |
| `..1` .. `..9` | Global parent-path aliases (`..1` = `..`, `..2` = `../..`, `..3` = `../../..`, works inside commands too) |
| `up [N]` | Go up `N` parent directories (defaults to `1`) |
| `prevd` / `nextd` | Fish-style backward/forward directory history (also bound to `Alt+←` / `Alt+→` on an empty prompt) |

### Listing, Viewing, Searching & Archives

`LS_COLORS` is dynamically generated with **`vivid generate catppuccin-mocha`** and shared between `lsd` and Zsh completion menus.

| Command | What it does |
| --- | --- |
| `ls` | `lsd --group-dirs first` (icons, colors, directories first) |
| `l` | `lsd -la --git --group-dirs first` (long format, hidden files, Git status per file) |
| `lS` | `lsd -1 --group-dirs first` (single column, names only) |
| `lt` | `lsd --tree --depth 2` (2-level directory tree) |
| `cat <file>` | Aliased to **`bat`** (syntax highlighting, line numbers, Git gutter) |
| `< <file>` | Quick-view any file in `$PAGER` (`less` with case-insensitive search, colors, no wrap) |
| `fd` | Fast, `.gitignore`-aware replacement for `find` |
| `rg` (`ripgrep`) | Fast, `.gitignore`-aware recursive text search |
| `ast-grep` (`sg`) | AST-based structural code search & rewrite |
| `sd` | Intuitive find-and-replace CLI (`sed` alternative; also used internally by `zsh-path.zsh`) |
| `dust` | Visual folder-size analyzer (`du` alternative) |
| `extract <archive>` | Universal archive extractor (`OMZP::extract` via Zinit) + `7z` (`p7zip`) installed |

### Built-in Filesystem Safety Options

Enabled via Zephyr `directory` & `local-environment`:

- `NO_clobber` — `>` refuses to overwrite an existing file (use `>|` to force overwrite).
- `NO_rm_star_silent` — prompts for confirmation before running `rm *` or `rm path/*`.
- `extended_glob` & `glob_dots` — advanced globbing (`#`, `~`, `^`) and dotfiles included in globs.

---

## 3. Shell Editing, Assistance & Prompt

> **Sources:** `configs/zsh/.zshrc`, `configs/zsh/zsh-config.zsh`, `configs/zsh/zephyr/plugins/local-command-time/`, `configs/zsh/zephyr/plugins/local-environment/`, `configs/starship/starship.toml`

### Zsh Line Editor Shortcuts (Emacs Mode via Zephyr `editor`)

| Shortcut | Action |
| --- | --- |
| `Ctrl+X Ctrl+E` | Open the current command line in `$EDITOR` (`nvim`) |
| `Ctrl+X Ctrl+S` | Prepend `sudo ` to the current line |
| `Ctrl+X Ctrl+C` | Copy the current command buffer to clipboard (`pbcopy`) |
| `Ctrl+Z` | Suspend foreground app; press `Ctrl+Z` at the prompt to resume (`fg`) while preserving any half-typed command |
| `Ctrl+Space` | Expand the alias under the cursor (`glob-alias`) |
| `Esc ;` | Toggle `#` comment at the start of the line |
| `Ctrl+←` / `Ctrl+→` | Move backward/forward by word |
| `Alt+←` / `Alt+→` | Move by word, or step `prevd`/`nextd` when the prompt is empty |
| `Home` / `End` | Jump to start/end of current line; press again for start/end of multi-line buffer |
| `Ctrl+W` | Delete previous word |

### Live Typing Assistance & Plugins (Zinit + Zephyr + `pay-respects`)

- **Syntax highlighting (`z-shell/F-Sy-H`):** Real-time command coloring (`max-length` raised to `2000`).
- **Autosuggestions (`zsh-users/zsh-autosuggestions`):** Fish-style ghost suggestions from history (`→` / `End` to accept).
- **Alias reminders (`djui/alias-tips`):** Prints a tip whenever you type a full command that you already have an alias for.
- **Command correction (`pay-respects`):**
  - Type **`f`** after a failed command to get an interactive fix suggestion.
  - Press **`Ctrl+X Ctrl+X`** for inline command suggestion/correction.
  - Automatic `command_not_found_handler` suggests fixes for typos.
- **Rich Tab Completions:** Zephyr `compstyle` + `completion`, `zsh-users/zsh-completions`, Homebrew site-functions, Catppuccin-colored completion lists, plus custom completion for **`pi`** (`configs/zsh/completions/_pi`).
- **Long Command Timer (`local-command-time`):** Automatically prints `Time: Xh:XXm:XXs` after any command that runs **≥ 120 seconds** (`ZSH_COMMAND_TIME_MIN_SECONDS=120`).
- **Job Control Defaults:** Background jobs are not killed on shell exit (`NO_hup`, `NO_check_jobs`, `NO_bg_nice`), report status immediately (`notify`), and show long-format job listings.

### Prompt (Starship)

Configured in `configs/starship/starship.toml`:

- Prompt symbol: `󰘧` (bold green on exit 0, bold red on error).
- Full directory path without repo truncation (`truncate_to_repo = false`).
- Git branch (truncated at 18 chars with ``), status, commit, and state indicators.
- Language indicators for Go, Lua, Nix shell, .NET, and Node.js (Node only probes when `package.json`, `.node-version`, `.nvmrc`, `.tool-versions`, or `node_modules` is present — avoiding slowdowns in non-Node repos).
- `command_timeout = 2000` ms to accommodate slower shims.

### Easter Eggs

- `clear` has a **10% chance** of running 3 seconds of `cmatrix` before clearing the screen (`configs/zsh/zsh-aliases.zsh`).
- Login prints a `fortune -s` adage if `fortune` is installed (`zlogin`); logout prints a Douglas Adams or Truman Burbank quote (`zlogout`).

---

## 4. Shell History & Command Logging

> **Sources:** `configs/atuin/config.toml`, `configs/zsh/zsh-config.zsh`, `configs/zsh/.zshrc`, `configs/zsh/functions/generate-log-files`, Zephyr `history` plugin

### Atuin (Primary Interactive History)

- **`Ctrl+R`** — opens Atuin's compact (`style = "compact"`) fuzzy search over your SQLite history database.
- **`↑` arrow** — opens Atuin filtered by what you've already typed.
- **`Enter`** executes the selected command immediately (`enter_accept = true`); press **`Tab`** to place it on the prompt for editing.
- **Sync v2** enabled (`records = true`); built-in secrets filter avoids saving AWS keys, GitHub PATs, Slack tokens/webhooks, and Stripe keys.

### Zsh Native History (Zephyr `history`)

- Retention raised to **10,000,000** entries (`HISTSIZE` and `SAVEHIST`).
- Leading space hides sensitive commands (`hist_ignore_space`); duplicates are deduplicated; `!` history expansions verify before running (`hist_verify`).
- Built-in aliases:
  - `hist` — `fc -li` (list history with timestamps)
  - `histsync` — `fc -RI` (import/sync history from file)
  - `history-stat` — top 10 most frequently used commands

### Daily Plain-Text Audit Logs (`~/.logs/`)

- A zero-fork Zsh `preexec` hook (`configs/zsh/zsh-config.zsh`) logs every command to `~/.logs/shell-history-YYYY-MM-DD.log` as `<timestamp> <PWD> <command>`.
- Commands starting with a leading space are **skipped** (safe for secrets).
- **`generate-log-files`** (autoloaded Zsh function in `configs/zsh/functions/`): prompts for a `YYYY-MM-DD` start date and pre-creates empty daily log files through December 31 of that year.

---

## 5. Version Control (Git & Jujutsu)

> **Sources:** `configs/git/.gitconfig.local`, `configs/git/.gitignore_global`, `configs/jujutsu/config.toml`, `taskfiles/git.yml`, `taskfiles/shell.yml`, `configs/homebrew/Brewfile`, `configs/mise/config.toml`

### Git Aliases

| Alias | Expansion / Behavior |
| --- | --- |
| `git c "msg"` | `commit -am` (stage modified/deleted tracked files and commit) |
| `git up` | `pull` (rebases automatically via `pull.rebase = true`) |
| `git p` | `push` (auto-creates upstream & pushes annotated tags) |
| `git s` | `status -s` (short status) |
| `git l` | Last 20 commits as a colored one-line graph |
| `git d` | Clear screen and show `--patch-with-stat` diff against `HEAD` |
| `git go <branch>` | Switch to `<branch>`, creating it if it doesn't exist |
| `git tags` | `tag -l` (sorted by semver) |
| `git branches` | `branch -a` (sorted by most recent commit date) |
| `git remotes` | `remote -v` |
| `git contributors` | `shortlog --summary --numbered` |
| `git ls` | Compact colored log with branch/tag decorations and author |
| `git ll` | Same as `git ls`, plus per-file `--numstat` |
| `git lnc` | Plain, no-color log (for piping to Unix tools) |
| `git lds` | Oneline log with short dates (`YYYY-MM-DD`) |
| `git ld` | Oneline log with relative dates (`2 days ago`) |
| `git le` | `log --oneline --decorate` |
| `git la` | List all configured Git aliases |
| `git forget` | `checkout .` (discard all unstaged working tree changes) |
| `git undo` | `reset HEAD~` (undo last commit, keeping changes in working tree) |

### Git Behaviors & Diff Tooling

- **Pagers & Diffs:**
  - Default Git pager: **`hunk pager`** (`npm:hunkdiff` via Mise).
  - `git difftool`: launches **`difftastic`** (`difft`) for syntax-aware structural diffs.
  - Also installed: **`git-delta`** (`delta`), **`revdiff`** (interactive terminal diff/file reviewer), and **`git-recent`** (see recently checked-out branches).
  - Binary files diff via `hexdump -v -C`; copy and rename detection enabled (`diff.renames = copies`).
- **Rebase, Merge & Push Ergonomics:**
  - `pull.rebase = true`, `rebase.autoSquash = true`, `rebase.autoStash = true`, `rebase.updateRefs = true`.
  - `rerere.enabled = true` + `rerere.autoupdate = true` (records and auto-reapplies conflict resolutions).
  - `push.autoSetupRemote = true` (no more `--set-upstream` on new branches) + `push.followTags = true`.
  - `init.defaultBranch = main`, `merge.log = true`, `help.autocorrect = 1`, `core.editor = nvim -f`.
  - Git LFS filter configured; macOS Keychain (`osxkeychain`) or Linux `cache` credential helper configured by `taskfiles/git.yml`.
- **Global `.gitignore` (`~/.gitignore_global`):** Automatically ignores OS files (`.DS_Store`, `Thumbs.db`, `._*`), compiled binaries/bytecode, `.env*.local`, `.jj/`, local Mise overrides (`.mise.local.toml`, `mise.local.toml`), and `/CLAUDE.local.md`.

### Jujutsu (`jj`)

- Installed via `cargo-binstall` (`taskfiles/shell.yml`); identity is auto-populated from global Git `user.name`/`user.email` into `~/.config/jj/conf.d/user.toml`.
- **Git colocation enabled by default** (`colocate = true`), so `jj` works seamlessly alongside Git repos.
- **Safety:** Any commit whose description matches `private:*` is treated as a private commit and blocked from pushing (`private-commits = 'description(glob:"private:*")'`).
- **Signing & UI:** `sign-on-push = true`, built-in diff editor (`:builtin`), bookmarks sorted newest-first (`author-date-`).

---

## 6. Terminal, Editor & Appearance

> **Sources:** `configs/ghostty/config.ghostty`, `configs/ghostty/shaders/`, `configs/editorconfig/.editorconfig`, `configs/zsh/.zshrc`, `configs/zsh/zsh-aliases.zsh`

### Ghostty Terminal

- Frosted background blur (`background-blur-radius = 20`) and `mouse-hide-while-typing = true`.
- Active custom GLSL shader: `configs/ghostty/shaders/cursor.glsl`.
- **Ready-to-swap shaders** in `configs/ghostty/shaders/`: `crt.glsl`, `galaxy.glsl`, `glitchy.glsl`, `retro-terminal.glsl`, `space.glsl`, `starfield-colors.glsl`.

### Editors & Code Style

- **`EDITOR=nvim`** (Neovim installed via Homebrew), **`VISUAL=code`** (VS Code), **`BROWSER=open`** (macOS).
- **Global `.editorconfig`** symlinked to `~/.editorconfig`: UTF-8, LF line endings, final newline, trim trailing whitespace (disabled for `*.md`), tabs width 4 by default, 2-space indent for `*.yml`, `package.json`, `tsconfig.json`, and JS/CSS tool configs.
- **`editorconfig` alias:** copies `~/.dotfiles/configs/editorconfig/.editorconfig` into the current project directory.

### Unified Theme

Catppuccin is configured consistently across Television (`catppuccin`), `LS_COLORS` via `vivid` (`catppuccin-mocha`), and Pi (`catppuccin-macchiato`).

---

## 7. AI Coding Agent Tooling (Pi, Herdr & OpenCode)

> **Sources:** `configs/pi/`, `configs/zsh/completions/_pi`, `configs/homebrew/Brewfile`, `configs/television/cable/opencode-sessions.toml`

### Pi Extensions (`~/.pi/agent/extensions/`)

| Extension | Command / Trigger | What it does |
| --- | --- | --- |
| **`session-finder`** | `/find [query]`<br>`/find-all [query]` | Telescope-style search over the current Pi session (all branches) or every session on disk (incremental SQLite FTS5 trigram index). Supports prefixes: `u:`/`user:`, `a:`/`llm:`, `t:`/`tool:`, `tc:`/`call:`, `tr:`/`result:`, `cwd:<dir>`, `"phrase"`. Keys: `Tab`/`S-Tab` role filter, `Ctrl+S` toggle scope, `Ctrl+U`/`Ctrl+D` scroll preview, `Enter` jump/switch to message. |
| **`save-md`** | `/save-md <name>` | Saves the latest assistant response as `<name>.md` in the current working directory (excludes thinking/tool blocks, refuses to overwrite existing files). |
| **`pi-skill-toggle`** | `/toggle-skills` | Interactive overlay to toggle discovered skills between **agent-invocable** and **manual-only** (`Space` toggle, `Ctrl+S` apply & reload). |
| **`git-interceptor`** | Automatic on `bash` git calls | Prevents interactive editor hangs (`GIT_EDITOR=true`, `GIT_SEQUENCE_EDITOR=true`, `GIT_MERGE_AUTOEDIT=no`) and **blocks `--no-verify`** so agents cannot bypass Git hooks. |
| **`continue-after-compaction`** | Automatic on `session_compact` | Automatically steers Pi to inspect the persisted JSONL session branch, recover context, and continue unfinished work after compaction. |
| **`herdr-agent-state`** | Automatic inside Herdr | Reports Pi session metadata and live agent status (`working` / `blocked` / `idle`) to Herdr over its IPC socket. |
| **`whimsical`** | Automatic on each turn | Displays rotating whimsical working status messages while Pi thinks. |

### Pi Theme & Shell Completion

- **Theme:** `catppuccin-macchiato` (`configs/pi/agent/themes/catppuccin-macchiato.json`).
- **Dynamic Zsh completion (`configs/zsh/completions/_pi`):** Tab-completes `pi` subcommands (`install`, `remove`, `update`, `list`, `config`, `auth`, `mcp`), available models/providers, thinking levels, tools, sessions for the current directory, installed packages, MCP servers, themes, and `@file` prompt references.

### Herdr & OpenCode

- **`herdr`** (installed via Homebrew): Terminal manager for running multiple coding agents across projects, integrated with Pi via `herdr-agent-state`.
- **OpenCode via Television:** Run `tv opencode-sessions` (or press `F4` inside `tv`) to preview, resume (`Enter`), or delete (`Ctrl+D`) OpenCode sessions.

---

## 8. Runtimes, Package Managers & Dev Utilities

> **Sources:** `configs/mise/config.toml`, `configs/homebrew/Brewfile`, `configs/zsh/zsh-aliases.zsh`, `configs/zsh/zsh-path.zsh`, `configs/curl/.curlrc`, Zephyr `homebrew` plugin

### Mise Polyglot Runtime & Tool Manager

Activated automatically in Zsh (`eval "$(mise activate zsh)"`). Globally managed tools:

- **Languages & Runtimes:** Node `v26`, Bun (`latest`), Python (`latest`) + `uv`, Rust (`latest` with `rust-analyzer` & `clippy`), Go (`latest`).
- **CLI Tools via Mise:** `cargo-binstall`, `cargo-nextest`, `sd`, `hunkdiff` (Git diff pager), `usage` (Mise task completions), `slsa-verifier`, `cosign`.
- **PATH Priority (`configs/zsh/zsh-path.zsh` & `.zshrc`):** Prepends `$PNPM_HOME/bin`, `$HOME/.local/bin`, and `$CARGO_HOME/bin` ahead of system bins; deduplicates `PATH`/`FPATH`.

### Homebrew Helpers

`HOMEBREW_NO_ANALYTICS=1` is set automatically by Zephyr's `homebrew` plugin.

| Command | What it does | Source |
| --- | --- | --- |
| `brewup` | `brew update && brew upgrade && brew cleanup` | Zephyr `homebrew` |
| `brewinfo` | Print descriptions for all installed leaf formulae | Zephyr `homebrew` |
| `brewdeps` / `brew-deps` | Show installed packages alongside their dependencies | Zephyr / `zsh-aliases.zsh` |

### Dev, Networking & System Utilities

| Tool / Alias | What it does |
| --- | --- |
| `mprocs` | Run multiple dev processes in parallel with separate interactive output panes |
| `localias` | Manage custom local domain aliases for local dev servers |
| `quien` | Interactive domain intelligence TUI (WHOIS, DNS, mail, SSL/TLS, HTTP headers, SEO, tech stack) |
| `pandoc` | Universal document converter (kept on main `PATH` for Obsidian integration) |
| `tldr` | Concise, example-driven man pages |
| `htop` | Interactive process viewer |
| `ping` | Aliased to `prettyping --nolegend` (colored visual latency output) |
| `curl` | Configured via `~/.curlrc`: 60s connect timeout, follows redirects (`location`), progress bar, shows errors, browser-like `User-Agent` |
| `ip` | Print public IP (via OpenDNS) |
| `localip` | Print local `en0` IP address (macOS) |
| `ips` | List all local IPv4/IPv6 addresses |
| `get-env` | Print all environment variables sorted (`print -lio $(env)`) |
| `t` | Print current time (`HH:MM`) |
| `copyssh` | Copy `~/.ssh/id_rsa.pub` to clipboard (`pbcopy`) |
| `docker_prune` | `docker system prune --volumes -fa` (remove all unused Docker data & volumes) |

---

## 9. macOS Utilities

> **Sources:** Zephyr `macos` plugin, `configs/zsh/zsh-aliases.zsh`, `configs/zsh/functions/wifi-password`

### Finder & File Helpers (Zephyr `macos`)

| Command | What it does |
| --- | --- |
| `ofd` | Open the current working directory in Finder |
| `cdf` | `cd` into the frontmost Finder window's directory |
| `pushdf` | `pushd` into the frontmost Finder window's directory |
| `pfd` | Print the POSIX path of the frontmost Finder window |
| `pfs` | Print the POSIX paths of currently selected Finder items |
| `peek <file>` | Open macOS Quick Look preview from the terminal |
| `trash <files...>` | Move files safely to macOS Trash via Finder |
| `showfiles` / `hidefiles` | Toggle visibility of hidden dotfiles in Finder |
| `rmdsstore [dir]` | Recursively delete `.DS_Store` files |

### Docs, Audio, DNS & Wi-Fi

| Command | What it does |
| --- | --- |
| `manp <cmd>` | Render a man page as PDF and open it in Preview.app |
| `mand [-d docset] <query>` | Open a man page or docset query in Dash.app |
| `lmk [message]` | Speak `"Process complete."` (or custom message) via macOS `say` (e.g. `npm run build && lmk`) |
| `flushdns` | Flush the macOS DNS cache (`dscacheutil` + `mDNSResponder`) |
| `stfu` / `pumpitup` | Mute output volume / set volume to 100% |
| `wifi-password` / `copywifipw` | Prompt for SSID and read/copy Wi-Fi password from Keychain *(note: marked WIP/TODO in `configs/zsh/functions/wifi-password`)* |

---

## 10. Dotfiles Automation & Local Overrides

> **Sources:** `setup.sh`, `Taskfile.dist.yml`, `taskfiles/*.yml`, `docs/configuration.md`

### Task Commands (run from `~/.dotfiles`)

| Command | What it does |
| --- | --- |
| `task` / `task -l` | List available tasks |
| `task install` | Full machine setup: `system:install` → `dot:install` → `mise:install:tools` → `shell:install` |
| `task dot:install` | Create dirs (`~/bin`, `~/.ssh`, `~/.cargo`) and symlink all configs (supports `ON_EXISTING=replace\|skip` or `FORCE=true`) |
| `task system:install` | Install Homebrew + `Brewfile` (macOS), Mise, configure Git, create `~/.logs`, `~/personal`, `~/work` |
| `task mise:install:tools` | Install all tools declared in `configs/mise/config.toml` |
| `task shell:install` | Install Starship/Atuin/fzf/Zoxide (Linux), Jujutsu + identity, Prezto, Zephyr, and Zinit |
| `task update` | Update Zinit and all Zinit plugins (`shell:zinit:update`) |

*(Note: `taskfiles/mise.yml` also defines `update` (`up`) and `outdated` tasks, currently excluded from root `Taskfile.dist.yml`.)*

### Machine-Specific & Secret Overrides

Customize a machine without dirtying this repository:

- **Shell secrets & overrides:** `~/.localrc` (sourced automatically by `configs/zsh/.zshrc`)
- **Git personal/work config:** `~/.gitconfig` (automatically includes symlinked `~/.gitconfig.local`)
- **Jujutsu identity:** `~/.config/jj/conf.d/user.toml`
- **SSH local hosts:** `~/.ssh/config.local`

---

## Optional & Dormant Extras

These exist in the repository but are **not** activated automatically by `task install`:

- **`configs/homebrew/BrewfileExtra.sh`** — Manual script with curated extra CLI tools (`jq`, `httpie`, `ffmpeg`, `imagemagick`, `hyperfine`, `tokei`, `glow`, `navi`, `tailspin`, `jnv`, `onefetch`, `mkcert`, `tmux`, `ncdu`, `gdu`, `up`, `watchman`, `asciinema`, `yt-dlp`, `mitmproxy`, `nmap`, `shellcheck`, etc.).
- **`configs/homebrew/BrewfileMacOS.sh`** — Manual script for GNU `coreutils`, `moreutils` (e.g. `sponge`), `findutils`, and `ios-webkit-debug-proxy`.
- **`configs/node/node-global-modules.sh`** — Manual script for global npm tools (`nodemon`, `np`, `local-web-server`, `doctoc`, `cross-env`, `git-stats`, `@11ty/eleventy`, `@sitespeed.io/throttle`, `node-gyp`).
- **`configs/zsh/zephyr/plugins/local-fzf/`** — Dormant while evaluating Television (commented out in `configs/zsh/.zshrc`). If re-enabled, adds `**` fuzzy completion, `falias`, and helper scripts in `bin/`: `fif`, `fzf-grep-edit`, `fzf-kill`, `fzf-git-branch`, `fzf-git-checkout`, `fzf-vscode`, `d-rm`, `d-stop-container`, `d-image-rm`.

---

## Maintenance Guide (For Agents)

When updating these dotfiles, keep this document accurate by following these rules:

1. **Ignore `_clean/`** — never document files from `_clean/`.
2. **Organize by capability** — add new features to the capability section matching what the user can *do*, rather than creating raw per-file dumps.
3. **Check active vs. dormant status** — verify a file is actually symlinked in `taskfiles/dotfiles.yml` or sourced in `configs/zsh/.zshrc` before listing it as active; put manual/disabled items under [Optional & Dormant Extras](#optional--dormant-extras).
4. **Watch keybinding precedence** — tools initialized later in `configs/zsh/.zshrc` override earlier bindings (e.g., Atuin overrides Television's `Ctrl+R`; `pay-respects` overrides Zephyr's `Ctrl+X Ctrl+X`). Note any overrides explicitly.
5. **Keep Quick Reference tight** — only update [Quick Reference](#quick-reference-everyday-cheatsheet) for high-frequency daily shortcuts or commands.

### Source-of-Truth Map

| When these files change… | Update these section(s) |
| --- | --- |
| `configs/television/config.toml`, `configs/television/cable/*` | [1. Interactive Fuzzy Finding & Search](#1-interactive-fuzzy-finding--search-television) |
| `configs/zsh/zsh-aliases.zsh`, `configs/zsh/functions/*` | [Quick Reference](#quick-reference-everyday-cheatsheet), [2. Directory Navigation](#2-directory-navigation--filesystem), [8. Dev Utilities](#8-runtimes-package-managers--dev-utilities), [9. macOS Utilities](#9-macos-utilities) |
| `configs/zsh/.zshrc`, `configs/zsh/zsh-config.zsh`, `configs/zsh/zsh-path.zsh`, `configs/zsh/zephyr/**` | [2. Directory Navigation](#2-directory-navigation--filesystem), [3. Shell Editing, Assistance & Prompt](#3-shell-editing-assistance--prompt), [4. Shell History & Command Logging](#4-shell-history--command-logging), [Optional & Dormant Extras](#optional--dormant-extras) |
| `configs/starship/starship.toml` | [3. Shell Editing, Assistance & Prompt](#3-shell-editing-assistance--prompt) |
| `configs/atuin/config.toml` | [4. Shell History & Command Logging](#4-shell-history--command-logging) |
| `configs/git/*`, `configs/jujutsu/config.toml`, `taskfiles/git.yml` | [5. Version Control (Git & Jujutsu)](#5-version-control-git--jujutsu) |
| `configs/ghostty/**`, `configs/editorconfig/.editorconfig` | [6. Terminal, Editor & Appearance](#6-terminal-editor--appearance) |
| `configs/pi/**`, `configs/zsh/completions/_pi` | [7. AI Coding Agent Tooling](#7-ai-coding-agent-tooling-pi-herdr--opencode) |
| `configs/mise/config.toml`, `configs/homebrew/Brewfile`, `configs/curl/.curlrc` | [8. Runtimes, Package Managers & Dev Utilities](#8-runtimes-package-managers--dev-utilities) |
| `configs/homebrew/BrewfileExtra.sh`, `BrewfileMacOS.sh`, `configs/node/node-global-modules.sh` | [Optional & Dormant Extras](#optional--dormant-extras) |
| `Taskfile.dist.yml`, `taskfiles/*.yml`, `setup.sh` | [10. Dotfiles Automation & Local Overrides](#10-dotfiles-automation--local-overrides) |
