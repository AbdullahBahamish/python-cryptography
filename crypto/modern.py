"""Modern symmetric cryptography helpers."""

from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from Crypto.Cipher import AES, DES
from Crypto.Random import get_random_bytes
from Crypto.Util import Counter
from Crypto.Util.Padding import pad, unpad


def b64e(data: bytes) -> str:
    return base64.b64encode(data).decode()


def b64d(data: str) -> bytes:
    return base64.b64decode(data)


def ensure_bytes(value: str | bytes) -> bytes:
    return value.encode() if isinstance(value, str) else value


def derive_key(secret: str | bytes, salt: bytes, length: int) -> bytes:
    """Derive a symmetric key from a password using PBKDF2-HMAC-SHA256."""
    return hashlib.pbkdf2_hmac("sha256", ensure_bytes(secret), salt, 200000, dklen=length)


def fernet_key() -> bytes:
    return Fernet.generate_key()


def fernet_encrypt(message: str, key: bytes) -> str:
    return Fernet(key).encrypt(message.encode()).decode()


def fernet_decrypt(token: str, key: bytes) -> str:
    try:
        return Fernet(key).decrypt(token.encode()).decode()
    except InvalidToken:
        return "INVALID"


def aes_encrypt(message: str, key: str, mode: str) -> str:
    salt = get_random_bytes(16)
    derived_key = derive_key(key, salt, 32)
    plaintext = message.encode()

    if mode == "ECB":
        cipher = AES.new(derived_key, AES.MODE_ECB)
        return b64e(salt + cipher.encrypt(pad(plaintext, 16)))
    if mode == "CBC":
        cipher = AES.new(derived_key, AES.MODE_CBC)
        return b64e(salt + cipher.iv + cipher.encrypt(pad(plaintext, 16)))
    if mode == "CFB":
        cipher = AES.new(derived_key, AES.MODE_CFB)
        return b64e(salt + cipher.iv + cipher.encrypt(plaintext))
    if mode == "OFB":
        cipher = AES.new(derived_key, AES.MODE_OFB)
        return b64e(salt + cipher.iv + cipher.encrypt(plaintext))
    if mode == "CTR":
        nonce = get_random_bytes(8)
        counter = Counter.new(64, prefix=nonce)
        cipher = AES.new(derived_key, AES.MODE_CTR, counter=counter)
        return b64e(salt + nonce + cipher.encrypt(plaintext))
    raise ValueError("Unsupported AES mode")


def aes_decrypt(ciphertext: str, key: str, mode: str) -> str:
    raw = b64d(ciphertext)
    salt, payload = raw[:16], raw[16:]
    derived_key = derive_key(key, salt, 32)

    if mode == "ECB":
        return unpad(AES.new(derived_key, AES.MODE_ECB).decrypt(payload), 16).decode()
    if mode == "CBC":
        iv, data = payload[:16], payload[16:]
        return unpad(AES.new(derived_key, AES.MODE_CBC, iv=iv).decrypt(data), 16).decode()
    if mode == "CFB":
        iv, data = payload[:16], payload[16:]
        return AES.new(derived_key, AES.MODE_CFB, iv=iv).decrypt(data).decode()
    if mode == "OFB":
        iv, data = payload[:16], payload[16:]
        return AES.new(derived_key, AES.MODE_OFB, iv=iv).decrypt(data).decode()
    if mode == "CTR":
        nonce, data = payload[:8], payload[8:]
        counter = Counter.new(64, prefix=nonce)
        return AES.new(derived_key, AES.MODE_CTR, counter=counter).decrypt(data).decode()
    raise ValueError("Unsupported AES mode")


def des_encrypt(message: str, key: str, mode: str) -> str:
    salt = get_random_bytes(16)
    derived_key = derive_key(key, salt, 8)
    plaintext = message.encode()

    if mode == "ECB":
        cipher = DES.new(derived_key, DES.MODE_ECB)
        return b64e(salt + cipher.encrypt(pad(plaintext, 8)))
    if mode == "CBC":
        cipher = DES.new(derived_key, DES.MODE_CBC)
        return b64e(salt + cipher.iv + cipher.encrypt(pad(plaintext, 8)))
    if mode == "CFB":
        cipher = DES.new(derived_key, DES.MODE_CFB)
        return b64e(salt + cipher.iv + cipher.encrypt(plaintext))
    if mode == "OFB":
        cipher = DES.new(derived_key, DES.MODE_OFB)
        return b64e(salt + cipher.iv + cipher.encrypt(plaintext))
    if mode == "CTR":
        nonce = get_random_bytes(4)
        initial_value = nonce + b"\x00\x00\x00\x00"
        cipher = DES.new(derived_key, DES.MODE_CTR, nonce=b"", initial_value=initial_value)
        return b64e(salt + nonce + cipher.encrypt(plaintext))
    raise ValueError("Unsupported DES mode")


def des_decrypt(ciphertext: str, key: str, mode: str) -> str:
    raw = b64d(ciphertext)
    salt, payload = raw[:16], raw[16:]
    derived_key = derive_key(key, salt, 8)

    if mode == "ECB":
        return unpad(DES.new(derived_key, DES.MODE_ECB).decrypt(payload), 8).decode()
    if mode == "CBC":
        iv, data = payload[:8], payload[8:]
        return unpad(DES.new(derived_key, DES.MODE_CBC, iv=iv).decrypt(data), 8).decode()
    if mode == "CFB":
        iv, data = payload[:8], payload[8:]
        return DES.new(derived_key, DES.MODE_CFB, iv=iv).decrypt(data).decode()
    if mode == "OFB":
        iv, data = payload[:8], payload[8:]
        return DES.new(derived_key, DES.MODE_OFB, iv=iv).decrypt(data).decode()
    if mode == "CTR":
        nonce, data = payload[:4], payload[4:]
        initial_value = nonce + b"\x00\x00\x00\x00"
        cipher = DES.new(derived_key, DES.MODE_CTR, nonce=b"", initial_value=initial_value)
        return cipher.decrypt(data).decode("utf-8")
    raise ValueError("Unsupported DES mode")

