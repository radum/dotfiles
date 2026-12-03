#!/usr/bin/env bash
set -euo pipefail

###############################################################################
# Interactive Font Installer
# Manually run: ./fonts/install.sh [--all] [--force] [--dry-run] [-h|--help]
###############################################################################

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SOURCES_DIR="$SCRIPT_DIR/sources"

# Colors (disabled when not a TTY or NO_COLOR is set)
if [[ -t 1 && -z "${NO_COLOR:-}" ]]; then
	BOLD=$'\033[1m'
	DIM=$'\033[2m'
	RED=$'\033[31m'
	GREEN=$'\033[32m'
	YELLOW=$'\033[33m'
	CYAN=$'\033[36m'
	RESET=$'\033[0m'
else
	BOLD="" DIM="" RED="" GREEN="" YELLOW="" CYAN="" RESET=""
fi

info()    { printf '%s[info]%s %s\n' "$CYAN" "$RESET" "$*"; }
success() { printf '%s[ ok ]%s %s\n' "$GREEN" "$RESET" "$*"; }
warn()    { printf '%s[warn]%s %s\n' "$YELLOW" "$RESET" "$*"; }
error()   { printf '%s[err ]%s %s\n' "$RED" "$RESET" "$*" >&2; }

usage() {
	cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Install fonts from $SOURCES_DIR into your user fonts directory.

Options:
  -a, --all       Install all fonts without prompting
  -f, --force     Overwrite existing identical font files
  -n, --dry-run   Show what would be installed without copying
  -h, --help      Show this help message
EOF
}

INSTALL_ALL=false
FORCE=false
DRY_RUN=false

while [[ $# -gt 0 ]]; do
	case "$1" in
		-a|--all)     INSTALL_ALL=true ;;
		-f|--force)   FORCE=true ;;
		-n|--dry-run) DRY_RUN=true ;;
		-h|--help)    usage; exit 0 ;;
		*)            error "Unknown option: $1"; usage; exit 1 ;;
	esac
	shift
done

# Determine destination directory
case "$(uname -s)" in
	Darwin)
		FONT_DIR="$HOME/Library/Fonts"
		;;
	Linux)
		FONT_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/fonts"
		;;
	*)
		error "Unsupported OS: $(uname -s)"
		exit 1
		;;
esac

if [[ ! -d "$SOURCES_DIR" ]]; then
	error "Sources directory not found: $SOURCES_DIR"
	exit 1
fi

# Collect all font files (sorted)
ALL_FONTS=()
while IFS= read -r file; do
	ALL_FONTS+=("$file")
done < <(find "$SOURCES_DIR" -type f \( -iname '*.ttf' -o -iname '*.otf' -o -iname '*.ttc' -o -iname '*.pcf.gz' \) | sort)

