import json
import os
from rsa import generate_keys
from tkinter import filedialog

# =========================================================
# INTERNAL STORAGE (AUTO)
# =========================================================

KEY_FILE = "rsa_keys.json"


def save(pub, priv):
    with open(KEY_FILE, "w") as f:
        json.dump({"pub": pub, "priv": priv}, f)


def load():
    if not os.path.exists(KEY_FILE):
        return None, None

    with open(KEY_FILE, "r") as f:
        data = json.load(f)

    return tuple(data["pub"]), tuple(data["priv"])


def get_keys():
    pub, priv = load()
    if pub is None:
        pub, priv = generate_keys()
        save(pub, priv)
    return pub, priv


# =========================================================
# USER-CONTROLLED STORAGE (EXPORT / IMPORT)
# =========================================================

def export_keys(pub, priv):
    file_path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON Files", "*.json")]
    )

    if not file_path:
        return

    with open(file_path, "w") as f:
        json.dump({"pub": pub, "priv": priv}, f)


def import_keys():
    file_path = filedialog.askopenfilename(
        filetypes=[("JSON Files", "*.json")]
    )

    if not file_path:
        return None, None

    with open(file_path, "r") as f:
        data = json.load(f)

    return tuple(data["pub"]), tuple(data["priv"])