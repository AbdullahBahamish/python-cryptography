"""Input validation helpers for the cryptography system."""

from __future__ import annotations

import base64
import binascii
import os
import re


class ValidationResult:
    """Encapsulate validation results with UI-friendly messages."""

    def __init__(self, is_valid: bool = True, message: str = "", field: str = "", suggestion: str = ""):
        self.is_valid = is_valid
        self.message = message
        self.field = field
        self.suggestion = suggestion

    def __bool__(self) -> bool:
        return self.is_valid

    def __str__(self) -> str:
        if self.is_valid:
            return "Valid"
        parts = [f"❌ {self.message}"]
        if self.field:
            parts.append(f"   Field: {self.field}")
        if self.suggestion:
            parts.append(f"   💡 {self.suggestion}")
        return "\n".join(parts)


def validate_username(username: str) -> ValidationResult:
    if not username or not username.strip():
        return ValidationResult(
            False,
            "Username is required and cannot be empty.",
            "Username",
            "Enter a username with 3-20 characters (letters, numbers, underscores).",
        )

    username = username.strip()
    if len(username) < 3:
        return ValidationResult(
            False,
            f"Username too short ({len(username)} chars). Minimum is 3 characters.",
            "Username",
            "Use at least 3 characters. Example: 'john_doe'",
        )
    if len(username) > 20:
        return ValidationResult(
            False,
            f"Username too long ({len(username)} chars). Maximum is 20 characters.",
            "Username",
            "Use at most 20 characters.",
        )
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        invalid_chars = re.findall(r"[^a-zA-Z0-9_]", username)
        return ValidationResult(
            False,
            f"Username contains invalid characters: {set(invalid_chars)}",
            "Username",
            "Only letters, numbers, and underscores are allowed.",
        )
    return ValidationResult(True)


def validate_password_for_login(password: str) -> ValidationResult:
    if not password:
        return ValidationResult(False, "Password is required.", "Password", "Enter your password.")
    return ValidationResult(True)


def validate_password_for_register(password: str) -> ValidationResult:
    if not password:
        return ValidationResult(
            False,
            "Password is required.",
            "Password",
            "Enter a password with at least 8 characters.",
        )
    if len(password) < 8:
        return ValidationResult(
            False,
            f"Password too short ({len(password)} chars). Minimum is 8 characters.",
            "Password",
            "Use at least 8 characters. Example: 'MyP@ssw0rd'",
        )
    if len(password) > 64:
        return ValidationResult(
            False,
            f"Password too long ({len(password)} chars). Maximum is 64 characters.",
            "Password",
            "Use at most 64 characters.",
        )

    checks = {
        "uppercase letter (A-Z)": any(char.isupper() for char in password),
        "lowercase letter (a-z)": any(char.islower() for char in password),
        "digit (0-9)": any(char.isdigit() for char in password),
        "special character (@#$%^&*!)": any(char in "@#$%^&*!" for char in password),
    }
    missing = [description for description, passed in checks.items() if not passed]
    if missing:
        return ValidationResult(
            False,
            f"Password missing required elements: {', '.join(missing)}.",
            "Password",
            f"Add: {', '.join(missing)}. Example: 'MyP@ssw0rd123'",
        )
    return ValidationResult(True)


def validate_password_match(password: str, confirm: str) -> ValidationResult:
    if password != confirm:
        return ValidationResult(
            False,
            "Passwords do not match.",
            "Confirm Password",
            "Re-enter the exact same password in both fields.",
        )
    return ValidationResult(True)


def validate_classical_message(message: str, algo: str) -> ValidationResult:
    if not message or not message.strip():
        return ValidationResult(
            False,
            "Message is required and cannot be empty.",
            "Message",
            "Enter text to encrypt/decrypt.",
        )
    if algo == "Vernam" and not all(ord(char) < 256 for char in message):
        return ValidationResult(
            False,
            "Vernam cipher message contains non-ASCII characters.",
            "Message",
            "Use only standard ASCII characters (0-255).",
        )
    return ValidationResult(True)


