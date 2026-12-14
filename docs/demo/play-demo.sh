#!/usr/bin/env bash
set -euo pipefail

DEMO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CAST="${CAST:-$DEMO_DIR/dotfiles-demo.cast}"

usage() {
  cat <<EOF
Usage: $(basename "$0") [mode]

Modes:
  play       Play full demo at 1x speed (default)
  chapters   Play with auto-pause at every chapter marker (Space = resume, ] = next chapter)
  fast       Play full demo at 1.6x speed
  markers    List all chapter markers and timestamps in the recording
  rerecord   Re-record the demo (pass extra args to record-demo.py, e.g. --chapters television,atuin)
  help       Show this help

Playback controls inside asciinema play:
  Space      Pause / resume
  .          Step forward one frame (while paused)
  ]          Jump to next chapter marker (while paused)
  Ctrl+C     Stop playback
EOF
}

mode="${1:-play}"
shift || true

case "$mode" in
  play)
    exec asciinema play "$CAST" "$@"
    ;;
  chapters|markers-play|-m)
    exec asciinema play -m "$CAST" "$@"
    ;;
  fast)
    exec asciinema play -s 1.6 "$CAST" "$@"
    ;;
  markers|list)
    python3 - "$CAST" <<'PY'
import json, sys
path = sys.argv[1]
t = 0.0
with open(path, encoding="utf-8") as fh:
    header = json.loads(fh.readline())
    print(f"Title:    {header.get('title', 'Untitled')}")
    term = header.get("term", {})
    print(f"Size:     {term.get('cols')}x{term.get('rows')} (asciicast v{header.get('version')})")
    print("Chapters:")
    for line in fh:
        if not line.strip() or line.startswith("#"):
            continue
        dt, code, data = json.loads(line)
        t += float(dt)
        if code == "m":
            mins, secs = divmod(t, 60)
            print(f"  {int(mins):02d}:{secs:05.2f}  {data}")
    mins, secs = divmod(t, 60)
    print(f"Duration: {int(mins):02d}:{secs:05.2f}")
PY
    ;;
  rerecord)
    exec "$DEMO_DIR/record-demo.py" "$@"
    ;;
  help|-h|--help)
    usage
    ;;
  *)
    echo "Unknown mode: $mode" >&2
    usage >&2
    exit 2
    ;;
esac
