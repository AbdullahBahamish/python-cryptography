"""Dashboard, authentication, and settings views."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from auth import auth as auth_service
from auth import validators
from ui.widgets import (
    ACCENT,
    CARD_BG,
    CARD_ALT_BG,
    PAGE_BG,
    SURFACE_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    ErrorPanel,
    clear_frame,
    create_metric_tile,
    create_notice,
    create_panel,
    create_section_header,
    styled_label,
)


def show_dashboard(app) -> None:
    app._clear_workspace()
    app.set_header(
        "CipherCore Workstation",
        "Cryptographic tooling",
        "DASHBOARD",
    )
    app.set_status("Dashboard ready", "accent")
    app.update_account()

    workspace = app.workspace

    hero = tk.Frame(workspace, bg=PAGE_BG)
    hero.pack(fill="x")

    left = tk.Frame(hero, bg=PAGE_BG)
    left.pack(side="left", fill="both", expand=True, padx=(0, 16))
    right = tk.Frame(hero, bg=PAGE_BG, width=360)
    right.pack(side="right", fill="y")
    right.pack_propagate(False)

    brand_panel = create_panel(left, alt=False, padding=(28, 28))
    brand_panel.pack(fill="x")

    badge_row = tk.Frame(brand_panel, bg=brand_panel.cget("bg"))
    badge_row.pack(fill="x")
    tk.Label(
        badge_row,
        text="WORKSTATION",
        font=("JetBrains Mono", 10),
        bg="#151b24",
        fg=ACCENT,
        padx=10,
        pady=5,
    ).pack(anchor="w")

    title = tk.Label(
        brand_panel,
        text="Cryptographic operations.\nRefined and direct.",
        font=("Segoe UI Semibold", 22),
        bg=brand_panel.cget("bg"),
        fg=TEXT_PRIMARY,
        justify="left",
        anchor="w",
    )
    title.pack(anchor="w", pady=(18, 10))

    subtitle = tk.Label(
        brand_panel,
        text=(
            "Classical ciphers, modern encryption, RSA key handling, and message authentication in one workspace."
        ),
        font=("Segoe UI", 11),
        bg=brand_panel.cget("bg"),
        fg=TEXT_MUTED,
        justify="left",
        wraplength=480,
    )
    subtitle.pack(anchor="w")

    action_row = tk.Frame(brand_panel, bg=brand_panel.cget("bg"))
    action_row.pack(anchor="w", pady=(22, 0))
    if app.current_user:
        ttk.Button(action_row, text="Open Modern Workspace", style="Primary.TButton", command=app.show_modern_ui).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(action_row, text="Open Classical Lab", style="Secondary.TButton", command=app.show_classical_ui).grid(row=0, column=1, padx=8)
    else:
        ttk.Button(action_row, text="Sign In", style="Primary.TButton", command=app.show_signin).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(action_row, text="Register", style="Secondary.TButton", command=app.show_register).grid(row=0, column=1, padx=8)

    stats = tk.Frame(left, bg=PAGE_BG)
    stats.pack(fill="x", pady=(14, 0))
    create_metric_tile(stats, "MODULES", "07").pack(side="left", fill="x", expand=True, padx=(0, 8))
    create_metric_tile(stats, "RSA", "OAEP", accent="#60a5fa").pack(side="left", fill="x", expand=True, padx=8)
    create_metric_tile(stats, "KDF", "PBKDF2", accent="#2dd4bf").pack(side="left", fill="x", expand=True, padx=(8, 0))

    divider = tk.Frame(workspace, bg="#161c25", height=1)
    divider.pack(fill="x", pady=(22, 16))

    section_row = tk.Frame(workspace, bg=PAGE_BG)
    section_row.pack(fill="x")
    styled_label(section_row, "Workspaces", size=15, tone="primary").pack(side="left")
    styled_label(section_row, "Focused operator surfaces", size=10, tone="muted", bold=False).pack(side="left", padx=(12, 0), pady=(2, 0))

    bottom = tk.Frame(workspace, bg=PAGE_BG)
    bottom.pack(fill="both", expand=True, pady=(14, 0))

    preview = create_panel(bottom, "", "", padding=(20, 20))
    preview.configure(bg=SURFACE_BG, highlightbackground="#242e3a")
    preview.pack(side="left", fill="both", expand=True, padx=(0, 12))

    preview_head = tk.Frame(preview, bg=preview.cget("bg"))
    preview_head.pack(fill="x")
    styled_label(preview_head, "Operator Surfaces", size=12, tone="primary").pack(anchor="w")
    styled_label(preview_head, "Launch a focused surface.", size=9, tone="muted", bold=False).pack(anchor="w", pady=(3, 0))

    preview_grid = tk.Frame(preview, bg=preview.cget("bg"))
    preview_grid.pack(fill="both", expand=True, pady=(16, 0))
    _launch_tile(preview_grid, "Classical Cryptography", "Caesar, Monoalphabetic, Vigenere, Playfair, Vernam", app.show_classical_ui).grid(row=0, column=0, sticky="nsew", padx=(0, 14), pady=(0, 14))
    _launch_tile(preview_grid, "Modern Cryptography", "AES, DES, RSA hybrid encryption, HMAC", app.show_modern_ui).grid(row=0, column=1, sticky="nsew", padx=(14, 0), pady=(0, 14))
    _launch_tile(preview_grid, "RSA Workspace", "Key generation, import/export, file payload encryption", lambda: app.show_modern_ui(initial_algorithm="RSA", focus="rsa")).grid(row=1, column=0, sticky="nsew", padx=(0, 14), pady=(14, 0))
    _launch_tile(preview_grid, "Hashing & Authentication", "bcrypt, HMAC verification, integrity workflows", lambda: app.show_modern_ui(initial_algorithm="MAC", focus="hash")).grid(row=1, column=1, sticky="nsew", padx=(14, 0), pady=(14, 0))
    preview_grid.columnconfigure(0, weight=1)
    preview_grid.columnconfigure(1, weight=1)

    side_panel = create_panel(right, "Notes", "Current posture.", padding=(18, 18))
    side_panel.configure(bg=CARD_BG, highlightbackground="#222b36")
    side_panel.pack(fill="both", expand=True)

    notice_text = (
        "Persistent shell, gated operator modules, and denser control surfaces."
    )
    tk.Label(
        side_panel,
        text=notice_text,
        font=("Segoe UI", 10),
        bg=side_panel.cget("bg"),
        fg=TEXT_MUTED,
        justify="left",
        wraplength=300,
    ).pack(anchor="w", pady=(12, 16))

    signal = create_notice(side_panel, "RSA uses OAEP. Passwords are bcrypt-hashed. AES/DES keys use PBKDF2.", tone="muted")
    signal.pack(anchor="w")

    if app.current_user:
        create_notice(side_panel, f"Operator: {app.current_user}", tone="success").pack(anchor="w", pady=(16, 0))
    else:
        create_notice(side_panel, "Guest mode active. Sign in to unlock workspaces.", tone="muted").pack(anchor="w", pady=(16, 0))


def _launch_tile(parent: tk.Misc, title: str, subtitle: str, command) -> tk.Frame:
    shadow = tk.Frame(parent, bg="#0a0f15")
    tile = tk.Frame(shadow, bg="#1a212b", highlightthickness=1, highlightbackground="#2a3441", padx=20, pady=18)
    tile.pack(fill="both", expand=True, padx=(0, 1), pady=(0, 1))

    accent_bar = tk.Frame(tile, bg="#7faec0", width=28, height=2)
    accent_bar.pack(anchor="w", pady=(0, 12))
    styled_label(tile, title, size=13, tone="primary").pack(anchor="w")
    tk.Label(
        tile,
        text=subtitle,
        font=("Segoe UI", 9),
        bg=tile.cget("bg"),
        fg="#8794a6",
        wraplength=250,
        justify="left",
    ).pack(anchor="w", pady=(6, 18))

    button_row = tk.Frame(tile, bg=tile.cget("bg"))
    button_row.pack(anchor="w")
    ttk.Button(button_row, text="Launch", style="Primary.TButton", command=command).pack(anchor="w")

    return shadow


def show_signin(app) -> None:
    app._clear_workspace()
    app.set_header("Sign In", "Unlock operator workspaces.", "AUTH")
    app.set_status("Awaiting credentials", "accent")

    frame = tk.Frame(app.workspace, bg=PAGE_BG)
    frame.pack(fill="both", expand=True)

    panel = create_panel(frame, "Secure Sign-In", "Local bcrypt authentication.", padding=(22, 22))
    panel.pack(pady=(48, 0))

    styled_label(panel, "Username", tone="primary").pack(anchor="w")
    username_entry = ttk.Entry(panel, width=34, justify="center")
    username_entry.pack(pady=(6, 16))

    styled_label(panel, "Password", tone="primary").pack(anchor="w")
    password_entry = ttk.Entry(panel, width=34, show="*", justify="center")
    password_entry.pack(pady=(6, 8))

    error_panel = ErrorPanel(panel)

    def login_action() -> None:
        user_val = username_entry.get().strip()
        pass_val = password_entry.get().strip()

        user_valid = validators.validate_username(user_val)
        if not user_valid:
            error_panel.show(user_valid.message, user_valid.suggestion)
            username_entry.focus()
            return

        pass_valid = validators.validate_password_for_login(pass_val)
        if not pass_valid:
            error_panel.show(pass_valid.message, pass_valid.suggestion)
            password_entry.focus()
            return

        result = auth_service.login(user_val, pass_val)
        if result == "Login successful":
            app.current_user = user_val
            app.update_account()
            app.set_status("Operator session authenticated", "success")
            app.show_toast("Authenticated successfully", "success")
            app.show_dashboard()
        else:
            error_panel.show(result, "Check your username and password.")
            app.set_status("Authentication failed", "danger")

    action_row = tk.Frame(panel, bg=panel.cget("bg"))
    action_row.pack(pady=(14, 0))
    ttk.Button(action_row, text="Sign In", style="Primary.TButton", command=login_action).grid(row=0, column=0, padx=6)
    ttk.Button(action_row, text="Register", style="Secondary.TButton", command=app.show_register).grid(row=0, column=1, padx=6)
    ttk.Button(panel, text="Back", style="Secondary.TButton", command=app.show_dashboard).pack(pady=(14, 0))


def show_register(app) -> None:
    app._clear_workspace()
    app.set_header("Register", "Create a local operator account.", "REGISTER")
    app.set_status("Ready to register operator", "accent")

    frame = tk.Frame(app.workspace, bg=PAGE_BG)
    frame.pack(fill="both", expand=True)

    panel = create_panel(frame, "Registration", "Password policy enforced.", padding=(22, 22))
    panel.pack(pady=(42, 0))

    styled_label(panel, "Username", tone="primary").pack(anchor="w")
    username_entry = ttk.Entry(panel, width=34, justify="center")
    username_entry.pack(pady=(6, 14))

    styled_label(panel, "Password", tone="primary").pack(anchor="w")
    password_entry = ttk.Entry(panel, width=34, show="*", justify="center")
    password_entry.pack(pady=(6, 14))

    styled_label(panel, "Confirm Password", tone="primary").pack(anchor="w")
    confirm_entry = ttk.Entry(panel, width=34, show="*", justify="center")
    confirm_entry.pack(pady=(6, 8))

    error_panel = ErrorPanel(panel)

    def register_action() -> None:
        user_val = username_entry.get().strip()
        pass_val = password_entry.get().strip()
        confirm_val = confirm_entry.get().strip()

        user_valid = validators.validate_username(user_val)
        if not user_valid:
            error_panel.show(user_valid.message, user_valid.suggestion)
            username_entry.focus()
            return

        pass_valid = validators.validate_password_for_register(pass_val)
        if not pass_valid:
            error_panel.show(pass_valid.message, pass_valid.suggestion)
            password_entry.focus()
            return

        match_valid = validators.validate_password_match(pass_val, confirm_val)
        if not match_valid:
            error_panel.show(match_valid.message, match_valid.suggestion)
            confirm_entry.focus()
            return

        success, message = auth_service.register(user_val, pass_val)
        if success:
            error_panel.show_success(message, "You can sign in immediately from this workstation.")
            app.set_status("Operator account registered", "success")
            app.show_toast("Registration complete", "success")
        else:
            error_panel.show(message, "Try a different username or strengthen the password.")
            app.set_status("Registration blocked", "danger")

    action_row = tk.Frame(panel, bg=panel.cget("bg"))
    action_row.pack(pady=(14, 0))
    ttk.Button(action_row, text="Create Account", style="Primary.TButton", command=register_action).grid(row=0, column=0, padx=6)
    ttk.Button(action_row, text="Sign In", style="Secondary.TButton", command=app.show_signin).grid(row=0, column=1, padx=6)
    ttk.Button(panel, text="Back", style="Secondary.TButton", command=app.show_dashboard).pack(pady=(14, 0))


def show_settings(app) -> None:
    app._clear_workspace()
    app.set_header("Settings", "Visual system and shortcuts.", "SETTINGS")
    app.set_status("Settings overview ready", "accent")

    workspace = app.workspace

    grid = tk.Frame(workspace, bg=PAGE_BG)
    grid.pack(fill="both", expand=True)

    left = create_panel(grid, "Visual System", "Current shell choices used across the workstation.")
    left.pack(side="left", fill="both", expand=True, padx=(0, 12))
    create_notice(left, "Typography: Segoe UI + JetBrains Mono", tone="muted").pack(anchor="w", pady=(12, 8))
    create_notice(left, "Theme: matte graphite panels, restrained cyan accents, low-glare surfaces", tone="muted").pack(anchor="w", pady=8)
    create_notice(left, "Density: shell-first layout with compressed cards and persistent navigation", tone="muted").pack(anchor="w", pady=8)

    right = create_panel(grid, "Operator Shortcuts", "Quick access bindings baked into the shell.")
    right.pack(side="left", fill="both", expand=True, padx=(12, 0))
    for shortcut in [
        "Ctrl+1  Dashboard",
        "Ctrl+2  Classical Cryptography",
        "Ctrl+3  Modern Cryptography",
        "Ctrl+L  Sign-In",
        "Esc     Dashboard",
    ]:
        tk.Label(right, text=shortcut, font=("JetBrains Mono", 10), bg=right.cget("bg"), fg=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=6)
