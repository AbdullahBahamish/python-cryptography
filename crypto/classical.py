"""Classical cipher helpers used by the Tkinter UI."""

from __future__ import annotations

import string
from collections import Counter

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
COMMON_PLAYFAIR_KEYS = [
    "KEY",
    "SECRET",
    "PASSWORD",
    "COMPUTER",
    "SECURITY",
    "CIPHER",
    "CRYPTO",
    "ENCRYPT",
    "DECRYPT",
    "MESSAGE",
    "NETWORK",
    "SYSTEM",
    "CODING",
    "PROGRAM",
]


def Caesar_En(plaintext: str, key: int) -> str:
    """Encrypt plaintext with the Caesar cipher."""
    ciphertext = ""
    for char in plaintext.lower():
        if char.isalpha():
            offset = ord(char) - 97
            ciphertext += chr(97 + ((offset + key) % 26))
        else:
            ciphertext += char
    return ciphertext


def Caesar_Dec(ciphertext: str, key: int) -> str:
    """Decrypt Caesar ciphertext."""
    plaintext = ""
    for char in ciphertext.lower():
        if char.isalpha():
            offset = ord(char) - 97
            plaintext += chr(97 + ((offset - key) % 26))
        else:
            plaintext += char
    return plaintext


def Caesar_Crack(ciphertext: str) -> str:
    """Brute-force all Caesar keys."""
    results = []
    for key in range(1, 26):
        results.append(f"Key {key:2d}: {Caesar_Dec(ciphertext, key)}")
    return "\n".join(results)


def Mono_Enc(message: str, key: str) -> str:
    """Encrypt using monoalphabetic substitution."""
    ciphertext = ""
    for char in message.lower():
        if char in ALPHABET:
            ciphertext += key[ALPHABET.index(char)]
        else:
            ciphertext += char
    return ciphertext


def Mono_Dec(message: str, key: str) -> str:
    """Decrypt monoalphabetic substitution text."""
    plaintext = ""
    for char in message.lower():
        if char in ALPHABET:
            plaintext += ALPHABET[key.index(char)]
        else:
            plaintext += char
    return plaintext


def Mono_Crack(ciphertext: str) -> str:
    """Run a simple frequency-analysis guess for monoalphabetic substitution."""
    frequency_order = "etaoinshrdlcumwfgypbvkjxqz"
    filtered_text = [char for char in ciphertext.lower() if char.isalpha()]
    if not filtered_text:
        return ciphertext

    counts = Counter(filtered_text)
    sorted_chars = [char for char, _ in counts.most_common()]

    guess_map: dict[str, str] = {}
    for index, char in enumerate(sorted_chars):
        if index < 26:
            guess_map[char] = frequency_order[index]

    missing_cipher = [char for char in ALPHABET if char not in guess_map]
    missing_plain = [char for char in ALPHABET if char not in guess_map.values()]
    for cipher_char, plain_char in zip(missing_cipher, missing_plain):
        guess_map[cipher_char] = plain_char

    result = ""
    for char in ciphertext:
        if char.lower() in guess_map:
            mapped = guess_map[char.lower()]
            result += mapped.upper() if char.isupper() else mapped
        else:
            result += char
    return result


def Vigenere_Enc(plaintext: str, key: str) -> str:
    """Encrypt text using the Vigenere cipher."""
    ciphertext = ""
    normalized_key = key.lower()
    key_length = len(normalized_key)
    key_index = 0

    for char in plaintext.lower():
        if char.isalpha():
            plain_offset = ord(char) - 97
            key_offset = ord(normalized_key[key_index % key_length]) - 97
            ciphertext += chr(97 + ((plain_offset + key_offset) % 26))
            key_index += 1
        else:
            ciphertext += char

    return ciphertext


def Vigenere_Dec(ciphertext: str, key: str) -> str:
    """Decrypt text encrypted with the Vigenere cipher."""
    plaintext = ""
    normalized_key = key.lower()
    key_length = len(normalized_key)
    key_index = 0

    for char in ciphertext.lower():
        if char.isalpha():
            cipher_offset = ord(char) - 97
            key_offset = ord(normalized_key[key_index % key_length]) - 97
            plaintext += chr(97 + ((cipher_offset - key_offset) % 26))
            key_index += 1
        else:
            plaintext += char

    return plaintext


def generate_keys(length: int, prefix: str = "") -> list[str]:
    """Generate lowercase keys recursively for educational brute force."""
    if length == 0:
        return [prefix]

    keys: list[str] = []
    for char in ALPHABET:
        keys.extend(generate_keys(length - 1, prefix + char))
    return keys


def Vigenere_Crack(ciphertext: str, max_key_length: int = 3) -> str:
    """Brute-force short Vigenere keys for educational purposes."""
    results = []
    normalized_text = ciphertext.lower()
    limited_key_length = min(max_key_length, 3)

    for length in range(1, limited_key_length + 1):
        keys = generate_keys(length)
        if len(keys) > 1000:
            keys = keys[:1000]
        for key in keys:
            results.append(f"Key='{key}' -> {Vigenere_Dec(normalized_text, key)}")

    if not results:
        return "No results (try smaller max_key_length)"
    return "\n".join(results)


def vernam_encrypt(message: str, key: str) -> str:
    """Encrypt with the Vernam cipher using XOR."""
    if len(message) != len(key):
        raise ValueError("Key length must match message length")
    return "".join(f"{ord(msg_char) ^ ord(key_char):02x}" for msg_char, key_char in zip(message, key))