def validate_classical_key(key: str, algo: str) -> ValidationResult:
    if not key or not key.strip():
        return ValidationResult(False, f"Key is required for {algo} cipher.", "Key", get_key_hint(algo))

    key = key.strip()
    if algo == "Caesar":
        try:
            shift = int(key)
        except ValueError:
            return ValidationResult(
                False,
                f"Caesar key must be a number (integer), not '{key}'.",
                "Key",
                "Enter a whole number like 3, 13, or 25.",
            )
        if shift < 0 or shift > 25:
            return ValidationResult(
                False,
                f"Caesar shift key must be between 0 and 25. You entered: {shift}",
                "Key",
                "Enter an integer from 0 to 25. Example: 3 shifts letters forward by 3 positions.",
            )

    elif algo == "Mono":
        normalized_key = key.lower().replace(" ", "")
        if len(normalized_key) != 26:
            return ValidationResult(
                False,
                f"Monoalphabetic key must be exactly 26 unique letters. You provided {len(normalized_key)} characters.",
                "Key",
                "Enter a 26-letter permutation of the alphabet with no repeats. Example: 'zyxwvutsrqponmlkjihgfedcba'",
            )
        if not normalized_key.isalpha():
            invalid = [char for char in normalized_key if not char.isalpha()]
            return ValidationResult(
                False,
                f"Monoalphabetic key contains non-letters: {set(invalid)}. Only a-z allowed.",
                "Key",
                "Remove numbers/symbols. Use only letters a-z.",
            )
        if len(set(normalized_key)) != 26:
            duplicates = [char for char in set(normalized_key) if normalized_key.count(char) > 1]
            return ValidationResult(
                False,
                f"Monoalphabetic key has duplicate letters: {set(duplicates)}. Each letter must appear exactly once.",
                "Key",
                "Ensure all 26 letters are unique with no repetitions.",
            )

    elif algo == "Vigenere":
        normalized_key = key.lower().replace(" ", "")
        if not normalized_key:
            return ValidationResult(False, "Vigenère key cannot be empty.", "Key", "Enter a keyword like 'SECRET' or 'KEYWORD'.")
        if not normalized_key.isalpha():
            invalid = [char for char in normalized_key if not char.isalpha()]
            return ValidationResult(
                False,
                f"Vigenère key contains invalid characters: {set(invalid)}. Only letters a-z allowed.",
                "Key",
                "Remove numbers and symbols. Use only letters.",
            )

    elif algo == "Playfair":
        normalized_key = key.upper().replace(" ", "")
        if not normalized_key:
            return ValidationResult(False, "Playfair key cannot be empty.", "Key", "Enter a keyword like 'MONARCHY' or 'KEYWORD'.")
        if not normalized_key.isalpha():
            invalid = [char for char in normalized_key if not char.isalpha()]
            return ValidationResult(
                False,
                f"Playfair key contains invalid characters: {set(invalid)}. Only letters a-z allowed.",
                "Key",
                "Remove numbers and symbols. Use only letters.",
            )

    elif algo == "Vernam" and len(key) != len(key.strip()):
        return ValidationResult(
            False,
            "Vernam key contains whitespace characters.",
            "Key",
            "Key must match message length exactly with no spaces.",
        )

    return ValidationResult(True)


def validate_vernam_pair(message: str, key: str) -> ValidationResult:
    if len(message) != len(key):
        return ValidationResult(
            False,
            f"Vernam cipher requires key length to equal message length. Message: {len(message)} chars, Key: {len(key)} chars.",
            "Key",
            f"Use a key of exactly {len(message)} characters, or adjust your message to {len(key)} characters.",
        )
    return ValidationResult(True)


def get_key_hint(algo: str) -> str:
    hints = {
        "Caesar": "Enter a shift number (0-25). Example: 3",
        "Mono": "Enter a 26-letter permutation. Example: 'zyxwvutsrqponmlkjihgfedcba'",
        "Vigenere": "Enter a keyword. Example: 'KEYWORD'",
        "Playfair": "Enter a keyword. Example: 'MONARCHY'",
        "Vernam": "Enter a random key same length as message.",
    }
    return hints.get(algo, "Enter the required key.")


def validate_modern_message(message: str, algo: str) -> ValidationResult:
    if not message and algo != "MAC":
        return ValidationResult(False, "Message is required.", "Message", "Enter text to encrypt/decrypt.")
    if algo == "MAC" and (not message or not message.strip()):
        return ValidationResult(
            False,
            "Message is required for MAC generation.",
            "Message",
            "Enter the message to generate a MAC for.",
        )
    return ValidationResult(True)


