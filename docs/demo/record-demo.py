#!/usr/bin/env python3
"""
Automated asciinema v3 demo recorder for Radu's CLI dotfiles.

Runs a genuine interactive Zsh session (loading ~/.zshrc with Zephyr, Zinit,
Starship, Television, Zoxide, Atuin, pay-respects, Mise, vivid, lsd, bat, etc.)
inside an isolated sandbox so the user's real history, zoxide DB, and ~/.logs
are never touched or exposed.

Usage:
  ./record-demo.py                             # Record full 8-chapter showcase
  ./record-demo.py --chapters television,atuin # Record selected chapters only
  ./record-demo.py --list-chapters             # Show available chapter keys
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import pty
import random
import select
import struct
import subprocess
import sys
import termios
import time
from pathlib import Path

DEMO_ROOT = Path(__file__).resolve().parent
REPO_DIR = DEMO_ROOT / "workspace" / "nebula-api"
STATE_DIR = DEMO_ROOT / "_state"
SETUP_SCRIPT = DEMO_ROOT / "setup-sandbox.sh"

COLS = 120
ROWS = 34
PROMPT_GLYPH = "󰘧".encode("utf-8")

# Catppuccin Mocha 24-bit ANSI helpers
RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM = "\x1b[2m"
MAUVE = "\x1b[38;2;203;166;247m"
TEAL = "\x1b[38;2;148;226;213m"
GREEN = "\x1b[38;2;166;227;161m"
PEACH = "\x1b[38;2;250;179;135m"
SUBTEXT = "\x1b[38;2;166;173;200m"
SURFACE = "\x1b[38;2;88;91;112m"
TEXT = "\x1b[38;2;205;214;244m"


CHAPTER_ORDER = [
    ("listing", "1. Prompt, Listing & Viewing (starship, lsd, bat, vivid, dust, extract)"),
    ("shell", "2. Shell Superpowers & Aliases (F-Sy-H, alias-tips, Ctrl+Space, pay-respects)"),
    ("search", "3. Fast Search & Refactoring (fd, rg, ast-grep, sd)"),
    ("zoxide", "4. Smart Navigation (zoxide & Zephyr dirstack)"),
    ("television", "5. Interactive Fuzzy Finding (Television: alz, preview, Ctrl+T, cables)"),
    ("atuin", "6. Magical Shell History (Atuin Ctrl+R, stats & daily audit log)"),
    ("vcs", "7. Version Control (Git aliases, difft, delta, hunk, Jujutsu)"),
    ("devtools", "8. Polyglot Runtimes & Dev CLI Tools (mise, tldr & cheatsheet)"),
]


class PtyDemoRunner:
    """Drives a real interactive Zsh PTY while transparently answering TUI queries."""

    def __init__(self, marker_log_path: Path, typing_ms: float = 28.0) -> None:
        self.marker_log_path = marker_log_path
        self.typing_ms = typing_ms
        self.markers: list[tuple[float, str]] = []
        self.forwarding = False
        self.t0: float = time.monotonic()
        self.cursor_row = 1
        self.cursor_col = 1
        self._query_tail = b""
        self.rng = random.Random(42)

        self.master, slave = pty.openpty()
        winsize = struct.pack("HHHH", ROWS, COLS, 0, 0)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, winsize)
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, winsize)

        self.pid = os.fork()
        if self.pid == 0:
            os.setsid()
            fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
            os.dup2(slave, 0)
            os.dup2(slave, 1)
            os.dup2(slave, 2)
            os.close(self.master)
            os.close(slave)
            os.chdir(REPO_DIR)
            env = os.environ.copy()
            env.update({
                "TERM": "xterm-256color",
                "COLORTERM": "truecolor",
                "COLUMNS": str(COLS),
                "LINES": str(ROWS),
                "ATUIN_HOME": str(STATE_DIR / "atuin"),
                "ATUIN_CONFIG_DIR": str(STATE_DIR / "atuin"),
                "_ZO_DATA_DIR": str(STATE_DIR / "zoxide"),
                "HISTFILE": str(STATE_DIR / "zsh_history"),
                "DEMO_STATE": str(STATE_DIR),
                "DEMO_REPO": str(REPO_DIR),
                "PAGER": "cat",
                "BAT_PAGER": "",
            })
            os.execve("/bin/zsh", ["/bin/zsh", "-i"], env)

        os.close(slave)

    def _emit_stdout(self, data: bytes) -> None:
        if not self.forwarding or not data:
            return
        os.write(1, data)
        self._update_cursor_estimate(data)

    def _update_cursor_estimate(self, data: bytes) -> None:
        if b"\x1b[2J" in data or b"\x1b[H" in data or b"\x1b[1;1H" in data:
            self.cursor_row = 1
            self.cursor_col = 1
        nl = data.count(b"\n")
        if nl:
            self.cursor_row = min(ROWS, self.cursor_row + nl)
            self.cursor_col = 1

    def _handle_terminal_queries(self, chunk: bytes) -> None:
        window = self._query_tail + chunk
        self._query_tail = window[-32:]

        if b"\x1b[6n" in window:
            row = max(1, min(ROWS - 2, self.cursor_row))
            os.write(self.master, f"\x1b[{row};1R".encode("ascii"))
            self._query_tail = b""
        if b"\x1b]11;?" in window:
            os.write(self.master, b"\x1b]11;rgb:1e1e/1e1e/2e2e\x1b\\")
            self._query_tail = b""
        if b"\x1b]10;?" in window:
            os.write(self.master, b"\x1b]10;rgb:cdcd/d6d6/f4f4\x1b\\")
            self._query_tail = b""
        if b"\x1b[c" in window or b"\x1b[0c" in window:
            os.write(self.master, b"\x1b[?62;22c")
            self._query_tail = b""
        if b"\x1b[>c" in window or b"\x1b[>0c" in window:
            os.write(self.master, b"\x1b[>1;10;0c")
            self._query_tail = b""
        if b"\x1b[?u" in window:
            os.write(self.master, b"\x1b[?0u")
            self._query_tail = b""
        if b"\x1b[5n" in window:
            os.write(self.master, b"\x1b[0n")
            self._query_tail = b""
        if b"\x1b[18t" in window:
            os.write(self.master, f"\x1b[8;{ROWS};{COLS}t".encode("ascii"))
            self._query_tail = b""

    def drain(
        self,
        idle: float = 0.25,
        wait_for: bytes | None = None,
        max_wait: float = 8.0,
    ) -> bytes:
        buf = b""
        start = time.monotonic()
        last = start
        while True:
            now = time.monotonic()
            if now - start >= max_wait:
                break
            r, _, _ = select.select([self.master], [], [], 0.025)
            if r:
                try:
                    chunk = os.read(self.master, 16384)
                except OSError:
                    break
                if not chunk:
                    break
                buf += chunk
                last = now
                self._handle_terminal_queries(chunk)
                self._emit_stdout(chunk)
            else:
                if wait_for is not None:
                    if wait_for in buf and (now - last) >= idle:
                        break
                else:
                    if (now - last) >= idle:
                        break
        return buf

    def sleep(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while True:
            rem = end - time.monotonic()
            if rem <= 0:
                break
            r, _, _ = select.select([self.master], [], [], min(0.03, rem))
            if r:
                try:
                    chunk = os.read(self.master, 16384)
                except OSError:
                    break
                if not chunk:
                    break
                self._handle_terminal_queries(chunk)
                self._emit_stdout(chunk)

    def send(self, data: bytes) -> None:
        os.write(self.master, data)

    def type_text(self, text: str, speed_mult: float = 1.0) -> None:
        base = (self.typing_ms / 1000.0) * speed_mult
        for ch in text:
            self.send(ch.encode("utf-8"))
            delay = base * self.rng.uniform(0.75, 1.35)
            if ch == " ":
                delay *= 1.15
            self.sleep(delay)

    def run_cmd(
        self,
        cmd: str,
        pause_before: float = 0.25,
        pause_after: float = 1.4,
        max_wait: float = 10.0,
        speed_mult: float = 1.0,
    ) -> bytes:
        if pause_before > 0:
            self.sleep(pause_before)
        self.type_text(cmd, speed_mult=speed_mult)
        self.sleep(0.18)
        self.send(b"\r")
        out = self.drain(idle=0.30, wait_for=PROMPT_GLYPH, max_wait=max_wait)
        if pause_after > 0:
            self.sleep(pause_after)
        return out

    def note(self, text: str, pause: float = 0.45) -> None:
        """Type a subtle leading-space Zsh comment (skipped by history, Atuin & audit log)."""
        self.type_text(f" # {text}", speed_mult=0.38)
        self.sleep(0.08)
        self.send(b"\r")
        self.drain(idle=0.20, wait_for=PROMPT_GLYPH, max_wait=4.0)
        if pause > 0:
            self.sleep(pause)

    def mark(self, label: str) -> None:
        elapsed = round(time.monotonic() - self.t0, 3)
        self.markers.append((elapsed, label))

    def clear_screen_silent(self) -> None:
        """Clear terminal cleanly without triggering the 10% cmatrix clear easter egg."""
        self.forwarding = False
        self.send(b" command clear\r")
        self.drain(idle=0.22, wait_for=PROMPT_GLYPH, max_wait=4.0)
        self.forwarding = True
        self._emit_stdout(b"\x1b[2J\x1b[H")

    def chapter_banner(self, idx: int, total: int, title: str, subtitle: str, marker_label: str) -> None:
        self.clear_screen_silent()
        self.mark(marker_label)
        inner_w = COLS - 4
        head = f" {idx}/{total} · {title} "
        rule_len = max(2, inner_w - len(head) - 1)
        sub_clipped = subtitle[: inner_w - 2]
        pad_len = max(0, inner_w - len(sub_clipped) - 2)

        banner = (
            f"{SURFACE}╭─{RESET}{BOLD}{MAUVE}{head}{RESET}{SURFACE}{'─' * rule_len}╮{RESET}\r\n"
            f"{SURFACE}│{RESET}  {SUBTEXT}{sub_clipped}{' ' * pad_len}{SURFACE}│{RESET}\r\n"
            f"{SURFACE}╰{'─' * inner_w}╯{RESET}\r\n"
        )
        self._emit_stdout(banner.encode("utf-8"))
        self.send(b"\r")
        self.drain(idle=0.25, wait_for=PROMPT_GLYPH, max_wait=4.0)
        self.sleep(0.6)

    def bootstrap(self) -> None:
        """Boot real Zsh silently and redirect daily audit log into isolated sandbox."""
        self.forwarding = False
        self.drain(idle=0.45, wait_for=PROMPT_GLYPH, max_wait=15.0)
        hook_override = (
            ' _log_shell_history_preexec() {'
            ' [[ $1 == " "* ]] && return;'
            ' local d="$DEMO_STATE/logs" day ts;'
            ' [[ -d $d ]] || mkdir -p "$d";'
            ' strftime -s day "%Y-%m-%d" $EPOCHSECONDS;'
            ' strftime -s ts "%Y-%m-%d.%H:%M:%S" $EPOCHSECONDS;'
            ' print -r -- "$ts $PWD $1" >>! "$d/shell-history-$day.log";'
            ' }; command clear'
        )
        self.send((hook_override + "\r").encode("utf-8"))
        self.drain(idle=0.35, wait_for=PROMPT_GLYPH, max_wait=6.0)
        self.forwarding = True

    def _box_line(self, content: str, visible_len: int, inner_w: int) -> str:
        pad = max(0, inner_w - visible_len - 2)
        return f"  {SURFACE}│{RESET}  {content}{' ' * pad}{SURFACE}│{RESET}"

    def intro_card(self) -> None:
        self._emit_stdout(b"\x1b[2J\x1b[H")
        self.mark("Intro")
        w = COLS - 6
        l1 = "Radu's Dotfiles — Interactive CLI Showcase"
        l2 = "Zsh · Zephyr · Zinit · Starship · lsd · bat · vivid · fd · rg · ast-grep · sd"
        l3 = "zoxide · Television (tv) · Atuin · pay-respects · Git · difft · delta · hunk · jj · mise"
        l4 = "Tip: Replay with `asciinema play -m` to pause at each chapter marker (Space / ] to step)"
        lines = [
            f"  {SURFACE}╭{'─' * w}╮{RESET}",
            self._box_line(f"{BOLD}{MAUVE}{l1}{RESET}", len(l1), w),
            self._box_line(f"{SUBTEXT}{l2}{RESET}", len(l2), w),
            self._box_line(f"{SUBTEXT}{l3}{RESET}", len(l3), w),
            self._box_line(f"{DIM}{TEAL}{l4}{RESET}", len(l4), w),
            f"  {SURFACE}╰{'─' * w}╯{RESET}",
            "",
        ]
        self._emit_stdout(("\r\n".join(lines) + "\r\n").encode("utf-8"))
        self.send(b"\r")
        self.drain(idle=0.25, wait_for=PROMPT_GLYPH, max_wait=4.0)
        self.sleep(1.8)

    def outro_card(self) -> None:
        self.clear_screen_silent()
        self.mark("Quick Reference Summary")
        w = COLS - 6
        title = "Dotfiles CLI Quick Reference"
        entries = [
            ("l / ls / lt / lS", "lsd with icons, Catppuccin vivid colors, tree & Git status"),
            ("cat / dust / extract", "bat syntax viewer · visual disk usage · universal archive unpack"),
            ("z <dir> / dirh / 1..9", "Zoxide frecency jumps · auto_pushd dirstack · ..2 / up / prevd"),
            ("Ctrl+T / preview / alz", "Television smart autocomplete · file preview · alias search"),
            ("Ctrl+R / Tab / Enter", "Atuin compact SQLite history · Tab edits, Enter runs"),
            ("Ctrl+Space / ^X^S / f", "Expand alias · prepend sudo · pay-respects typo fixer"),
            ("git s/l/ld/d/go/undo", "Git shortcuts · difftastic · delta · hunk pager · Jujutsu (jj)"),
        ]
        rows = [
            f"  {SURFACE}╭{'─' * w}╮{RESET}",
            self._box_line(f"{BOLD}{GREEN}{title}{RESET}", len(title), w),
            f"  {SURFACE}├{'─' * w}┤{RESET}",
        ]
        for key, desc in entries:
            left = f"{key:<24}"
            vis = len(left) + len(desc)
            rows.append(self._box_line(f"{PEACH}{left}{RESET}{TEXT}{desc}{RESET}", vis, w))
        rows.extend([f"  {SURFACE}╰{'─' * w}╯{RESET}", ""])
        self._emit_stdout(("\r\n".join(rows) + "\r\n").encode("utf-8"))
        self.sleep(2.4)

    def close(self) -> None:
        self.forwarding = False
        try:
            self.send(b" exit\r")
            self.drain(idle=0.2, max_wait=1.5)
        except OSError:
            pass
        try:
            os.close(self.master)
        except OSError:
            pass
        try:
            os.waitpid(self.pid, 0)
        except ChildProcessError:
            pass
        self.marker_log_path.write_text(json.dumps(self.markers, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Chapter scripts
# ---------------------------------------------------------------------------

def ch_listing(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Prompt, File Listing & Viewing",
        "Starship prompt · vivid Catppuccin Mocha LS_COLORS · lsd (ls/l/lS/lt) · bat (cat) · dust · extract",
        "1. Prompt, Listing & Viewing (starship, lsd, bat, vivid)",
    )
    r.note("ls -> lsd --group-dirs first (Nerd Font icons + vivid Catppuccin Mocha colors)", pause=0.35)
    r.run_cmd("ls", pause_after=1.3)

    r.note("l -> lsd -la --git --group-dirs first (hidden files + per-file Git status)", pause=0.35)
    r.run_cmd("l services/billing", pause_after=1.6)

    r.note("lt -> lsd --tree --depth 2  |  lS -> single-column names", pause=0.35)
    r.run_cmd("lt", pause_after=1.6)
    r.run_cmd("lS services/billing", pause_after=1.1)

    r.clear_screen_silent()
    r.send(b"\r")
    r.drain(idle=0.22, wait_for=PROMPT_GLYPH, max_wait=4.0)
    r.note("cat -> bat (syntax highlighting, line numbers & Git diff gutter)", pause=0.35)
    r.run_cmd("cat services/billing/webhook.ts", pause_after=1.9)

    r.note("dust -> visual disk-usage tree  |  extract -> universal archive unpacker (OMZP::extract)", pause=0.35)
    r.run_cmd("dust -d 2", pause_after=1.4)
    r.run_cmd("extract bundles/release-notes.tar.gz && l release-notes", pause_after=1.4)
    r.forwarding = False
    r.send(b" rm -rf release-notes\r")
    r.drain(idle=0.20, wait_for=PROMPT_GLYPH, max_wait=3.0)
    r.forwarding = True


def ch_shell(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Shell Superpowers, Aliases & Line Editing",
        "F-Sy-H syntax highlight · alias-tips · Ctrl+Space · Ctrl+X Ctrl+S · Esc ; · pay-respects · NO_clobber",
        "2. Shell Superpowers & Aliases (F-Sy-H, alias-tips, Ctrl+Space, pay-respects)",
    )

    r.note("Inline alias expansion: type `lt` then press Ctrl+Space", pause=0.35)
    r.type_text("lt")
    r.sleep(0.55)
    r.send(b"\x00")
    r.sleep(0.08)
    r.send(b"\x7f")
    r.sleep(1.3)
    r.send(b"\x15")
    r.sleep(0.3)

    r.note("Quick line edits: Ctrl+X Ctrl+S prepends sudo  |  Esc ; toggles # comment", pause=0.35)
    r.type_text("ls /var/log")
    r.sleep(0.45)
    r.send(b"\x18\x13")
    r.sleep(1.0)
    r.send(b"\x1b;")
    r.sleep(1.1)
    r.send(b"\x15")
    r.sleep(0.3)

    r.note("alias-tips reminds you whenever a shorter alias already exists", pause=0.35)
    r.run_cmd("lsd --tree --depth 2 services", pause_after=1.5)

    r.note("pay-respects catches typos interactively (press Enter to run the fix)", pause=0.35)
    r.type_text("gti s")
    r.sleep(0.3)
    r.send(b"\r")
    r.drain(idle=0.55, max_wait=3.0)
    r.sleep(1.2)
    r.send(b"\r")
    r.drain(idle=0.35, wait_for=PROMPT_GLYPH, max_wait=4.0)
    r.sleep(1.3)

    r.note("Handy shortcuts (`t`, `editorconfig`) + NO_clobber prevents accidental overwrites", pause=0.35)
    r.run_cmd("t && editorconfig && l .editorconfig", pause_after=1.2)
    r.run_cmd("echo oops > README.md", pause_after=1.3)
    r.forwarding = False
    r.send(b" rm -f .editorconfig\r")
    r.drain(idle=0.20, wait_for=PROMPT_GLYPH, max_wait=3.0)
    r.forwarding = True


def ch_search(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Fast Search & Structural Refactoring",
        "fd (.gitignore-aware find) · rg (ripgrep) · ast-grep / ast-grep (AST search) · sd (modern sed)",
        "3. Fast Search & Refactoring (fd, rg, ast-grep, sd)",
    )
    r.note("fd: fast, colorized, .gitignore-aware file search", pause=0.3)
    r.run_cmd("fd -e ts", pause_after=1.4)

    r.note("rg (ripgrep): recursive code search respecting .gitignore", pause=0.3)
    r.run_cmd("rg 'TODO|FIXME|BUG' services/ packages/", pause_after=1.6)

    r.note("ast-grep: structural AST code search (ignores comments & strings!)", pause=0.3)
    r.run_cmd("ast-grep -p 'throw new Error($MSG)' services/", pause_after=1.6)

    r.note("sd: intuitive find-and-replace without sed escaping headaches", pause=0.3)
    r.run_cmd("sd 'RATE_LIMIT_RPM=120' 'RATE_LIMIT_RPM=240' .env.example && cat .env.example", pause_after=1.6)
    r.forwarding = False
    r.send(b" git checkout -- .env.example\r")
    r.drain(idle=0.22, wait_for=PROMPT_GLYPH, max_wait=3.0)
    r.forwarding = True


def ch_zoxide(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Smart Directory Navigation (Zoxide & Dirstack)",
        "z <partial> · z - · auto_pushd · dirh · 1..9 · ..2 · up · prevd / nextd",
        "4. Smart Navigation (zoxide & Zephyr dirstack)",
    )
    r.note("Zoxide jumps straight to frecently visited directories from anywhere", pause=0.3)
    r.run_cmd("z billing", pause_after=1.0)
    r.run_cmd("z ui", pause_after=1.0)
    r.run_cmd("z adr", pause_after=1.0)
    r.run_cmd("z -", pause_after=1.1)

    r.note("Every cd/z pushes onto Zephyr's dirstack: inspect with `dirh`, jump with `1`..`9`", pause=0.3)
    r.run_cmd("dirh", pause_after=1.6)
    r.run_cmd("2", pause_after=1.1)

    r.note("Climb parents with global aliases `..2` or `up 2`, or walk history with `prevd`", pause=0.3)
    r.run_cmd("ls ..2", pause_after=1.2)
    r.run_cmd("prevd", pause_after=1.1)
    r.run_cmd("z nebula", pause_after=1.0)


def ch_television(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Interactive Fuzzy Finding with Television (tv)",
        "Catppuccin split UI · alz (aliases) · preview (files) · Ctrl+T smart autocomplete · 90+ cable channels",
        "5. Interactive Fuzzy Finding (Television: alz, preview, Ctrl+T, cables)",
    )

    r.note("`alz` (alias | tv) fuzzy-searches all your Zsh aliases interactively", pause=0.35)
    r.type_text("alz")
    r.sleep(0.18)
    r.send(b"\r")
    r.drain(idle=0.55, max_wait=2.5)
    r.sleep(0.5)
    r.type_text("lsd", speed_mult=1.8)
    r.drain(idle=0.4, max_wait=1.5)
    r.sleep(1.5)
    r.send(b"\x1b")
    r.drain(idle=0.3, wait_for=PROMPT_GLYPH, max_wait=3.0)

    r.note("`preview` (tv files) browses files with live bat syntax-highlighted preview", pause=0.35)
    r.type_text("preview")
    r.sleep(0.18)
    r.send(b"\r")
    r.drain(idle=0.6, max_wait=2.5)
    r.sleep(0.5)
    r.send(b"\x1b[B")
    r.drain(idle=0.35, max_wait=1.0)
    r.sleep(0.5)
    r.type_text("webhook", speed_mult=1.8)
    r.drain(idle=0.45, max_wait=1.5)
    r.sleep(1.8)
    r.send(b"\x1b")
    r.drain(idle=0.3, wait_for=PROMPT_GLYPH, max_wait=3.0)

    r.note("Smart autocomplete: type `cat ` + Ctrl+T -> opens `files` channel, Enter inserts path", pause=0.35)
    r.type_text("cat ")
    r.sleep(0.35)
    r.send(b"\x14")
    r.drain(idle=0.6, max_wait=2.5)
    r.sleep(0.4)
    r.type_text("theme", speed_mult=1.8)
    r.drain(idle=0.45, max_wait=1.5)
    r.sleep(1.2)
    r.send(b"\r")
    r.drain(idle=0.35, max_wait=1.5)
    r.sleep(0.8)
    r.send(b"\r")
    r.drain(idle=0.35, wait_for=PROMPT_GLYPH, max_wait=4.0)
    r.sleep(1.5)

    r.note("Context-aware! `git switch ` + Ctrl+T automatically opens `git-branch` with commit preview", pause=0.35)
    r.type_text("git switch ")
    r.sleep(0.35)
    r.send(b"\x14")
    r.drain(idle=0.65, max_wait=2.5)
    r.sleep(0.8)
    r.send(b"\x1b[B")
    r.drain(idle=0.45, max_wait=1.5)
    r.sleep(1.6)
    r.send(b"\x1b")
    r.drain(idle=0.3, max_wait=1.5)
    r.send(b"\x15")
    r.sleep(0.3)

    r.note("90+ cable channels ready out of the box: `tv todo-comments` & `tv zoxide`", pause=0.35)
    r.type_text("tv todo-comments")
    r.sleep(0.18)
    r.send(b"\r")
    r.drain(idle=0.65, max_wait=2.5)
    r.sleep(0.8)
    r.send(b"\x1b[B")
    r.drain(idle=0.4, max_wait=1.5)
    r.sleep(1.7)
    r.send(b"\x1b")
    r.drain(idle=0.3, wait_for=PROMPT_GLYPH, max_wait=3.0)

    r.type_text("tv zoxide")
    r.sleep(0.18)
    r.send(b"\r")
    r.drain(idle=0.65, max_wait=2.5)
    r.sleep(0.7)
    r.send(b"\x1b[B")
    r.drain(idle=0.4, max_wait=1.5)
    r.sleep(1.6)
    r.send(b"\x1b")
    r.drain(idle=0.3, wait_for=PROMPT_GLYPH, max_wait=3.0)

    r.run_cmd("tv list-channels | wc -l", pause_after=1.2)


def ch_atuin(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Magical Shell History (Atuin & Daily Audit Logs)",
        "Ctrl+R compact SQLite fuzzy search · Tab to edit, Enter to run · atuin stats · ~/.logs daily audit log",
        "6. Magical Shell History (Atuin Ctrl+R, stats & daily audit log)",
    )
    r.note("Press Ctrl+R -> Atuin compact SQLite search (type to filter, Tab puts command on prompt)", pause=0.35)
    r.sleep(0.25)
    r.send(b"\x12")
    r.drain(idle=0.55, max_wait=2.5)
    r.sleep(0.7)
    r.type_text("ast-grep", speed_mult=1.8)
    r.drain(idle=0.4, max_wait=1.5)
    r.sleep(1.4)
    r.send(b"\t")
    r.drain(idle=0.35, max_wait=1.5)
    r.sleep(1.0)
    r.send(b"\r")
    r.drain(idle=0.35, wait_for=PROMPT_GLYPH, max_wait=4.0)
    r.sleep(1.3)

    r.note("Atuin analytics + zero-fork Zsh preexec daily plain-text audit logs (~/.logs/)", pause=0.35)
    r.run_cmd("atuin stats -n 8", pause_after=1.6)
    r.run_cmd('tail -n 6 "$DEMO_STATE/logs/"shell-history-*.log', pause_after=1.8)


def ch_vcs(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Version Control (Git Aliases, Modern Diffs & Jujutsu)",
        "git s/l/ld/d/go/c/undo/branches/tags · difftastic · delta · hunk · Jujutsu (jj colocate)",
        "7. Version Control (Git aliases, difft, delta, hunk, Jujutsu)",
    )
    r.note("Concise Git aliases: `git s` (status), `git l` (graph), `git ld` (relative dates)", pause=0.3)
    r.run_cmd("git s", pause_after=1.1)
    r.run_cmd("git l", pause_after=1.3)
    r.run_cmd("git ld", pause_after=1.3)
    r.run_cmd("git branches && git tags", pause_after=1.3)

    r.clear_screen_silent()
    r.send(b"\r")
    r.drain(idle=0.22, wait_for=PROMPT_GLYPH, max_wait=4.0)
    r.note("difftastic (`difft`, configured as git difftool): syntax-aware structural diff", pause=0.3)
    r.run_cmd("GIT_EXTERNAL_DIFF=difft git diff -- services/billing/webhook.ts", pause_after=2.0)

    r.note("delta: syntax-highlighted side-by-side diff", pause=0.3)
    r.run_cmd("git diff -- services/billing/webhook.ts | delta --side-by-side --width 118", pause_after=2.0)

    r.note("hunk (`core.pager = hunk pager`): desktop-inspired terminal diff TUI (press `q` to close)", pause=0.35)
    r.type_text("hunk diff")
    r.sleep(0.18)
    r.send(b"\r")
    r.drain(idle=0.8, max_wait=3.0)
    r.sleep(2.1)
    r.send(b"q")
    r.drain(idle=0.35, wait_for=PROMPT_GLYPH, max_wait=3.5)

    r.clear_screen_silent()
    r.send(b"\r")
    r.drain(idle=0.22, wait_for=PROMPT_GLYPH, max_wait=4.0)
    r.note("Fast branch & commit flow: `git go` (switch/create), `git c` (stage+commit), `git undo`", pause=0.3)
    r.run_cmd('git go feat/webhook-hardening && git c "feat(billing): verify webhook signatures"', pause_after=1.4)
    r.run_cmd("git l -n 3", pause_after=1.2)
    r.run_cmd("git undo && git s", pause_after=1.4)

    r.forwarding = False
    r.send(b" git switch -q main && git branch -qD feat/webhook-hardening\r")
    r.drain(idle=0.25, wait_for=PROMPT_GLYPH, max_wait=3.0)
    r.forwarding = True

    r.note("Jujutsu (`jj`) configured with `colocate = true` works seamlessly on top of Git repos", pause=0.3)
    r.run_cmd("jj git init --colocate && jj st && jj log -n 4", pause_after=2.0)


def ch_devtools(r: PtyDemoRunner, idx: int, total: int) -> None:
    r.chapter_banner(
        idx,
        total,
        "Polyglot Runtimes & CLI Dev Utilities",
        "mise (Node, Bun, Python, Rust, Go, uv, sd, hunkdiff) · tldr · git la",
        "8. Polyglot Runtimes & Dev CLI Tools (mise, tldr & cheatsheet)",
    )
    r.note("Mise manages Node, Bun, Python, Rust, Go & CLI tools declaratively in configs/mise/config.toml", pause=0.3)
    r.run_cmd("mise ls", pause_after=1.8)

    r.note("tldr: concise, example-driven cheat sheets right in your terminal", pause=0.3)
    r.run_cmd("tldr fd | head -n 22", pause_after=1.8)

    r.note("git la: print every custom Git alias whenever you need a refresher", pause=0.3)
    r.run_cmd("git la | head -n 12", pause_after=1.8)


CHAPTER_FUNCS = {
    "listing": ch_listing,
    "shell": ch_shell,
    "search": ch_search,
    "zoxide": ch_zoxide,
    "television": ch_television,
    "atuin": ch_atuin,
    "vcs": ch_vcs,
    "devtools": ch_devtools,
}


def inject_v3_markers(cast_path: Path, marker_log_path: Path) -> int:
    if not marker_log_path.exists():
        return 0
    markers: list[tuple[float, str]] = [
        (float(t), str(label))
        for t, label in json.loads(marker_log_path.read_text(encoding="utf-8"))
    ]
    if not markers:
        return 0

    lines = cast_path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return 0

    header = lines[0]
    events: list[tuple[float, str, str]] = []
    cum = 0.0
    for line in lines[1:]:
        if not line.strip() or line.startswith("#"):
            continue
        dt, code, data = json.loads(line)
        cum += float(dt)
        events.append((cum, code, data))

    first_t = events[0][0] if events else 0.0
    trim = max(0.0, first_t - 0.12)

    merged: list[tuple[float, int, str, str]] = []
    for t, code, data in events:
        merged.append((max(0.0, t - trim), 1, code, data))
    for t, label in markers:
        merged.append((max(0.0, t - trim), 0, "m", label))
    merged.sort(key=lambda item: (item[0], item[1]))

    out_lines = [header]
    prev_written = 0.0
    for abs_t, _prio, code, data in merged:
        delta = max(0.0, abs_t - prev_written)
        rounded = round(delta, 3)
        prev_written += rounded
        out_lines.append(json.dumps([rounded, code, data], ensure_ascii=False))

    cast_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return len(markers)


def run_inner(chapter_keys: list[str], marker_log_path: Path, typing_ms: float) -> int:
    runner = PtyDemoRunner(marker_log_path=marker_log_path, typing_ms=typing_ms)
    try:
        runner.bootstrap()
        runner.intro_card()
        total = len(chapter_keys)
        for idx, key in enumerate(chapter_keys, start=1):
            CHAPTER_FUNCS[key](runner, idx, total)
        runner.outro_card()
    finally:
        runner.close()
    return 0


def run_outer(args: argparse.Namespace) -> int:
    if args.list_chapters:
        for key, desc in CHAPTER_ORDER:
            print(f"  {key:<12} {desc}")
        return 0

    if args.chapters == "all":
        chapter_keys = [k for k, _ in CHAPTER_ORDER]
    else:
        chapter_keys = [k.strip() for k in args.chapters.split(",") if k.strip()]
        invalid = [k for k in chapter_keys if k not in CHAPTER_FUNCS]
        if invalid:
            print(f"Unknown chapter(s): {', '.join(invalid)}", file=sys.stderr)
            print(f"Valid keys: {', '.join(CHAPTER_FUNCS.keys())}", file=sys.stderr)
            return 2

    if not args.no_reset:
        subprocess.run([str(SETUP_SCRIPT)], check=True)

    output_path = Path(args.output).resolve()
    marker_log_path = STATE_DIR / "chapter-markers.json"
    if marker_log_path.exists():
        marker_log_path.unlink()

    inner_cmd = (
        f"{sys.executable} {Path(__file__).resolve()} "
        f"--inner --chapters {','.join(chapter_keys)} "
        f"--marker-log {marker_log_path} --typing-ms {args.typing_ms}"
    )

    rec_cmd = [
        "asciinema",
        "rec",
        "--headless",
        "--overwrite",
        "--window-size",
        f"{COLS}x{ROWS}",
        "--idle-time-limit",
        "2.5",
        "--title",
        "Radu's Dotfiles — CLI Showcase",
        "--command",
        inner_cmd,
        str(output_path),
    ]

    print(f"Recording {len(chapter_keys)} chapter(s) to {output_path} ...")
    subprocess.run(rec_cmd, check=True)

    count = inject_v3_markers(output_path, marker_log_path)

    raw_lines = output_path.read_text(encoding="utf-8").splitlines()
    total_sec = sum(json.loads(line)[0] for line in raw_lines[1:] if line.strip() and not line.startswith("#"))
    size_kb = output_path.stat().st_size / 1024.0
    print(f"Done! {output_path} ({size_kb:.1f} KB, {total_sec:.1f}s, {count} chapter markers)")
    print(f"Play continuously:        asciinema play {output_path}")
    print(f"Play chapter-by-chapter:  asciinema play -m {output_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Record Radu's dotfiles CLI asciinema demo.")
    parser.add_argument(
        "--chapters",
        default="all",
        help="Comma-separated chapter keys or 'all' (use --list-chapters to inspect).",
    )
    parser.add_argument("--list-chapters", action="store_true", help="List available chapter keys.")
    parser.add_argument(
        "--output",
        default=str(DEMO_ROOT / "dotfiles-demo.cast"),
        help="Output .cast file path.",
    )
    parser.add_argument("--typing-ms", type=float, default=28.0, help="Base typing delay in ms.")
    parser.add_argument("--no-reset", action="store_true", help="Skip resetting the sandbox before recording.")
    parser.add_argument("--inner", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--marker-log", default=str(STATE_DIR / "chapter-markers.json"), help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.inner:
        keys = [k.strip() for k in args.chapters.split(",") if k.strip()]
        return run_inner(keys, Path(args.marker_log), args.typing_ms)
    return run_outer(args)


if __name__ == "__main__":
    raise SystemExit(main())
