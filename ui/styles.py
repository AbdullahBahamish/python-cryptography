"""Centralized ttk styling."""

from __future__ import annotations

from tkinter import ttk


def setup_ttk_style() -> None:
    """Configure the shared ttk theme."""
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TFrame", background="#0b0f14")
    style.configure("Card.TFrame", background="#11161e", relief="flat", borderwidth=0)
    style.configure("TLabel", background="#0b0f14", foreground="#d7deea", font=("Segoe UI", 13))
    style.configure(
        "TEntry",
        font=("JetBrains Mono", 11),
        fieldbackground="#0f141b",
        foreground="#e6edf5",
        insertcolor="#e6edf5",
        borderwidth=1,
        relief="flat",
        padding=8,
    )
    style.configure(
        "TCombobox",
        font=("Segoe UI", 11),
        padding=5,
        fieldbackground="#0f141b",
        foreground="#e6edf5",
        arrowcolor="#97a3b6",
        borderwidth=1,
        relief="flat",
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#0f141b")],
        selectbackground=[("readonly", "#0f141b")],
        selectforeground=[("readonly", "#e6edf5")],
    )

    style.configure(
        "Primary.TButton",
        font=("Segoe UI Semibold", 11),
        padding=(14, 8),
        background="#4e8799",
        foreground="#ffffff",
        borderwidth=0,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", "#5d99ac"), ("pressed", "#406f7d")],
        foreground=[("disabled", "#d1d5db")],
    )

    style.configure(
        "Secondary.TButton",
        font=("Segoe UI Semibold", 11),
        padding=(14, 8),
        background="#0b0f14",
        foreground="#c5d0dc",
        borderwidth=1,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Secondary.TButton",
        background=[("active", "#11161e"), ("pressed", "#161d27")],
        foreground=[("disabled", "#9ca3af")],
    )

    style.configure(
        "Accent.TButton",
        font=("Segoe UI Semibold", 11),
        padding=(14, 8),
        background="#1d2935",
        foreground="#ffffff",
        borderwidth=0,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Accent.TButton",
        background=[("active", "#223241"), ("pressed", "#18222c")],
        foreground=[("disabled", "#d1d5db")],
    )

    style.configure(
        "Compact.TButton",
        font=("Segoe UI Semibold", 10),
        padding=(10, 5),
        background="#0f141b",
        foreground="#c5d0dc",
        borderwidth=1,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Compact.TButton",
        background=[("active", "#151b24"), ("pressed", "#10151d")],
        foreground=[("disabled", "#9ca3af")],
    )