def vernam_decrypt(ciphertext: str, key: str) -> str:
    """Decrypt Vernam ciphertext from hex."""
    if len(ciphertext) % 2 != 0:
        raise ValueError("Ciphertext must be valid hex")

    data = bytes.fromhex(ciphertext)
    if len(data) != len(key):
        raise ValueError("Key length must match ciphertext length")

    return "".join(chr(byte ^ ord(key_char)) for byte, key_char in zip(data, key))


def vernam_crack(ciphertext: str) -> str:
    """Try a small educational dictionary attack against Vernam ciphertext."""
    common_keys = [
        "HELLO",
        "WORLD",
        "SECRET",
        "CRYPTO",
        "PYTHON",
        "CIPHER",
        "KEY",
        "CODE",
        "MESSAGE",
        "DATA",
        "TEXT",
        "FILE",
        "ENCRYPT",
        "DECRYPT",
        "SECURITY",
        "SYSTEM",
        "COMPUTER",
        "NETWORK",
        "PROGRAM",
        "PASSWORD",
    ]
    results = []

    try:
        if len(ciphertext) % 2 != 0:
            return "Error: Ciphertext must be valid hex string (even length)"

        data = bytes.fromhex(ciphertext)

        for word in common_keys:
            if len(word) == len(data):
                decrypted = "".join(chr(byte ^ ord(key_char)) for byte, key_char in zip(data, word))
                if all(char.isprintable() for char in decrypted):
                    results.append(f"Key='{word}' -> {decrypted}")

        if not results and len(data) > 5:
            for word in common_keys:
                if len(word) < len(data):
                    repeated_key = (word * (len(data) // len(word) + 1))[: len(data)]
                    decrypted = "".join(
                        chr(byte ^ ord(key_char)) for byte, key_char in zip(data, repeated_key)
                    )
                    if all(char.isprintable() for char in decrypted):
                        results.append(f"Key='{word}' (repeated) -> {decrypted}")

        if not results:
            return (
                "Vernam cipher with true random key is unbreakable. No common keys worked.\n"
                "This demonstrates the perfect secrecy of one-time pad when used correctly."
            )

        return "\n".join(results)
    except ValueError as error:
        return f"Error: Invalid ciphertext format - {error}"
    except Exception as error:
        return f"Error during cracking: {error}"


def generate_key_matrix(key: str) -> list[list[str]]:
    """Generate a 5x5 Playfair key matrix."""
    normalized_key = key.upper().replace("J", "I")
    seen = set()
    matrix = []

    for char in normalized_key:
        if char.isalpha() and char not in seen:
            seen.add(char)
            matrix.append(char)

    for char in string.ascii_uppercase:
        if char != "J" and char not in seen:
            seen.add(char)
            matrix.append(char)

    return [matrix[index : index + 5] for index in range(0, 25, 5)]


def prepare_plaintext(text: str) -> str:
    """Prepare plaintext for Playfair digraph rules."""
    normalized = "".join(char for char in text.upper().replace("J", "I") if char.isalpha())
    prepared = ""
    index = 0

    while index < len(normalized):
        prepared += normalized[index]
        if index + 1 < len(normalized):
            if normalized[index] == normalized[index + 1]:
                prepared += "X"
                index += 1
            else:
                prepared += normalized[index + 1]
                index += 2
        else:
            prepared += "X"
            index += 1

    return prepared


def clean_ciphertext(text: str) -> str:
    """Normalize Playfair ciphertext."""
    return "".join(char for char in text.upper() if char.isalpha())


def find_position(matrix: list[list[str]], char: str) -> tuple[int, int]:
    """Find the row and column of a character in the Playfair matrix."""
    for row in range(5):
        for column in range(5):
            if matrix[row][column] == char:
                return row, column
    raise ValueError("Character not found in matrix")


def playfair_cipher(text: str, matrix: list[list[str]], encrypt: bool = True) -> str:
    """Apply the Playfair cipher core rules."""
    result = ""
    shift = 1 if encrypt else -1
    if len(text) % 2 != 0:
        text += "X"

    for index in range(0, len(text), 2):
        first, second = text[index], text[index + 1]
        row1, col1 = find_position(matrix, first)
        row2, col2 = find_position(matrix, second)

        if row1 == row2:
            result += matrix[row1][(col1 + shift) % 5]
            result += matrix[row2][(col2 + shift) % 5]
        elif col1 == col2:
            result += matrix[(row1 + shift) % 5][col1]
            result += matrix[(row2 + shift) % 5][col2]
        else:
            result += matrix[row1][col2]
            result += matrix[row2][col1]

    return result


def playfairencrypt(plaintext: str, key: str) -> str:
    """Encrypt plaintext with Playfair."""
    matrix = generate_key_matrix(key)
    return playfair_cipher(prepare_plaintext(plaintext), matrix, encrypt=True)


def playfairdecrypt(ciphertext: str, key: str) -> str:
    """Decrypt Playfair ciphertext."""
    matrix = generate_key_matrix(key)
    return playfair_cipher(clean_ciphertext(ciphertext), matrix, encrypt=False)


def playfaircrack(ciphertext: str) -> str:
    """Try common dictionary keywords for Playfair."""
    results = []
    tested_keys = set()

    for key in COMMON_PLAYFAIR_KEYS:
        if key in tested_keys:
            continue
        tested_keys.add(key)
        try:
            results.append(f"Key: {key} -> Decrypted: {playfairdecrypt(ciphertext, key)}")
        except ValueError:
            continue

    if not results:
        return "No common keys worked. Try brute force with common words."
    return "\n".join(results)


# Backward-compatible aliases for pre-refactor names.
Vigener_Enc = Vigenere_Enc
Vigener_Dec = Vigenere_Dec
Vigener_Crack = Vigenere_Crack

