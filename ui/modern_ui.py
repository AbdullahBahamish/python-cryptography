"""Modern cryptography workstation."""

from __future__ import annotations

import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from auth import validators
from crypto import machash, modern
from crypto.key_manager import (
    build_encrypted_file_payload,
    export_keys,
    generate_rsa_keys,
    get_keys,
    hybrid_decrypt,
    hybrid_encrypt,
    import_keys,
    parse_encrypted_file_payload,
    save,
)
from ui.widgets import ErrorPanel, PAGE_BG, create_notice, create_panel, create_section_header, create_terminal, styled_label


def show_modern_ui(app, initial_algorithm: str = "RSA", focus: str = "modern") -> None:
    app._clear_workspace()
    if app.public_key is None or app.private_key is None:
        app.public_key, app.private_key = get_keys()

    title_map = {
        "rsa": "RSA Workspace",
        "file": "File Encryption",
        "hash": "Hashing & Authentication",
        "modern": "Modern Cryptography",
    }
    subtitle_map = {
        "rsa": "RSA operations and key handling.",
        "file": "File payload encryption and recovery.",
        "hash": "HMAC generation and verification.",
        "modern": "RSA, AES, DES, and HMAC workflows.",
    }

    app.set_header(title_map.get(focus, "Modern Cryptography"), subtitle_map.get(focus, subtitle_map["modern"]), "MODERN")
    app.set_status("Modern workstation ready", "accent")

    workspace = app.workspace
    heading = create_section_header(
        workspace,
        "Modern Workspace",
        "Encryption and verification",
        "Configure, run, inspect.",
    )
    heading.pack(fill="x", pady=(0, 14))

    body = tk.Frame(workspace, bg=PAGE_BG)
    body.pack(fill="both", expand=True)

    left = tk.Frame(body, bg=PAGE_BG, width=330)
    left.pack(side="left", fill="y")
    left.pack_propagate(False)
    center = tk.Frame(body, bg=PAGE_BG)
    center.pack(side="left", fill="both", expand=True, padx=14)
    right = tk.Frame(body, bg=PAGE_BG, width=270)
    right.pack(side="right", fill="y")
    right.pack_propagate(False)

    control = create_panel(left, "Configuration", "Algorithm, payload, key.")
    control.pack(fill="x")

    algo_values = ["RSA", "DES", "AES", "MAC"]
    algo = ttk.Combobox(control, width=30, values=algo_values, state="readonly")
    algo.current(algo_values.index(initial_algorithm) if initial_algorithm in algo_values else 0)
    algo.pack(anchor="w", pady=(14, 10))

    styled_label(control, "Message / Payload", tone="primary").pack(anchor="w")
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

    styled_label(control, "Key / Secret", tone="primary").pack(anchor="w")
    key_entry = ttk.Entry(control, width=30, justify="center")
    key_entry.pack(anchor="w", pady=(6, 10))

    mode_label = styled_label(control, "Mode", tone="primary")
    mode_box = ttk.Combobox(control, width=30, state="readonly")

    mac_label = styled_label(control, "MAC Value", tone="primary")
    mac_entry = ttk.Entry(control, width=30, justify="center")

    error_panel = ErrorPanel(control)

    action_row = tk.Frame(control, bg=control.cget("bg"))
    action_row.pack(anchor="w", pady=(14, 0))

    terminal_panel, terminal_meta, terminal = create_terminal(center, "Secure Console")
    terminal_panel.pack(fill="both", expand=True)

    console_actions = tk.Frame(terminal_panel, bg=terminal_panel.cget("bg"))
    console_actions.pack(fill="x", pady=(12, 0))
    ttk.Button(console_actions, text="Copy Output", style="Compact.TButton", command=lambda: _copy_output(app, terminal)).pack(side="left")
    ttk.Button(console_actions, text="Clear Console", style="Compact.TButton", command=lambda: terminal.delete("1.0", tk.END)).pack(side="left", padx=8)

    key_panel = create_panel(right, "RSA", "Keys and metadata.")
    key_panel.pack(fill="x")

    fingerprint_value = tk.Label(
        key_panel,
        text="No active fingerprint",
        font=("JetBrains Mono", 10),
        bg=key_panel.cget("bg"),
        fg="#d7ecff",
        justify="left",
        wraplength=230,
    )
    fingerprint_value.pack(anchor="w", pady=(12, 10))

    key_meta = tk.Label(
        key_panel,
        text="2048-bit keypair will load on demand.",
        font=("Segoe UI", 10),
        bg=key_panel.cget("bg"),
        fg="#8fa4bd",
        justify="left",
        wraplength=230,
    )
    key_meta.pack(anchor="w", pady=(0, 12))

    rsa_controls = tk.Frame(key_panel, bg=key_panel.cget("bg"))
    rsa_controls.pack(anchor="w")
    generate_keys_btn = ttk.Button(rsa_controls, text="Generate Keys", style="Compact.TButton", width=13)
    save_keys_btn = ttk.Button(rsa_controls, text="Save Keys", style="Compact.TButton", width=13)
    load_keys_btn = ttk.Button(rsa_controls, text="Load Keys", style="Compact.TButton", width=13)
    generate_keys_btn.grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")
    save_keys_btn.grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")
    load_keys_btn.grid(row=1, column=0, columnspan=2, pady=4, sticky="ew")

    file_panel = create_panel(right, "File Encryption", "Encrypt or restore file payloads.", alt=True)
    file_panel.pack(fill="x", pady=(14, 0))
    selected_file_label = styled_label(file_panel, "No file selected", size=10, tone="muted")
    selected_file_label.pack(anchor="w", pady=(12, 10))
    file_row = tk.Frame(file_panel, bg=file_panel.cget("bg"))
    file_row.pack(anchor="w")
    choose_btn = ttk.Button(file_row, text="Choose File", style="Compact.TButton", width=13)
    encrypt_file_btn = ttk.Button(file_row, text="Encrypt File", style="Compact.TButton", width=13)
    decrypt_file_btn = ttk.Button(file_row, text="Decrypt File", style="Compact.TButton", width=13)
    choose_btn.grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")
    encrypt_file_btn.grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")
    decrypt_file_btn.grid(row=1, column=0, columnspan=2, pady=4, sticky="ew")

    history_panel = create_panel(right, "History", "Session operations.")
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

    ttk.Button(workspace, text="Back", style="Secondary.TButton", command=app.show_dashboard).pack(anchor="w", pady=(14, 0))

    file_path_var = tk.StringVar()

    def get_message() -> str:
        return msg_box.get("1.0", tk.END).strip()

    def set_out(text: str | bool) -> None:
        terminal.delete("1.0", tk.END)
        terminal.insert(tk.END, str(text))
        terminal_meta.config(text=f"{algo.get().upper()}  {time.strftime('%H:%M:%S')}")

    def push_history(action: str, preview: str) -> None:
        history_list.insert(0, f"[{time.strftime('%H:%M:%S')}] {action}: {preview[:40]}")

    def update_key_metadata() -> None:
        if not getattr(app, "public_key", None):
            fingerprint_value.config(text="No active fingerprint")
            key_meta.config(text="2048-bit keypair will load on demand.")
            return
        modulus_hex = format(app.public_key.n, "x")
        fingerprint = ":".join(modulus_hex[index : index + 4] for index in range(0, 24, 4))
        fingerprint_value.config(text=f"Fingerprint  {fingerprint}")
        key_meta.config(text="RSA 2048 active. OAEP wraps the AES session key.")

    def update_side_notice() -> None:
        mode_label.pack_forget()
        mode_box.pack_forget()
        mac_label.pack_forget()
        mac_entry.pack_forget()

        if algo.get() in {"AES", "DES"}:
            mode_box.config(values=["ECB", "CBC", "CFB", "OFB", "CTR"])
            mode_box.current(0)
            mode_label.pack(anchor="w", pady=(2, 0))
            mode_box.pack(anchor="w", pady=(6, 10))
        if algo.get() == "MAC":
            mac_label.pack(anchor="w", pady=(2, 0))
            mac_entry.pack(anchor="w", pady=(6, 10))

    def choose_file() -> None:
        path = filedialog.askopenfilename(title="Select a file")
        if path:
            file_path_var.set(path)
            selected_file_label.config(text=f"Selected file: {os.path.basename(path)}")
            app.set_status("File attached", "accent")

    def encrypt_file() -> None:
        filepath = file_path_var.get()
        file_valid = validators.validate_file_path(filepath)
        if not file_valid:
            error_panel.show(file_valid.message, file_valid.suggestion)
            return
        try:
            with open(filepath, "rb") as handle:
                payload = build_encrypted_file_payload(filepath, handle.read())
            encrypted = hybrid_encrypt(payload, app.public_key)

            original_dir = os.path.dirname(filepath)
            original_name = os.path.splitext(os.path.basename(filepath))[0]
            save_path = os.path.join(original_dir, f"{original_name}_encrypted.enc")
            with open(save_path, "w", encoding="utf-8") as handle:
                handle.write(encrypted)

            messagebox.showinfo("Success", f"File encrypted successfully!\nSaved as: {save_path}")
            app.set_status("RSA file encryption complete", "success")
            app.show_toast("Encrypted file payload saved", "success")
            push_history("FILE-ENC", os.path.basename(save_path))
        except (OSError, ValueError, TypeError) as error:
            error_panel.show(str(error), "Ensure the file is readable and the RSA keypair is valid.")
            app.set_status("File encryption failed", "danger")

    def decrypt_file() -> None:
        filepath = file_path_var.get()
        file_valid = validators.validate_file_path(filepath)
        if not file_valid:
            error_panel.show(file_valid.message, file_valid.suggestion)
            return
        ext_valid = validators.validate_encrypted_file(filepath)
        if not ext_valid:
            error_panel.show(ext_valid.message, ext_valid.suggestion)
            return
        try:
            with open(filepath, "r", encoding="utf-8") as handle:
                encrypted = handle.read()
            decrypted_payload = hybrid_decrypt(encrypted, app.private_key)
            decrypted_data, original_name, original_extension = parse_encrypted_file_payload(decrypted_payload)

            fallback_name = os.path.splitext(os.path.basename(filepath))[0]
            if fallback_name.endswith("_encrypted"):
                fallback_name = fallback_name[:-10]

            resolved_name = original_name or fallback_name
            resolved_extension = original_extension or ".dec"
            save_path = os.path.join(os.path.dirname(filepath), f"{resolved_name}_decrypted{resolved_extension}")
            with open(save_path, "wb") as handle:
                handle.write(decrypted_data)

            messagebox.showinfo("Success", f"File decrypted successfully!\nSaved as: {save_path}")
            app.set_status("RSA file decryption complete", "success")
            app.show_toast("Recovered original file payload", "success")
            push_history("FILE-DEC", os.path.basename(save_path))
        except (OSError, ValueError, TypeError) as error:
            error_panel.show(str(error), "Ensure the encrypted file and RSA keypair are valid.")
            app.set_status("File decryption failed", "danger")

    def regen_keys() -> None:
        try:
            app.public_key, app.private_key = generate_rsa_keys()
            save(app.public_key, app.private_key)
            update_key_metadata()
            app.set_status("Generated and persisted new RSA keypair", "success")
            app.show_toast("RSA keypair generated", "success")
            push_history("KEYGEN", "RSA-2048 refreshed")
        except Exception as error:
            error_panel.show(str(error), "Try again or verify filesystem permissions.")
            app.set_status("RSA key generation failed", "danger")

    def load_keys() -> None:
        try:
            public_key, private_key = import_keys()
            if public_key and private_key:
                app.public_key = public_key
                app.private_key = private_key
                update_key_metadata()
                app.set_status("Imported RSA keypair successfully", "success")
                app.show_toast("RSA keypair loaded", "success")
                push_history("KEYLOAD", "External keypair imported")
            else:
                error_panel.show("No keys selected or invalid file.", "Select a valid RSA JSON key file.")
                app.set_status("Key import cancelled", "danger")
        except Exception as error:
            error_panel.show(str(error), "Ensure the selected file contains a valid RSA keypair.")
            app.set_status("Key import failed", "danger")

    def save_keys_action() -> None:
        export_keys(app.public_key, app.private_key)
        app.set_status("Key export dialog opened", "accent")

    def encrypt() -> None:
        algorithm = algo.get()
        message = get_message()
        key_value = key_entry.get()
        mode = mode_box.get() if algorithm in {"AES", "DES"} else None

        msg_valid = validators.validate_modern_message(message, algorithm)
        if not msg_valid:
            error_panel.show(msg_valid.message, msg_valid.suggestion)
            return
        key_valid = validators.validate_modern_key(key_value, algorithm, mode)
        if not key_valid:
            error_panel.show(key_valid.message, key_valid.suggestion)
            return
        mode_valid = validators.validate_modern_mode(mode, algorithm)
        if not mode_valid:
            error_panel.show(mode_valid.message, mode_valid.suggestion)
            return

        error_panel.hide()
        try:
            if algorithm == "RSA":
                result = hybrid_encrypt(message, app.public_key)
            elif algorithm == "AES":
                result = modern.aes_encrypt(message, key_value, mode)
            elif algorithm == "DES":
                result = modern.des_encrypt(message, key_value, mode)
            else:
                result = machash.generate_mac(message, key_value)
            set_out(result)
            push_history("ENC", str(result))
            app.set_status(f"{algorithm} operation complete", "success")
        except Exception as error:
            error_panel.show(str(error), "Check the payload and operator configuration.")
            app.set_status("Modern encryption failed", "danger")

    def decrypt() -> None:
        algorithm = algo.get()
        message = get_message()
        key_value = key_entry.get()
        mode = mode_box.get() if algorithm in {"AES", "DES"} else None

        msg_valid = validators.validate_modern_message(message, algorithm)
        if not msg_valid:
            error_panel.show(msg_valid.message, msg_valid.suggestion)
            return
        key_valid = validators.validate_modern_key(key_value, algorithm, mode)
        if not key_valid:
            error_panel.show(key_valid.message, key_valid.suggestion)
            return
        mode_valid = validators.validate_modern_mode(mode, algorithm)
        if not mode_valid:
            error_panel.show(mode_valid.message, mode_valid.suggestion)
            return
        if algorithm == "MAC":
            mac_valid = validators.validate_mac_input(message, key_value, mac_entry.get())
            if not mac_valid:
                error_panel.show(mac_valid.message, mac_valid.suggestion)
                return
        if algorithm == "RSA":
            rsa_valid = validators.validate_rsa_input(message)
            if not rsa_valid:
                error_panel.show(rsa_valid.message, rsa_valid.suggestion)
                return

        error_panel.hide()
        try:
            if algorithm == "RSA":
                result = hybrid_decrypt(message, app.private_key)
            elif algorithm == "AES":
                result = modern.aes_decrypt(message, key_value, mode)
            elif algorithm == "DES":
                result = modern.des_decrypt(message, key_value, mode)
            else:
                result = machash.verify_mac(message, key_value, mac_entry.get())
            set_out(result)
            push_history("DEC", str(result))
            app.set_status(f"{algorithm} verification complete", "success")
        except Exception as error:
            error_panel.show(str(error), "Check the payload, key, and selected mode.")
            app.set_status("Modern decryption failed", "danger")

    ttk.Button(action_row, text="Encrypt", style="Primary.TButton", command=encrypt).grid(row=0, column=0, padx=(0, 8))
    ttk.Button(action_row, text="Decrypt / Verify", style="Accent.TButton", command=decrypt).grid(row=0, column=1, padx=(8, 0))

    generate_keys_btn.config(command=regen_keys)
    save_keys_btn.config(command=save_keys_action)
    load_keys_btn.config(command=load_keys)
    choose_btn.config(command=choose_file)
    encrypt_file_btn.config(command=encrypt_file)
    decrypt_file_btn.config(command=decrypt_file)

    update_side_notice()
    algo.bind("<<ComboboxSelected>>", lambda _event: update_side_notice())
    update_key_metadata()


def _copy_output(app, terminal: tk.Text) -> None:
    output = terminal.get("1.0", tk.END).strip()
    if not output:
        app.set_status("No output available to copy", "danger")
        return
    app.root.clipboard_clear()
    app.root.clipboard_append(output)
    app.show_toast("Result copied to clipboard", "success")
    app.set_status("Copied modern output", "success")
