"""Classical cryptography workstation."""

from __future__ import annotations

import time
import tkinter as tk
from tkinter import ttk

from auth import validators
from crypto import classical
from ui.widgets import ErrorPanel, PAGE_BG, create_notice, create_panel, create_section_header, create_terminal, styled_label


def show_classical_ui(app) -> None:
    app._clear_workspace()
    app.set_header(
        "Classical Cryptography Lab",
        "Classical cipher tooling",
        "CLASSICAL",
    )
    app.set_status("Classical workstation ready", "accent")

    workspace = app.workspace

    heading = create_section_header(
        workspace,
        "Classical Workspace",
        "Legacy cipher analysis",
        "Configure, run, inspect.",
    )
    heading.pack(fill="x", pady=(0, 14))

    body = tk.Frame(workspace, bg=PAGE_BG)
    body.pack(fill="both", expand=True)

    left = tk.Frame(body, bg=PAGE_BG, width=320)
    left.pack(side="left", fill="y")
    left.pack_propagate(False)
    center = tk.Frame(body, bg=PAGE_BG)
    center.pack(side="left", fill="both", expand=True, padx=14)
    right = tk.Frame(body, bg=PAGE_BG, width=260)
    right.pack(side="right", fill="y")
    right.pack_propagate(False)

    control = create_panel(left, "Configuration", "Algorithm, payload, key.")
    control.pack(fill="x")

    algo = ttk.Combobox(control, width=30, values=["Caesar", "Mono", "Vigenere", "Playfair", "Vernam"], state="readonly")
    algo.current(0)
    algo.pack(anchor="w", pady=(14, 10))

    styled_label(control, "Message", tone="primary").pack(anchor="w")
    msg_box = tk.Text(
        control,
        height=7,
        bg="#0f141b",
        fg="#d7ecff",
        insertbackground="#d7ecff",
        relief="flat",
        borderwidth=0,
        font=("JetBrains Mono", 10),
        wrap="word",
        padx=10,
        pady=10,
    )
    msg_box.pack(fill="x", pady=(6, 14))

    styled_label(control, "Key", tone="primary").pack(anchor="w")
    key_entry = ttk.Entry(control, width=30, justify="center")
    key_entry.pack(anchor="w", pady=(6, 8))

    error_panel = ErrorPanel(control)

    action_row = tk.Frame(control, bg=control.cget("bg"))
    action_row.pack(anchor="w", pady=(14, 0))

    terminal_panel, terminal_meta, terminal = create_terminal(center, "Result Console")
    terminal_panel.pack(fill="both", expand=True)

    copy_row = tk.Frame(terminal_panel, bg=terminal_panel.cget("bg"))
    copy_row.pack(fill="x", pady=(12, 0))
    ttk.Button(copy_row, text="Copy Output", style="Compact.TButton", command=lambda: _copy_output(app, terminal)).pack(side="left")
    ttk.Button(copy_row, text="Clear Console", style="Compact.TButton", command=lambda: terminal.delete("1.0", tk.END)).pack(side="left", padx=8)

    intel = create_panel(right, "Notes", "Algorithm context.")
    intel.pack(fill="x")

    explain = tk.Label(
        intel,
        text="",
        font=("Segoe UI", 9),
        bg=intel.cget("bg"),
        fg="#b5c8dd",
        justify="left",
        wraplength=220,
    )
    explain.pack(anchor="w", pady=(14, 16))

    history_panel = create_panel(right, "History", "Session operations.", alt=True)
    history_panel.pack(fill="both", expand=True, pady=(14, 0))
    history_list = tk.Listbox(
        history_panel,
        bg="#0a1422",
        fg="#d7ecff",
        font=("JetBrains Mono", 10),
        relief="flat",
        borderwidth=0,
        highlightthickness=0,
        activestyle="none",
    )
    history_list.pack(fill="both", expand=True, pady=(12, 0))

    create_notice(right, "Vernam needs equal lengths. Vigenere cracking is capped for performance.", tone="muted").pack(anchor="w", pady=(12, 0))

    def get_message() -> str:
        return msg_box.get("1.0", tk.END).strip()

    def set_out(text: str) -> None:
        terminal.delete("1.0", tk.END)
        terminal.insert(tk.END, text)
        terminal_meta.config(text=f"{algo.get().upper()}  {time.strftime('%H:%M:%S')}")

    def push_history(action: str, preview: str) -> None:
        history_list.insert(0, f"[{time.strftime('%H:%M:%S')}] {action}: {preview[:42]}")

    def explain_text(algorithm: str) -> None:
        data = {
            "Caesar": "Fixed shift substitution. Useful for brute-force demonstrations.",
            "Mono": "Single substitution alphabet. Frequency analysis remains effective.",
            "Vigenere": "Repeating-key polyalphabetic cipher with periodic leakage.",
            "Playfair": "Digraph substitution driven by a 5x5 key square.",
            "Vernam": "XOR model. Secure only with random, equal-length, single-use keys.",
        }
        explain.config(text=data.get(algorithm, ""))

    algo.bind("<<ComboboxSelected>>", lambda _event: explain_text(algo.get()))
    explain_text(algo.get())

    def encrypt() -> None:
        algorithm, message, key_value = algo.get(), get_message(), key_entry.get()
        msg_valid = validators.validate_classical_message(message, algorithm)
        if not msg_valid:
            error_panel.show(msg_valid.message, msg_valid.suggestion)
            return
        key_valid = validators.validate_classical_key(key_value, algorithm)
        if not key_valid:
            error_panel.show(key_valid.message, key_valid.suggestion)
            return
        if algorithm == "Vernam":
            pair_valid = validators.validate_vernam_pair(message, key_value)
            if not pair_valid:
                error_panel.show(pair_valid.message, pair_valid.suggestion)
                return

        error_panel.hide()
        try:
            if algorithm == "Caesar":
                result = classical.Caesar_En(message, int(key_value))
            elif algorithm == "Mono":
                result = classical.Mono_Enc(message, key_value)
            elif algorithm == "Vigenere":
                result = classical.Vigenere_Enc(message, key_value)
            elif algorithm == "Playfair":
                result = classical.playfairencrypt(message, key_value)
            else:
                result = classical.vernam_encrypt(message, key_value)
            set_out(result)
            push_history("ENC", result)
            app.set_status(f"{algorithm} encryption complete", "success")
        except Exception as error:
            error_panel.show(str(error), "Check the operator inputs and try again.")
            app.set_status("Classical encryption failed", "danger")

    def decrypt() -> None:
        algorithm, message, key_value = algo.get(), get_message(), key_entry.get()
        msg_valid = validators.validate_classical_message(message, algorithm)
        if not msg_valid:
            error_panel.show(msg_valid.message, msg_valid.suggestion)
            return
        key_valid = validators.validate_classical_key(key_value, algorithm)
        if not key_valid:
            error_panel.show(key_valid.message, key_valid.suggestion)
            return
        if algorithm == "Vernam":
            pair_valid = validators.validate_vernam_pair(message, key_value)
            if not pair_valid:
                error_panel.show(pair_valid.message, pair_valid.suggestion)
                return

        error_panel.hide()
        try:
            if algorithm == "Caesar":
                result = classical.Caesar_Dec(message, int(key_value))
            elif algorithm == "Mono":
                result = classical.Mono_Dec(message, key_value)
            elif algorithm == "Vigenere":
                result = classical.Vigenere_Dec(message, key_value)
            elif algorithm == "Playfair":
                result = classical.playfairdecrypt(message, key_value)
            else:
                result = classical.vernam_decrypt(message, key_value)
            set_out(result)
            push_history("DEC", result)
            app.set_status(f"{algorithm} decryption complete", "success")
        except Exception as error:
            error_panel.show(str(error), "Check the operator inputs and try again.")
            app.set_status("Classical decryption failed", "danger")

    def crack() -> None:
        algorithm, message = algo.get(), get_message()
        msg_valid = validators.validate_classical_message(message, algorithm)
        if not msg_valid:
            error_panel.show(msg_valid.message, msg_valid.suggestion)
            return

        error_panel.hide()
        try:
            if algorithm == "Caesar":
                result = classical.Caesar_Crack(message)
            elif algorithm == "Mono":
                result = classical.Mono_Crack(message)
            elif algorithm == "Vigenere":
                result = classical.Vigenere_Crack(message)
            elif algorithm == "Playfair":
                result = classical.playfaircrack(message)
            else:
                result = classical.vernam_crack(message)
            set_out(result)
            push_history("CRK", result)
            app.set_status(f"{algorithm} crack routine complete", "accent")
        except Exception as error:
            error_panel.show(str(error), "The attack routine failed on the current input.")
            app.set_status("Crack routine failed", "danger")

    ttk.Button(action_row, text="Encrypt", style="Primary.TButton", command=encrypt).grid(row=0, column=0, padx=(0, 6), pady=(0, 8), sticky="ew")
    ttk.Button(action_row, text="Decrypt", style="Accent.TButton", command=decrypt).grid(row=0, column=1, padx=(6, 0), pady=(0, 8), sticky="ew")
    ttk.Button(action_row, text="Crack", style="Secondary.TButton", command=crack).grid(row=1, column=0, columnspan=2, sticky="ew")

    ttk.Button(workspace, text="Back", style="Secondary.TButton", command=app.show_dashboard).pack(anchor="w", pady=(14, 0))


def _copy_output(app, terminal: tk.Text) -> None:
    output = terminal.get("1.0", tk.END).strip()
    if not output:
        app.set_status("No output available to copy", "danger")
        return
    app.root.clipboard_clear()
    app.root.clipboard_append(output)
    app.show_toast("Result copied to clipboard", "success")
    app.set_status("Copied classical output", "success")
