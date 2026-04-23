import tkinter as tk
from tkinter import ttk, messagebox
from unittest import result
import classical
from rsa import encryptrsa, decryptrsa, generate_keys
from key_manager import get_keys, save, import_keys, export_keys
import modern
import machash
import log
import time


# ---------------- ANIMATION ----------------
def fade_in_window(window, steps=12, delay=20):
    try:
        window.attributes("-alpha", 0.0)
        for i in range(steps):
            alpha = (i + 1) / steps
            window.attributes("-alpha", alpha)
            window.update()
            time.sleep(delay / 1000)
    except:
        pass


# ---------------- STYLE ----------------
def styled_label(win, text, size=12):
    return tk.Label(
        win,
        text=text,
        font=('Arial', size),
        bg="#1b1b1b",
        fg="#7A5AF8",
        anchor="center"
    )


# ================= GUI =================
class GUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("900x900")
        self.root.title("Cryptography System")
        self.root.resizable(False, False)
        self.root.configure(bg="#278ba9")

        self._setup_style()

        self.show_login_screen()
        fade_in_window(self.root)

        self.root.mainloop()

    # ---------------- THEME ----------------
    def _setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background="#1b1b1b")
        style.configure("TLabel", background="#1b1b1b", foreground="blue", font=("Segoe UI", 14))
        style.configure("TEntry", font=("Segoe UI", 14))
        style.configure("TButton",
                        font=("Segoe UI", 14),
                        padding=8,
                        background="#333",
                        foreground="#7A5AF8")
        style.configure("TCombobox",
                        font=("Segoe UI", 14),
                        padding=5)

    # ---------------- CORE ----------------
    def _clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _set_output(self, widget, text):
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, str(text))

    # ---------------- LOGIN ----------------
    def show_login_screen(self):
        self._clear()

        frame = ttk.Frame(self.root, padding=100)
        frame.pack(expand=True)

        styled_label(frame, "Welcome to Cryptography App", size=18).pack(pady=20)

        ttk.Button(frame, text="Sign In", width=20, command=self.show_signin).pack(pady=20)
        ttk.Button(frame, text="Register", width=20, command=self.show_register).pack(pady=20)

    def show_signin(self):
        self._clear()

        frame = ttk.Frame(self.root, padding=100)
        frame.pack(expand=True)

        styled_label(frame, "Sign In", size=18).pack(pady=20)

        styled_label(frame, "Username").pack(pady=10)
        username_entry = ttk.Entry(frame, width=30, justify="center")
        username_entry.pack(pady=5)

        styled_label(frame, "Password").pack(pady=10)
        password_entry = ttk.Entry(frame, width=30, show="*", justify="center")
        password_entry.pack(pady=5)

        self.output = ttk.Label(frame, text="", foreground="red")
        self.output.pack(pady=10)

        def login_action():
            user_val = username_entry.get().strip()
            pass_val = password_entry.get().strip()

            if not user_val or not pass_val:
                self.output.config(text="Enter username and password")
                return

            result = log.login(user_val, pass_val)

            if result == "Login successful":
                self._clear()
                self.show_home_screen()
            else:
                self.output.config(text=result)

        ttk.Button(frame, text="Login", command=login_action).pack(pady=10)
        ttk.Button(frame, text="Register", command=self.show_register).pack(pady=10)
        ttk.Button(frame, text="Back", command=self.show_login_screen).pack(pady=10)
    
    def show_register(self):
        self._clear()

        frame = ttk.Frame(self.root, padding=100)
        frame.pack(expand=True)

        styled_label(frame, "Register", size=18).pack(pady=20)

        styled_label(frame, "Username").pack(pady=10)
        username_entry = ttk.Entry(frame, width=30, justify="center")
        username_entry.pack(pady=5)

        styled_label(frame, "Password").pack(pady=10)
        password_entry = ttk.Entry(frame, width=30, show="*", justify="center")
        password_entry.pack(pady=5)

        styled_label(frame, "Confirm Password").pack(pady=10)
        confirm_entry = ttk.Entry(frame, width=30, show="*", justify="center")
        confirm_entry.pack(pady=5)

        self.output = ttk.Label(frame, text="", foreground="red")
        self.output.pack(pady=10)

        def register_action():
            user_val = username_entry.get().strip()
            pass_val = password_entry.get().strip()
            confirm_val = confirm_entry.get().strip()

            if not user_val or not pass_val or not confirm_val:
                self.output.config(text="All fields required")
                return

            if pass_val != confirm_val:
                self.output.config(text="Passwords do not match")
                return

            success, message = log.register(user_val, pass_val)

            if success:
                self.output.config(text=message, foreground="green")
            else:
                self.output.config(text=message, foreground="red")

        
        ttk.Button(frame, text="Register", command=register_action).pack(pady=20)
        ttk.Button(frame, text="Login", command=self.show_signin).pack(pady=20)
        ttk.Button(frame, text="Back", command=self.show_login_screen).pack(pady=20)

    # ---------------- HOME ----------------
    def show_home_screen(self):
        self._clear()
        frame = ttk.Frame(self.root, padding=100)
        frame.pack(expand=True)

        styled_label(frame, "Choose Cryptography Category", size=18).pack(pady=20)

        ttk.Button(frame, text="Classical Cryptography", width=30, command=self.Classical_Window).pack(pady=15)
        ttk.Button(frame, text="Modern Cryptography", width=30, command=self.show_modern_ui).pack(pady=15)

        ttk.Button(frame, text="Logout", command=self.show_login_screen).pack(pady=20)

    def Classical_Window(self):
        self._clear()

        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True, fill="both")

        styled_label(frame, "Classical Cryptography", 20).pack(pady=15)

        card = ttk.Frame(frame, padding=20, style="Card.TFrame")
        card.pack()

        algo = ttk.Combobox(
            card,
            width=77,
            values=["Caesar", "Mono", "Vigenere", "Playfair", "Vernam"]
        )
        algo.current(0)
        algo.pack(pady=10)

        msg = ttk.Entry(frame, width=80, justify="center")
        key = ttk.Entry(frame, width=80, justify="center")

        styled_label(frame, "Message").pack()
        msg.pack(pady=5)

        styled_label(frame, "Key").pack()
        key.pack(pady=5)

        output = tk.Text(frame, width=71, height=6)
        output.pack(pady=10)

        # explain = tk.Label(frame, wraplength=600, fg="#444", justify="left")
        # explain.pack(pady=10)

        def set_out(t):
            output.delete("1.0", tk.END)
            output.insert(tk.END, t)

        # Explanation Box (Styled)
        explain_frame = tk.Frame(card, bg="#2b2b2b", bd=1, relief="flat")
        explain_frame.pack(pady=10, fill="x")
        
        explain = tk.Label(
            explain_frame,
            wraplength=650,          # wider text flow
            justify="left",
            bg="#2b2b2b",
            fg="#e0e0e0",
            font=("Segoe UI", 13, "bold"),  # ↑ size + weight
            padx=15,
            pady=15
        )
        explain.pack(fill="x")

        # Explanation System
        def explain_text(a, mode):
            data = {
                "Caesar": (
                    "Shift cipher (k ∈ 0–25).\n"
                    "C=(P+k) mod26 | P=(C−k) mod26\n"
                    "Weak: brute-force, frequency preserved"
                ),

                "Mono": (
                    "Fixed substitution (26-letter permutation).\n"
                    "Key: unique alphabet, no repeats\n"
                    "Weak: frequency analysis"
                ),

                "Vigenere": (
                    "Polyalphabetic (repeating key).\n"
                    "Key: alphabetic\n"
                    "Weak: Kasiski / IC attacks"
                ),

                "Playfair": (
                    "Digraph cipher (5×5 matrix, I/J merged).\n"
                    "Rules: row→right, col→down, box→swap\n"
                    "Weak: digraph statistics"
                ),

                "Vernam": (
                    "XOR with key (OTP).\n"
                    "Key: same length, random, single-use\n"
                    "Secure iff conditions hold"
                )
            }
            explain.config(text=data.get(a, ""))

        # Bind explanation to selection change
        algo.bind("<<ComboboxSelected>>", lambda e: explain_text(algo.get(), "info"))
        # Initial explanation
        explain_text(algo.get(), "info")

        # Operations
        def encrypt():
            a, m, k = algo.get(), msg.get(), key.get()
            try:
                if a == "Caesar":
                    r = classical.Caesar_En(m, int(k))
                elif a == "Mono":
                    r = classical.Mono_Enc(m, k)
                elif a == "Vigenere":
                    r = classical.Vigener_Enc(m, k)
                elif a == "Playfair":
                    r = classical.playfairencrypt(m, k)
                elif a == "Vernam":
                    if len(m) != len(k):
                        raise ValueError("Key length must match message length")
                    r = classical.vernam_encrypt(m, k)

                set_out(r)
                explain_text(a, "enc")

            except Exception as e:
                set_out(str(e))

        def decrypt():
            a, m, k = algo.get(), msg.get(), key.get()
            try:
                if a == "Caesar":
                    r = classical.Caesar_Dec(m, int(k))
                elif a == "Mono":
                    r = classical.Mono_Dec(m, k)
                elif a == "Vigenere":
                    r = classical.Vigener_Dec(m, k)
                elif a == "Playfair":
                    r = classical.playfairdecrypt(m, k)
                elif a == "Vernam":
                    if len(m) != len(k):
                        raise ValueError("Key length must match message length")
                    r = classical.vernam_decrypt(m, k)

                set_out(r)
                explain_text(a, "dec")

            except Exception as e:
                set_out(str(e))

        def crack():
            a, m = algo.get(), msg.get()
            try:
                if a == "Caesar":
                    r = classical.Caesar_Crack(m)
                elif a == "Mono":
                    r = classical.Mono_Crack(m)
                elif a == "Vigenere":
                    r = classical.Vigener_Crack(m)
                elif a == "Playfair":
                    r = classical.playfaircrack(m)
                elif a == "Vernam":
                    r = "Unbreakable under true one-time pad conditions"

                set_out(r)
                explain_text(a, "crack")

            except Exception as e:
                set_out(str(e))

        # Buttons
        btn = ttk.Frame(frame)
        btn.pack(pady=10)

        ttk.Button(btn, text="Encrypt", command=encrypt).grid(row=0, column=0, padx=10)
        ttk.Button(btn, text="Decrypt", command=decrypt).grid(row=0, column=1, padx=10)
        ttk.Button(btn, text="Crack", command=crack).grid(row=0, column=2, padx=10)

        ttk.Button(frame, text="Back", command=self.show_home_screen).pack(pady=10)


    # ---------------- MODERN ----------------
    def show_modern_ui(self):
        self._clear()
        
        # Initialize RSA keys if not already done
        if not hasattr(self, 'public_key') or not hasattr(self, 'private_key'):
            self.public_key, self.private_key = get_keys()

        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True, fill="both")

        styled_label(frame, "Modern Cryptography", 20).pack(pady=15)

        card = ttk.Frame(frame, padding=20, style="Card.TFrame")
        card.pack()

        algo = ttk.Combobox(
            card,
            width=77,
            values=["RSA", "DES", "AES", "MAC"],
            state="readonly"
        )
        algo.current(0)
        algo.pack(pady=10)

        explain_frame = tk.Frame(card, bg="#2b2b2b", bd=1, relief="flat")
        explain_frame.pack(pady=10, fill="x")

        explain = tk.Label(
            explain_frame,
            wraplength=650,
            justify="center",
            bg="#2b2b2b",  
            fg="#e0e0e0",
            font=("Segoe UI", 13, "bold"),
            padx=15,
            pady=15
        )
        explain.pack(fill="x")

        styled_label(frame, "Message").pack()
        msg = ttk.Entry(frame, width=80, justify="center")
        msg.pack(pady=5)

        styled_label(frame, "Key").pack()
        key = ttk.Entry(frame, width=80, justify="center")
        key.pack(pady=5)

        mode_label = styled_label(frame, "Mode")
        mode_box = ttk.Combobox(frame, width=77, state="readonly")
        
        output = tk.Text(frame, width=71, height=6)
        
        btn_frame = ttk.Frame(frame)
        encrypt_btn = ttk.Button(btn_frame, text="Encrypt")
        decrypt_btn = ttk.Button(btn_frame, text="Decrypt")
        
        rsa_row = ttk.Frame(frame)
        
        back_btn = ttk.Button(frame, text="Back", command=self.show_home_screen)

        def set_out(t):
            output.delete("1.0", tk.END)
            output.insert(tk.END, str(t))

        def encrypt():
            try:
                a = algo.get()
                if a == "RSA":
                    r = " ".join(map(str,
                        encryptrsa(msg.get(), self.public_key)))
                elif a == "AES":
                    r = modern.aes_encrypt(msg.get(), key.get(), mode_box.get())
                elif a == "DES":
                    r = modern.des_encrypt(msg.get(), key.get(), mode_box.get())
                elif a == "MAC":
                    r = machash.generate_mac(msg.get(), key.get())
                set_out(r)
            except Exception as e:
                set_out(f"Error: {e}")

        def decrypt():
            try:
                a = algo.get()
                if a == "RSA":
                    r = decryptrsa(msg.get(), self.private_key)
                elif a == "AES":
                    r = modern.aes_decrypt(msg.get(), key.get(), mode_box.get())
                elif a == "DES":
                    r = modern.des_decrypt(msg.get(), key.get(), mode_box.get())
                elif a == "MAC":
                    r = machash.verify_mac(msg.get(), key.get())
                set_out(r)
            except Exception as e:
                set_out(f"Error: {e}")

        # Assign commands
        encrypt_btn.config(command=encrypt)
        decrypt_btn.config(command=decrypt)

        # ===== KEY CONTROL METHODS =====
        def regen_keys():
            self.public_key, self.private_key = generate_keys()
            save(self.public_key, self.private_key)
            messagebox.showinfo("Keys", "New RSA keys generated and saved")

        def load_keys():
            pub, priv = import_keys()
            if pub and priv:
                self.public_key = pub
                self.private_key = priv
                messagebox.showinfo("Keys", "Keys loaded successfully")
            else:
                messagebox.showerror("Error", "No keys selected or invalid file")

        def update_mode_visibility():
            mode_label.pack_forget()
            mode_box.pack_forget()
            
            # Show only for AES/DES
            if algo.get() in ["AES", "DES"]:
                if algo.get() == "AES":
                    mode_box.config(values=["ECB", "CBC", "CFB", "OFB", "CTR"])
                    mode_box.current(1)
                elif algo.get() == "DES":
                    mode_box.config(values=["ECB", "CBC", "CFB", "OFB", "CTR"])
                    mode_box.current(1)
                mode_label.pack(pady=(10, 0))
                mode_box.pack(pady=5)

        def update_rsa_controls():
            for w in rsa_row.winfo_children():
                w.destroy()

            if algo.get() == "RSA":
                ttk.Button(rsa_row, text="Generate Keys",
                        command=regen_keys).grid(row=0, column=0, padx=5)
                ttk.Button(rsa_row, text="Save Keys",
                        command=lambda: export_keys(
                            self.public_key, self.private_key)
                        ).grid(row=0, column=1, padx=5)
                ttk.Button(rsa_row, text="Load Keys",
                        command=load_keys).grid(row=0, column=2, padx=5)
                rsa_row.pack(pady=5)
            else:
                rsa_row.pack_forget()

        def update_explain():
            data = {
                "RSA": "RSA: asymmetric encryption using public/private key pairs.\nKeys are loaded automatically. Use Save/Load for portability.",
                "AES": "AES: symmetric block cipher (128-bit). Mode affects security properties.\nCBC/CTR/GCM recommended.",
                "DES": "DES: legacy cipher (56-bit). Educational use only.\nConsider using AES for real applications.",
                "MAC": "MAC: Message Authentication Code. Ensures integrity + authenticity."
            }
            explain.config(text=data.get(algo.get(), ""))

        def refresh_layout():
            # Forget all dynamic widgets
            mode_label.pack_forget()
            mode_box.pack_forget()
            output.pack_forget()
            btn_frame.pack_forget()
            rsa_row.pack_forget()
            back_btn.pack_forget()
            

            if algo.get() in ["AES", "DES"]:
                mode_label.pack(pady=(10, 0))
                mode_box.pack(pady=5)
            
            output.pack(pady=10)
            
            btn_frame.pack(pady=10)
            
            if algo.get() == "RSA":
                rsa_row.pack(pady=5)
            
            back_btn.pack(pady=10)

        encrypt_btn.grid(row=0, column=0, padx=10)
        decrypt_btn.grid(row=0, column=1, padx=10)

        def on_change(e):
            update_explain()
            update_mode_visibility()
            update_rsa_controls()
            refresh_layout()

        algo.bind("<<ComboboxSelected>>", on_change)

        update_explain()
        update_mode_visibility()
        update_rsa_controls()
        refresh_layout()

GUI()