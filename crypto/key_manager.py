"""RSA key management and hybrid encryption helpers."""

from __future__ import annotations

import base64
import json
from pathlib import Path
from tkinter import filedialog

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

APP_DIR = Path(__file__).resolve().parent.parent / ".local_data"
KEY_FILE = APP_DIR / "rsa_keys.json"


def generate_rsa_keys() -> tuple[RSA.RsaKey, RSA.RsaKey]:
    """Generate a new RSA key pair."""
    key = RSA.generate(2048)
    return key.publickey(), key


def hybrid_encrypt(plaintext: str, public_key: RSA.RsaKey) -> str:
    """Encrypt plaintext with an RSA-OAEP wrapped AES session key."""
    aes_key = get_random_bytes(16)
    cipher_aes = AES.new(aes_key, AES.MODE_CBC)
    ciphertext = cipher_aes.encrypt(pad(plaintext.encode("utf-8"), AES.block_size))
    cipher_rsa = PKCS1_OAEP.new(public_key)
    encrypted_key = cipher_rsa.encrypt(aes_key)
    combined = cipher_aes.iv + ciphertext + encrypted_key
    return base64.b64encode(combined).decode("utf-8")


def hybrid_decrypt(encoded_data: str, private_key: RSA.RsaKey) -> str:
    """Decrypt data produced by :func:`hybrid_encrypt`."""
    data = base64.b64decode(encoded_data)
    iv = data[:16]
    encrypted_key = data[-256:]
    ciphertext = data[16:-256]
    cipher_rsa = PKCS1_OAEP.new(private_key)
    aes_key = cipher_rsa.decrypt(encrypted_key)
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)
    decrypted = unpad(cipher_aes.decrypt(ciphertext), AES.block_size)
    return decrypted.decode("utf-8")


def is_secure_keypair(public_key: RSA.RsaKey, private_key: RSA.RsaKey) -> bool:
    """Check whether the public/private key objects have the expected structure."""
    return public_key.has_private() is False and private_key.has_private() is True


def save(public_key: RSA.RsaKey, private_key: RSA.RsaKey) -> None:
    """Persist the active RSA keypair inside local application data."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "pub": (public_key.n, public_key.e),
        "priv": (private_key.n, private_key.e, private_key.d, private_key.p, private_key.q),
    }
    KEY_FILE.write_text(json.dumps(payload), encoding="utf-8")


def load() -> tuple[RSA.RsaKey | None, RSA.RsaKey | None]:
    """Load the persisted RSA keypair if available and valid."""
    if not KEY_FILE.exists():
        return None, None

    try:
        data = json.loads(KEY_FILE.read_text(encoding="utf-8"))
        public_key = RSA.construct(tuple(data["pub"]))
        private_key = RSA.construct(tuple(data["priv"]))
        return public_key, private_key
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return None, None


def get_keys() -> tuple[RSA.RsaKey, RSA.RsaKey]:
    """Load or generate the active RSA keypair."""
    public_key, private_key = load()
    if public_key is None or private_key is None:
        public_key, private_key = generate_rsa_keys()
        save(public_key, private_key)
    return public_key, private_key


def export_keys(public_key: RSA.RsaKey, private_key: RSA.RsaKey) -> None:
    """Export the RSA keypair to a user-selected JSON file."""
    file_path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON Files", "*.json")],
    )
    if not file_path:
        return

    payload = {
        "pub": (public_key.n, public_key.e),
        "priv": (private_key.n, private_key.e, private_key.d, private_key.p, private_key.q),
    }
    Path(file_path).write_text(json.dumps(payload), encoding="utf-8")


def import_keys() -> tuple[RSA.RsaKey | None, RSA.RsaKey | None]:
    """Import an RSA keypair from a JSON file chosen by the user."""
    file_path = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
    if not file_path:
        return None, None

    try:
        data = json.loads(Path(file_path).read_text(encoding="utf-8"))
        public_key = RSA.construct(tuple(data["pub"]))
        private_key = RSA.construct(tuple(data["priv"]))
        return public_key, private_key
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return None, None


def build_encrypted_file_payload(file_path: str, file_bytes: bytes) -> str:
    """Create a structured file payload with persistent metadata."""
    path = Path(file_path)
    payload = {
        "version": 1,
        "type": "rsa_hybrid_file",
        "original_name": path.stem,
        "original_extension": path.suffix,
        "data": base64.b64encode(file_bytes).decode("utf-8"),
    }
    return json.dumps(payload)


def parse_encrypted_file_payload(payload: str) -> tuple[bytes, str, str]:
    """Parse file metadata from a decrypted payload.

    Supports both the new JSON payload format and the legacy base64-only format.
    """
    try:
        decoded_payload = json.loads(payload)
    except json.JSONDecodeError:
        return base64.b64decode(payload), "", ""

    data = base64.b64decode(decoded_payload["data"])
    original_name = str(decoded_payload.get("original_name", ""))
    original_extension = str(decoded_payload.get("original_extension", ""))
    return data, original_name, original_extension

