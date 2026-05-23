"""Reusable Tkinter UI helpers for the workstation shell."""

from __future__ import annotations

import time
import tkinter as tk
from tkinter import ttk

PAGE_BG = "#0b0f14"
PAGE_BG_ALT = "#0f141b"
SIDEBAR_BG = "#0a0d12"
SURFACE_BG = "#121720"
CARD_BG = "#11161e"
CARD_ALT_BG = "#151b24"
CARD_INSET_BG = "#0d1218"
BORDER = "#1d2632"
ACCENT = "#67b7d1"
ACCENT_DIM = "#355d6a"
SUCCESS = "#14b8a6"
DANGER = "#ef4444"
TEXT_PRIMARY = "#edf2f7"
TEXT_MUTED = "#97a3b6"
TEXT_SUBTLE = "#6f7a8c"
MONO_BG = "#0c1117"


def fade_in_window(window: tk.Misc, steps: int = 12, delay: int = 20) -> None:
    """Create a smooth fade-in effect when opening a new window."""
    try:
        window.attributes("-alpha", 0.0)
        for index in range(steps):
            alpha = (index + 1) / steps
            window.attributes("-alpha", alpha)
            window.update()
            time.sleep(delay / 1000)
    except tk.TclError:
        return


def clear_frame(frame: tk.Misc) -> None:
    """Destroy all children of a frame."""
    for widget in frame.winfo_children():
        widget.destroy()


def styled_label(parent: tk.Misc, text: str, size: int = 12, tone: str = "accent", bold: bool = True) -> tk.Label:
    """Create a consistently styled label."""
    colors = {
        "accent": ACCENT,
        "primary": TEXT_PRIMARY,
        "muted": TEXT_MUTED,
        "subtle": TEXT_SUBTLE,
        "success": SUCCESS,
        "danger": DANGER,
    }
    return tk.Label(
        parent,
        text=text,
        font=("Segoe UI Semibold" if bold else "Segoe UI", size),
        bg=parent.cget("bg"),
        fg=colors.get(tone, ACCENT),
        anchor="w",
        justify="left",
    )


def create_panel(parent: tk.Misc, title: str = "", subtitle: str = "", *, alt: bool = False, padding: tuple[int, int] = (16, 16)) -> tk.Frame:
    """Create a bordered card panel with an optional header."""
    panel = tk.Frame(
        parent,
        bg=CARD_ALT_BG if alt else CARD_BG,
        highlightthickness=1,
        highlightbackground=BORDER,
        padx=padding[0],
        pady=padding[1],
    )
    if title:
        styled_label(panel, title, size=12, tone="primary").pack(anchor="w")
    if subtitle:
        styled_label(panel, subtitle, size=9, tone="muted", bold=False).pack(anchor="w", pady=(3, 0))
    return panel


def create_section_header(parent: tk.Misc, eyebrow: str, title: str, subtitle: str) -> tk.Frame:
    """Create a section heading block."""
    frame = tk.Frame(parent, bg=parent.cget("bg"))
    styled_label(frame, eyebrow.upper(), size=8, tone="subtle").pack(anchor="w")
    styled_label(frame, title, size=18, tone="primary").pack(anchor="w", pady=(2, 0))
    styled_label(frame, subtitle, size=10, tone="muted", bold=False).pack(anchor="w", pady=(4, 0))
    return frame


def create_terminal(parent: tk.Misc, title: str = "Operation Output") -> tuple[tk.Frame, tk.Label, tk.Text]:
    """Create a terminal-style output console."""
    panel = create_panel(parent, title, "Results", alt=True, padding=(14, 14))

    meta = tk.Label(
        panel,
        text="READY",
        font=("JetBrains Mono", 9),
        bg=panel.cget("bg"),
        fg=TEXT_SUBTLE,
        anchor="e",
    )
    meta.pack(anchor="e", pady=(0, 6))

    text = tk.Text(
        panel,
        height=12,
        bg=MONO_BG,
        fg="#d5dee8",
        insertbackground="#d5dee8",
        relief="flat",
        borderwidth=0,
        font=("JetBrains Mono", 10),
        wrap="word",
        padx=12,
        pady=12,
        highlightthickness=1,
        highlightbackground="#18202a",
    )
    text.pack(fill="both", expand=True)
    return panel, meta, text


def create_metric_tile(parent: tk.Misc, label: str, value: str, *, accent: str = ACCENT) -> tk.Frame:
    """Create a compact metric tile."""
    tile = tk.Frame(parent, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER, padx=14, pady=12)
    tk.Frame(tile, bg=accent, width=24, height=2).pack(anchor="w", pady=(0, 8))
    styled_label(tile, label, size=10, tone="muted", bold=False).pack(anchor="w")
    tk.Label(tile, text=value, font=("Segoe UI Semibold", 16), bg=tile.cget("bg"), fg=TEXT_PRIMARY).pack(anchor="w", pady=(3, 0))
    return tile


