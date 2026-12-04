# PHILOSOPHY

> Philosophical stuff about this dotfiles structure, decisions, etc..

## Why?

Because I used to spin new machines quite often at one point and I always personalized them manually.

Then I discovered .dotfiles and the world around them.

## Decisions

### Do not install a lot of software

At first, this repo contained the homebrew installation and other stuff like that. I realized it would be better to split that into another repo, so this one would contain only the configs, and the other handles only software installation.

This is a WIP for now, but at least brew apps have been separated into 3 files under `configs/homebrew/`:

* `Brewfile` - Main dependencies for the good work of my dotfiles (bare minimum)
* `BrewfileExtra.sh` - Extra tools I use most times
* `BrewfileMacOS.sh` - Only specific Mac tools

Run the other 2 files only when needed.

### Default `EDITOR` and `VISUAL`

`EDITOR` is set to `nvim` and `VISUAL` is set to `code` in `configs/zsh/.zshrc`.

You can override them (or add private/machine-specific settings) in `~/.localrc`.

### Structure & Automation

Configuration files live under `configs/` (following XDG Base Directory conventions where supported), organized by tool.

Installation and symlinking are managed with [Task](https://taskfile.dev/) via `Taskfile.dist.yml` and `taskfiles/`:

- **`configs/<tool>/`**: Tool-specific configuration files.
- **`taskfiles/dotfiles.yml`**: Declares which files and directories in `configs/` get symlinked into `$HOME` or `$HOME/.config`.
- **`taskfiles/system.yml`**: Installs system dependencies (Homebrew on macOS, Mise, Git) and creates base directories.
- **`taskfiles/mise.yml`**: Installs runtimes and CLI tools defined in `configs/mise/config.toml`.
- **`taskfiles/shell.yml`**: Installs and configures shell tools and Zsh frameworks/plugins.

### ZSH plugins

This setup uses the [Starship][starship] prompt, [Zephyr][zephyr] for core Zsh configuration and plugins, and [Zinit][zinit] for additional Zsh plugins (configured in `configs/zsh/.zshrc`).

[starship]: https://starship.rs/
[zephyr]: https://github.com/mattmc3/zephyr
[zinit]: https://github.com/zdharma-continuum/zinit

### Compatibility

Primary target is macOS, with partial support for Linux (aiming to keep configs cross-platform where possible).