def validate_modern_key(key: str, algo: str, mode: str | None = None) -> ValidationResult:
    del mode
    if not key:
        return ValidationResult(False, f"Key is required for {algo}.", "Key", get_modern_key_hint(algo))
    if algo in {"AES", "DES", "MAC"} and len(key) < 4:
        return ValidationResult(
            False,
            f"{algo} key too short ({len(key)} chars). Minimum 4 characters.",
            "Key",
            "Use at least 8+ characters for better security." if algo != "MAC" else "Use a longer key for better HMAC security.",
        )
    return ValidationResult(True)


def validate_modern_mode(mode: str | None, algo: str) -> ValidationResult:
    if algo in {"AES", "DES"}:
        if not mode:
            return ValidationResult(False, f"Mode is required for {algo}.", "Mode", "Select a mode: ECB, CBC, CFB, OFB, or CTR.")
        valid_modes = ["ECB", "CBC", "CFB", "OFB", "CTR"]
        if mode not in valid_modes:
            return ValidationResult(
                False,
                f"Invalid mode '{mode}' for {algo}.",
                "Mode",
                f"Choose from: {', '.join(valid_modes)}.",
            )
    return ValidationResult(True)


def validate_mac_input(message: str, key: str, received_mac: str) -> ValidationResult:
    del message, key
    if not received_mac or not received_mac.strip():
        return ValidationResult(
            False,
            "MAC value is required for verification.",
            "MAC",
            "Enter the MAC to verify against, or generate one first.",
        )
    if len(received_mac) != 64:
        return ValidationResult(
            False,
            f"MAC appears invalid (length {len(received_mac)}, expected 64 hex chars).",
            "MAC",
            "Enter a valid SHA-256 HMAC (64 hexadecimal characters).",
        )
    if not all(char in "0123456789abcdefABCDEF" for char in received_mac):
        return ValidationResult(False, "MAC contains invalid characters (must be hex).", "MAC", "Use only 0-9 and a-f.")
    return ValidationResult(True)


def validate_rsa_input(encoded_data: str) -> ValidationResult:
    if not encoded_data or not encoded_data.strip():
        return ValidationResult(False, "Encrypted data is required.", "Message", "Enter base64-encoded encrypted data.")
    try:
        decoded = base64.b64decode(encoded_data)
    except (ValueError, TypeError, binascii.Error):
        return ValidationResult(
            False,
            "Invalid base64 encoding in encrypted data.",
            "Message",
            "Ensure the data is properly base64-encoded.",
        )
    if len(decoded) < 272:
        return ValidationResult(
            False,
            f"Encrypted data too short ({len(decoded)} bytes). Minimum 272 bytes.",
            "Message",
            "Enter valid hybrid-encrypted data.",
        )
    return ValidationResult(True)


def get_modern_key_hint(algo: str) -> str:
    hints = {
        "AES": "Enter any password/key (min 4 chars). Gets securely stretched via PBKDF2.",
        "DES": "Enter any password/key (min 4 chars). Gets securely stretched via PBKDF2.",
        "RSA": "RSA uses loaded keys—no manual key entry needed.",
        "MAC": "Enter a secret key for HMAC generation.",
    }
    return hints.get(algo, "Enter the required key.")


def validate_file_path(path: str, must_exist: bool = True) -> ValidationResult:
    if not path:
        return ValidationResult(False, "No file selected.", "File", "Click 'Choose File' to select a file.")
    if must_exist and not os.path.exists(path):
        return ValidationResult(False, f"File not found: {path}", "File", "Select an existing file.")
    return ValidationResult(True)


def validate_encrypted_file(path: str) -> ValidationResult:
    if not path.endswith(".enc"):
        return ValidationResult(
            False,
            f"File must have .enc extension, got: {path}",
            "File",
            "Select a file with .enc extension or encrypt a file first.",
        )
    return ValidationResult(True)


def validate_all(results: list[ValidationResult]) -> ValidationResult:
    for result in results:
        if not result.is_valid:
            return result
    return ValidationResult(True)