def create_notice(parent: tk.Misc, message: str, tone: str = "muted") -> tk.Label:
    """Create a subtle inline notice."""
    colors = {
        "muted": TEXT_MUTED,
        "accent": ACCENT,
        "success": SUCCESS,
        "danger": DANGER,
    }
    return tk.Label(
        parent,
        text=message,
        font=("Segoe UI", 9),
        bg=parent.cget("bg"),
        fg=colors.get(tone, TEXT_MUTED),
        justify="left",
        anchor="w",
    )


def create_badge(parent: tk.Misc, text: str, tone: str = "accent") -> tk.Label:
    """Create a compact badge."""
    colors = {
        "accent": ("#0b2f42", ACCENT),
        "success": ("#0f2f2b", SUCCESS),
        "danger": ("#35121a", DANGER),
        "muted": ("#172538", TEXT_MUTED),
    }
    bg, fg = colors.get(tone, colors["accent"])
    return tk.Label(
        parent,
        text=text,
        font=("Segoe UI Semibold", 9),
        bg=bg,
        fg=fg,
        padx=10,
        pady=4,
    )


class ErrorPanel:
    """A compact error/success panel shared across screens."""

    def __init__(self, parent: tk.Misc):
        self.parent = parent
        self._visible = False
        self._build()

    def _build(self) -> None:
        self.outer = tk.Frame(self.parent, bg=self.parent.cget("bg"))
        self.panel = tk.Frame(self.outer, bg="#2a1f1f", bd=0, highlightthickness=1, highlightbackground="#4c2530")
        self.accent = tk.Frame(self.panel, bg="#ff6b6b", width=3)
        self.content = tk.Frame(self.panel, bg="#2a1f1f")
        self.icon_label = tk.Label(
            self.content,
            text="",
            font=("Segoe UI", 14),
            bg="#2a1f1f",
            fg="#ff6b6b",
        )
        self.text_frame = tk.Frame(self.content, bg="#2a1f1f")
        self.title_label = tk.Label(
            self.text_frame,
            text="",
            font=("Segoe UI", 11, "bold"),
            bg="#2a1f1f",
            fg="#ff6b6b",
            wraplength=260,
            justify="left",
            anchor="w",
        )
        self.hint_label = tk.Label(
            self.text_frame,
            text="",
            font=("Segoe UI", 10),
            bg="#2a1f1f",
            fg="#f9d46a",
            wraplength=260,
            justify="left",
            anchor="w",
        )

        self.accent.pack(side="left", fill="y")
        self.content.pack(side="left", fill="both", expand=True, padx=12, pady=8)
        self.icon_label.pack(side="left", padx=(0, 8))
        self.text_frame.pack(side="left", fill="both", expand=True)
        self.title_label.pack(anchor="w")

    def show(self, message: str, suggestion: str = "") -> None:
        self.icon_label.config(text="⚠", fg="#ff6b6b")
        self.title_label.config(text=message, fg="#ff6b6b")

        if suggestion:
            self.hint_label.config(text=suggestion, fg="#f9d46a")
            if self.hint_label.winfo_manager() == "":
                self.hint_label.pack(anchor="w", pady=(4, 0))
        else:
            self.hint_label.pack_forget()

        if not self._visible:
            self.panel.pack(fill="x", expand=True)
            self.outer.pack(fill="x", pady=(10, 10))
            self._visible = True

        self.accent.config(bg="#ff5a5a")
        self.parent.after(200, lambda: self.accent.config(bg="#ff6b6b"))

    def show_success(self, message: str, suggestion: str = "") -> None:
        self.icon_label.config(text="✓", fg="#34d399")
        self.title_label.config(text=message, fg="#34d399")
        self.accent.config(bg="#34d399")

        if suggestion:
            self.hint_label.config(text=suggestion, fg="#a7f3d0")
            if self.hint_label.winfo_manager() == "":
                self.hint_label.pack(anchor="w", pady=(4, 0))
        else:
            self.hint_label.pack_forget()

        if not self._visible:
            self.panel.pack(fill="x", expand=True)
            self.outer.pack(fill="x", pady=(10, 10))
            self._visible = True

    def hide(self) -> None:
        if self._visible:
            self.outer.pack_forget()
            self.panel.pack_forget()
            self._visible = False

        self.icon_label.config(text="", fg="#ff6b6b")
        self.title_label.config(text="", fg="#ff6b6b")
        self.hint_label.config(text="")
        self.accent.config(bg="#ff6b6b")