if [[ ${#ALL_FONTS[@]} -eq 0 ]]; then
	warn "No font files found in $SOURCES_DIR"
	exit 0
fi

# Derive a family name for a font file:
# - If inside a subdirectory of sources/, use that subdirectory name
# - Otherwise, use the filename prefix before the first '-' (or strip extension)
family_of() {
	local rel="${1#"$SOURCES_DIR"/}"
	if [[ "$rel" == */* ]]; then
		printf '%s\n' "${rel%%/*}"
	else
		local base="${rel%.*}"
		printf '%s\n' "${base%%-*}"
	fi
}

# Build unique list of families
FAMILIES=()
while IFS= read -r fam; do
	FAMILIES+=("$fam")
done < <(
	for f in "${ALL_FONTS[@]}"; do
		family_of "$f"
	done | sort -u
)

count_in_family() {
	local target="$1" count=0 f
	for f in "${ALL_FONTS[@]}"; do
		[[ "$(family_of "$f")" == "$target" ]] && count=$((count + 1))
	done
	printf '%d' "$count"
}

# Interactive picker (uses fzf if available, otherwise numbered selection)
pick_items() {
	local prompt="$1"
	shift
	local items=("$@")

	if command -v fzf >/dev/null 2>&1; then
		printf '%s\n' "${items[@]}" | fzf \
			--multi \
			--height="~60%" \
			--layout=reverse \
			--border \
			--prompt="$prompt > " \
			--header="Tab: toggle  |  Ctrl-A: all  |  Enter: confirm" \
			--bind="ctrl-a:select-all" || true
		return
	fi

	# Fallback numbered menu
	local i=1 item
	for item in "${items[@]}"; do
		printf '  %s%2d)%s %s\n' "$CYAN" "$i" "$RESET" "$item" >&2
		i=$((i + 1))
	done
	printf '\nEnter numbers separated by spaces (e.g. 1 3): ' >&2
	local reply=""
	read -r reply || true
	local idx
	for idx in $reply; do
		if [[ "$idx" =~ ^[0-9]+$ ]] && (( idx >= 1 && idx <= ${#items[@]} )); then
			printf '%s\n' "${items[$((idx - 1))]}"
		else
			warn "Ignoring invalid selection: $idx" >&2
		fi
	done
}

# Determine which font files to install
SELECTED_FONTS=()

if [[ "$INSTALL_ALL" == true ]]; then
	SELECTED_FONTS=("${ALL_FONTS[@]}")
else
	printf '\n%sFont Installer%s %s(%s → %s)%s\n\n' "$BOLD" "$RESET" "$DIM" "$SOURCES_DIR" "$FONT_DIR" "$RESET"
	printf 'Found %s%d%s font families (%d files):\n' "$BOLD" "${#FAMILIES[@]}" "$RESET" "${#ALL_FONTS[@]}"
	idx=1
	for fam in "${FAMILIES[@]}"; do
		printf '  %s%d)%s %s %s(%d files)%s\n' "$CYAN" "$idx" "$RESET" "$fam" "$DIM" "$(count_in_family "$fam")" "$RESET"
		idx=$((idx + 1))
	done

	printf '\nWhat would you like to install?\n'
	printf '  %s[a]%s All fonts\n' "$BOLD" "$RESET"
	printf '  %s[s]%s Select font families\n' "$BOLD" "$RESET"
	printf '  %s[f]%s Select individual font files\n' "$BOLD" "$RESET"
	printf '  %s[q]%s Quit\n\n' "$BOLD" "$RESET"
	printf 'Choice [a/s/f/q]: '
	read -r choice || choice="q"

	case "$choice" in
		a|A)
			SELECTED_FONTS=("${ALL_FONTS[@]}")
			;;
		s|S)
			chosen_families=()
			while IFS= read -r fam; do
				[[ -n "$fam" ]] && chosen_families+=("$fam")
			done < <(pick_items "Font families" "${FAMILIES[@]}")

			for f in "${ALL_FONTS[@]}"; do
				fam="$(family_of "$f")"
				for cf in "${chosen_families[@]}"; do
					if [[ "$fam" == "$cf" ]]; then
						SELECTED_FONTS+=("$f")
						break
					fi
				done
			done
			;;
		f|F)
			rel_fonts=()
			for f in "${ALL_FONTS[@]}"; do
				rel_fonts+=("${f#"$SOURCES_DIR"/}")
			done
			while IFS= read -r rel; do
				[[ -n "$rel" ]] && SELECTED_FONTS+=("$SOURCES_DIR/$rel")
			done < <(pick_items "Font files" "${rel_fonts[@]}")
			;;
		q|Q|"")
			info "Cancelled."
			exit 0
			;;
		*)
			error "Invalid choice: $choice"
			exit 1
			;;
	esac
fi

if [[ ${#SELECTED_FONTS[@]} -eq 0 ]]; then
	warn "No fonts selected."
	exit 0
fi

# Install selected fonts
if [[ "$DRY_RUN" == false ]]; then
	mkdir -p "$FONT_DIR"
fi

installed=0
skipped=0

for src in "${SELECTED_FONTS[@]}"; do
	name="$(basename "$src")"
	dest="$FONT_DIR/$name"

	if [[ "$FORCE" == false && -f "$dest" ]] && cmp -s "$src" "$dest"; then
		skipped=$((skipped + 1))
		continue
	fi

	if [[ "$DRY_RUN" == true ]]; then
		info "[dry-run] Would copy $name → $FONT_DIR/"
	else
		cp "$src" "$dest"
		success "Installed $name"
	fi
	installed=$((installed + 1))
done

# Refresh font cache on Linux
if [[ "$DRY_RUN" == false && "$installed" -gt 0 && "$(uname -s)" == "Linux" ]] && command -v fc-cache >/dev/null 2>&1; then
	info "Refreshing font cache..."
	fc-cache -f "$FONT_DIR"
fi

printf '\n'
if [[ "$DRY_RUN" == true ]]; then
	info "Dry run complete: $installed would be installed, $skipped already up to date."
else
	success "Done: $installed installed, $skipped skipped (already up to date) → $FONT_DIR"
fi
