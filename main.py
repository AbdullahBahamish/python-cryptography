"""Application entry point and workstation shell."""

from __future__ import annotations

import time
import tkinter as tk

from ui.classical_ui import show_classical_ui
from ui.login_ui import show_dashboard, show_register, show_settings, show_signin
from ui.modern_ui import show_modern_ui
from ui.styles import setup_ttk_style
from ui.widgets import (
    ACCENT,
    PAGE_BG,
    SIDEBAR_BG,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    clear_frame,
    fade_in_window,
    styled_label,
)

NAV_ITEMS = [
    ("Dashboard", "dashboard"),
    ("Classical Cryptography", "classical"),
    ("Modern Cryptography", "modern"),
    ("RSA Workspace", "rsa"),
    ("File Encryption", "file"),
    ("Hashing & Authentication", "hash"),
    ("Settings", "settings"),
]


class GUI:
    """Main Tkinter application controller."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.geometry("1280x820")
        self.root.minsize(1100, 700)
        self.root.title("CipherCore Workstation")
        self.root.configure(bg=PAGE_BG)

        self.current_user: str | None = None
        self.public_key = None
        self.private_key = None
        self.nav_buttons: dict[str, tk.Button] = {}
        self.toast_label: tk.Label | None = None

        setup_ttk_style()
        self._build_shell()
        self._bind_shortcuts()

        self.show_dashboard()
        fade_in_window(self.root)
        self.root.mainloop()

    def _build_shell(self) -> None:
        self.shell = tk.Frame(self.root, bg=PAGE_BG)
        self.shell.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.shell, bg=SIDEBAR_BG, width=164)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main_area = tk.Frame(self.shell, bg=PAGE_BG)
        self.main_area.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(self.main_area, bg=PAGE_BG, height=64)
        self.header.pack(fill="x", padx=18, pady=(14, 8))
        self.header.pack_propagate(False)

        self.header_text = tk.Frame(self.header, bg=PAGE_BG)
        self.header_text.pack(side="left", fill="y")
        self.header_title = tk.Label(
            self.header_text,
            text="CipherCore Workstation",
            font=("Segoe UI Semibold", 18),
            bg=PAGE_BG,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        self.header_title.pack(anchor="w")
        self.header_subtitle = tk.Label(
            self.header_text,
            text="Cryptographic tooling",
            font=("Segoe UI", 10),
            bg=PAGE_BG,
            fg=TEXT_MUTED,
            anchor="w",
        )
        self.header_subtitle.pack(anchor="w", pady=(6, 0))

        self.header_right = tk.Frame(self.header, bg=PAGE_BG)
        self.header_right.pack(side="right", fill="y")
        self.header_context = tk.Label(
            self.header_right,
            text="OFFLINE READY",
            font=("JetBrains Mono", 9),
            bg="#11161e",
            fg=ACCENT,
            padx=10,
            pady=5,
        )
        self.header_context.pack(anchor="e", pady=(4, 8))
        self.header_clock = tk.Label(
            self.header_right,
            text="",
            font=("JetBrains Mono", 9),
            bg=PAGE_BG,
            fg=TEXT_MUTED,
        )
        self.header_clock.pack(anchor="e")

        self.workspace_shell = tk.Frame(self.main_area, bg=PAGE_BG)
        self.workspace_shell.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        self.workspace_canvas = tk.Canvas(
            self.workspace_shell,
            bg=PAGE_BG,
            borderwidth=0,
            highlightthickness=0,
            yscrollincrement=24,
        )
        self.workspace_scrollbar = tk.Scrollbar(
            self.workspace_shell,
            orient="vertical",
            command=self.workspace_canvas.yview,
            bg=SIDEBAR_BG,
            troughcolor=PAGE_BG,
            activebackground="#1d2632",
            width=12,
        )
        self.workspace_canvas.configure(yscrollcommand=self.workspace_scrollbar.set)
        self.workspace_canvas.pack(side="left", fill="both", expand=True)
        self.workspace_scrollbar.pack(side="right", fill="y")

        self.workspace = tk.Frame(self.workspace_canvas, bg=PAGE_BG)
        self.workspace_window = self.workspace_canvas.create_window((0, 0), window=self.workspace, anchor="nw")
        self.workspace.bind("<Configure>", self._sync_workspace_scrollregion)
        self.workspace_canvas.bind("<Configure>", self._sync_workspace_width)
        self.workspace_canvas.bind("<Enter>", self._bind_workspace_wheel)
        self.workspace_canvas.bind("<Leave>", self._unbind_workspace_wheel)

        self.statusbar = tk.Frame(self.main_area, bg="#0a0d12", height=28)
        self.statusbar.pack(fill="x", side="bottom")
        self.statusbar.pack_propagate(False)
        self.status_label = tk.Label(
            self.statusbar,
            text="System ready",
            font=("Segoe UI", 9),
            bg="#0a0d12",
            fg=TEXT_MUTED,
        )
        self.status_label.pack(side="left", padx=14)
        self.status_hint = tk.Label(
            self.statusbar,
            text="Ctrl+1 Dashboard  Ctrl+2 Classical  Ctrl+3 Modern",
            font=("JetBrains Mono", 8),
            bg="#0a0d12",
            fg="#62748b",
        )
        self.status_hint.pack(side="right", padx=14)

        self._build_sidebar()
        self._tick_clock()

    def _build_sidebar(self) -> None:
        brand = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        brand.pack(fill="x", padx=16, pady=(18, 12))

        logo = tk.Canvas(brand, width=36, height=36, bg=SIDEBAR_BG, highlightthickness=0)
        logo.pack(anchor="w")
        logo.create_oval(5, 5, 31, 31, outline="#7da6b5", width=1)
        logo.create_line(11, 18, 25, 18, fill="#7da6b5", width=1)
        logo.create_line(18, 11, 18, 25, fill="#7da6b5", width=1)

        styled_label(brand, "CipherCore", size=14, tone="primary").pack(anchor="w", pady=(10, 0))
        styled_label(brand, "Workstation", size=9, tone="muted", bold=False).pack(anchor="w", pady=(2, 0))

        nav = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        nav.pack(fill="x", padx=10, pady=(6, 0))

        nav_labels = {
            "dashboard": "◦ Dashboard",
            "classical": "◦ Classical",
            "modern": "◦ Modern",
            "rsa": "◦ RSA",
            "file": "◦ Files",
            "hash": "◦ Auth",
            "settings": "◦ Settings",
        }
        for label, key in NAV_ITEMS:
            button = tk.Button(
                nav,
                text=nav_labels[key],
                font=("Segoe UI", 10),
                bg=SIDEBAR_BG,
                fg=TEXT_MUTED,
                activebackground="#11161e",
                activeforeground=TEXT_PRIMARY,
                bd=0,
                relief="flat",
                anchor="w",
                padx=12,
                pady=8,
                command=lambda nav_key=key: self.route(nav_key),
                highlightthickness=0,
            )
            button.pack(fill="x", pady=2)
            self.nav_buttons[key] = button

        account = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        account.pack(side="bottom", fill="x", padx=14, pady=12)
        self.account_title = tk.Label(
            account,
            text="Guest Session",
            font=("Segoe UI Semibold", 10),
            bg=SIDEBAR_BG,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        self.account_title.pack(anchor="w", pady=(8, 2))
        self.account_meta = tk.Label(
            account,
            text="Sign in to unlock operator workspaces.",
            font=("Segoe UI", 8),
            bg=SIDEBAR_BG,
            fg=TEXT_MUTED,
            justify="left",
            anchor="w",
        )
        self.account_meta.pack(anchor="w", pady=(0, 6))

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-1>", lambda _e: self.show_dashboard())
        self.root.bind("<Control-2>", lambda _e: self.show_classical_ui())
        self.root.bind("<Control-3>", lambda _e: self.show_modern_ui())
        self.root.bind("<Control-l>", lambda _e: self.show_signin())
        self.root.bind("<Escape>", lambda _e: self.show_dashboard())

    def _tick_clock(self) -> None:
        self.header_clock.config(text=time.strftime("%Y-%m-%d  %H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    def _clear_workspace(self) -> None:
        clear_frame(self.workspace)
        self.workspace_canvas.yview_moveto(0)

    def _sync_workspace_scrollregion(self, _event: tk.Event) -> None:
        self.workspace_canvas.configure(scrollregion=self.workspace_canvas.bbox("all"))

    def _sync_workspace_width(self, event: tk.Event) -> None:
        self.workspace_canvas.itemconfigure(self.workspace_window, width=event.width)

    def _bind_workspace_wheel(self, _event: tk.Event) -> None:
        self.root.bind_all("<MouseWheel>", self._on_workspace_wheel)

    def _unbind_workspace_wheel(self, _event: tk.Event) -> None:
        self.root.unbind_all("<MouseWheel>")

    def _on_workspace_wheel(self, event: tk.Event) -> None:
        self.workspace_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def set_header(self, title: str, subtitle: str, context: str = "OFFLINE READY") -> None:
        self.header_title.config(text=title)
        self.header_subtitle.config(text=subtitle)
        self.header_context.config(text=context)

    def set_status(self, message: str, tone: str = "muted") -> None:
        colors = {"muted": TEXT_MUTED, "success": SUCCESS, "accent": ACCENT, "danger": "#f87171"}
        self.status_label.config(text=message, fg=colors.get(tone, TEXT_MUTED))

    def set_active_nav(self, active_key: str) -> None:
        for key, button in self.nav_buttons.items():
            if key == active_key:
                button.config(bg="#11161e", fg=TEXT_PRIMARY)
            else:
                button.config(bg=SIDEBAR_BG, fg=TEXT_MUTED)

    def show_toast(self, message: str, tone: str = "accent") -> None:
        colors = {"accent": ("#0f2235", ACCENT), "success": ("#0d2e2b", SUCCESS), "danger": ("#34131a", "#fca5a5")}
        bg, fg = colors.get(tone, colors["accent"])
        if self.toast_label is not None:
            self.toast_label.destroy()
        self.toast_label = tk.Label(
            self.workspace,
            text=message,
            font=("Segoe UI Semibold", 10),
            bg=bg,
            fg=fg,
            padx=14,
            pady=8,
        )
        self.toast_label.place(relx=0.985, rely=0.015, anchor="ne")
        self.root.after(2600, self._hide_toast)

    def _hide_toast(self) -> None:
        if self.toast_label is not None:
            self.toast_label.destroy()
            self.toast_label = None

    def update_account(self) -> None:
        if self.current_user:
            self.account_title.config(text=self.current_user)
            self.account_meta.config(text="Authenticated operator session active.")
        else:
            self.account_title.config(text="Guest Session")
            self.account_meta.config(text="Sign in to unlock operator workspaces.")

    def require_auth(self) -> bool:
        if self.current_user:
            return True
        self.show_signin()
        self.set_status("Authentication required for operator workspaces", "danger")
        self.show_toast("Sign in to access cryptography workspaces", "danger")
        return False

    def route(self, key: str) -> None:
        routes = {
            "dashboard": self.show_dashboard,
            "classical": self.show_classical_ui,
            "modern": self.show_modern_ui,
            "rsa": lambda: self.show_modern_ui(initial_algorithm="RSA", focus="rsa"),
            "file": lambda: self.show_modern_ui(initial_algorithm="RSA", focus="file"),
            "hash": lambda: self.show_modern_ui(initial_algorithm="MAC", focus="hash"),
            "settings": self.show_settings,
        }
        routes[key]()

    def show_dashboard(self) -> None:
        self.set_active_nav("dashboard")
        show_dashboard(self)

    def show_signin(self) -> None:
        self.set_active_nav("dashboard")
        show_signin(self)

    def show_register(self) -> None:
        self.set_active_nav("dashboard")
        show_register(self)

    def show_settings(self) -> None:
        self.set_active_nav("settings")
        show_settings(self)

    def show_classical_ui(self) -> None:
        if not self.require_auth():
            return
        self.set_active_nav("classical")
        show_classical_ui(self)

    def show_modern_ui(self, initial_algorithm: str = "RSA", focus: str = "modern") -> None:
        if not self.require_auth():
            return
        nav_key = focus if focus in self.nav_buttons else "modern"
        if nav_key == "modern":
            self.set_active_nav("modern")
        else:
            self.set_active_nav(nav_key)
        show_modern_ui(self, initial_algorithm=initial_algorithm, focus=focus)


if __name__ == "__main__":
    GUI()
