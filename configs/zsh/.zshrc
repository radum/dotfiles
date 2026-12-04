#!/bin/zsh

###########################################################################
# Zsh                                                                     #
###########################################################################

# Shortcut to this dotfiles path is $DOTFILES.
# This is used in the zsh config files to source other files and to load custom functions.
# (Using zephyr now instead of prezto, but prezto uses this to source the modules folder in zpreztorc file)
export DOTFILES="$HOME/.dotfiles"

# Your default editor
export EDITOR='nvim'
export VISUAL='code'

# Load the main zsh config file, which contains the minimum defaults.
# Most of the configs in `zsh-config.zsh` are disabled because we are using zephyr below.
# But the plugins folder `configs/zsh/zephyr/plugins` will be loaded.
source "$DOTFILES/configs/zsh/zsh-config.zsh"

# ❯ Source other configuration files (PATHs, aliases, functions, etc.).
# Sourcing these before Zephyr/Zinit ensures tools installed in $HOME/.local/bin or $CARGO_HOME/bin
# are already on PATH when plugins or atclone hooks run.
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
source $DOTFILES/configs/zsh/zsh-path.zsh
source $DOTFILES/configs/zsh/zsh-aliases.zsh

# ❯ Source Zephyr.
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Use zstyle to specify which plugins you want. Order matters.
export ZSH_CUSTOM="$DOTFILES/configs/zsh/zephyr"
export ZFUNCDIR="$DOTFILES/configs/zsh/functions"
zephyr_plugins=(
  local-environment
  homebrew
  color
  compstyle
  completion
  directory
  editor
  helper
  history
  # Use a $ZDOTDIR/functions directory to store lazy-loaded zsh function files.
  zfunctions
  # This plugin loads macOS-specific helpers and functions. It already handles OSTYPE checks internally. So on Linux will not run.
  macos
  # [FZF-TV] Trying television for a while so FZF is disabled for now.
  # local-fzf
  local-command-time
)
zstyle ':zephyr:load' plugins $zephyr_plugins

# To use your home directory instead of using [XDG Base Directories](https://specifications.freedesktop.org/basedir-spec/latest/)
# Zephyr sets XDG Base Directories by default.
# zstyle ':zephyr:plugin:*' use-xdg-basedirs no
# Set the maximum number of history events to save in the history file.
zstyle ':zephyr:plugin:history' 'savehist' '10000000'
# Set the maximum number of events stored in memory in the internal history list.
zstyle ':zephyr:plugin:history' 'histsize' '10000000'

if [[ -s "${ZDOTDIR:-$HOME}/.zephyr/zephyr.zsh" ]]; then
  source ${ZDOTDIR:-$HOME}/.zephyr/zephyr.zsh
fi

# ❯ Source zinit.
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ZINIT_HOME="${XDG_DATA_HOME:-${HOME}/.local/share}/zinit/zinit.git"
source "${ZINIT_HOME}/zinit.zsh"

# Because we source zinit.zsh after compinit (zephyr does it in the completion plugin) we need this:
# (from https://github.com/zdharma-continuum/zinit docs)
autoload -Uz _zinit
(( ${+_comps} )) && _comps[zinit]=_zinit

# zinit plugins
# ----------------
# Order matters for Syntax Highlighting, history-substring-search, autosuggestions
# To elaborate, the relative order of loading the modules would be syntax-highlighting, history-substring-search, autosuggestions and prompt.

# F-Sy-H's default max-length (1000) is shorter than its own `fsh_theme --test` preview buffer (1191 chars).
zstyle ':fsh:config' max-length 2000

zinit ice depth"1"; zinit light z-shell/F-Sy-H
# Using Atuin and this is not needed for history search
# zinit ice depth"1"; zinit light zsh-users/zsh-history-substring-search
zinit ice depth"1"; zinit light zsh-users/zsh-autosuggestions
zinit ice depth"1"; zinit light zsh-users/zsh-completions
zinit ice depth"1"; zinit light djui/alias-tips

# Generate LS_COLORS via vivid (used by lsd and Zsh completions or other tools that rely on LS_COLORS)
if (( $+commands[vivid] )); then
  export LS_COLORS="$(vivid generate catppuccin-mocha)"
  zstyle ':completion:*:default' list-colors "${(@s.:.)LS_COLORS}"
  zstyle ':completion:*' list-colors "${(@s.:.)LS_COLORS}"
fi

# This will source the remote files from ohmyzsh/plugins.
zinit snippet OMZP::extract

# Re-initialize completions and replay compdefs for zinit plugins loaded after Zephyr's compinit.
zicompinit; zicdreplay

# TODO: Not if I need this or make it better from the standard way of loading it.
# # Load starship theme
# # line 1: `starship` binary as command, from github release
# # line 2: starship setup at clone(create init.zsh, completion)
# # line 3: pull behavior same as clone, source init.zsh
# zinit ice as"command" from"gh-r" \
#           atclone"./starship init zsh > init.zsh; ./starship completions zsh > _starship" \
#           atpull"%atclone" src"init.zsh"
# zinit light starship/starship
# ----------------

# ❯ Source local "secret" stuff.
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# use .localrc for SUPER SECRET CRAP that you don't
# want in your public, versioned repo.
# shellcheck disable=SC1090
[ -f ~/.localrc ] && . ~/.localrc

# ❯ Load Starship prompt
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
export STARSHIP_CONFIG=~/.config/starship.toml
eval "$(starship init zsh)"

# ❯ Load mise, atuin, fzf, tv, zoxide and others.
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
eval "$(mise activate zsh)"
# [FZF-TV] Trying television for a while so FZF is disabled for now.
# source <(fzf --zsh)
eval "$(tv init zsh)"
eval "$(zoxide init zsh)"
(( $+commands[pay-respects] )) && eval "$(pay-respects zsh --alias)"
eval "$(atuin init zsh)"

# # Anything bellow this line is most likely appended automatically by some script.
# # ---------------------------

# pnpm
export PNPM_HOME="/Users/radum/.local/share/pnpm"
case ":$PATH:" in
  *":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac
# pnpm end
