# ========================================================================================= 1
def Caesar_En(P, K):
    C = ""
    for ch in P.lower():
        if ch.isalpha():
            x = ord(ch) - 97
            C += chr(97 + ((x+K) % 26))
        else: 
            C += ch
    return C

def Caesar_Dec(c, K):
    p = ""
    for ch in c.lower():
        if ch.isalpha():
            x = ord(ch) - 97
            p += chr(97 + ((x - K) % 26)) 
        else: 
            p += ch
    return p

def Caesar_Crack(ciphertext):
    results = []
    for key in range(26):
        plain = Caesar_Dec(ciphertext, key)
        results.append(f"Key {key:2d}: {plain}")
    return "\n".join(results)



# ========================================================================================= 2
alpha = "abcdefghijklmnopqrstuvwxyz"
def Mono_Enc(M,k):
    c = ""
    for ch in M.lower():
        if ch in alpha: 
            index = alpha.find(ch)
            c += k[index]
        else:
            c += ch 
    return c 

def Mono_Dec(M,k):
    p = ""
    for ch in M.lower():
        if ch in alpha: 
            index = k.find(ch)
            p += alpha[index]
        else:
            p += ch 
    return p


def Mono_Crack(ciphertext):
    # English letter frequency order
    freq_order = "etaoinshrdlcumwfgypbvkjxqz"

    # Count frequencies
    import collections
    counts = collections.Counter([c for c in ciphertext.lower() if c.isalpha()])

    # sort by frequency
    sorted_chars = [x for x, _ in counts.most_common()]

    # Build guessed key mapping
    guess_map = {}
    for i, ch in enumerate(sorted_chars):
        if i < 26:
            guess_map[ch] = freq_order[i]

    # Apply mapping
    result = ""
    for ch in ciphertext.lower():
        result += guess_map.get(ch, ch)

    return result


# ========================================================================================= 3
def Vigener_Enc(Plain, Key):
    C = ""
    Key = Key.lower()
    key_len = len(Key)
    j = 0 
    for ch in Plain.lower():
        if ch.isalpha():
            p = ord(ch) - 97
            k = ord(Key[j % key_len]) - 97
            C += chr(97 +((p + k) % 26))
            j += 1 

        else: 
            C += ch

    return C 


def Vigener_Dec(Plain, Key):
    P = ""
    Key = Key.lower()
    key_len = len(Key)
    j = 0 
    for ch in Plain.lower():
        if ch.isalpha():
            c = ord(ch) - 97
            k = ord(Key[j % key_len]) - 97
            P += chr(97 +((c - k) % 26))
            j += 1 

        else: 
            P += ch

    return P 


def generate_keys(length, prefix=""):
    if length == 0:
        return [prefix]
    keys = []
    for ch in alpha:
        keys += generate_keys(length - 1, prefix + ch)
    return keys


def Vigenere_Crack(ciphertext, max_key_length=3):
    results = []
    ciphertext = ciphertext.lower()

    for length in range(1, max_key_length + 1):
        for key in generate_keys(length):
            plain = Vigenere_Dec(ciphertext, key)
            results.append(f"Key='{key}' -> {plain}")

    return "\n".join(results)


# =========================================================================================

import string

def generate_key_matrix(key):
    key = key.upper().replace("J", "I")
    seen = set()
    matrix = []

    for char in key:
        if char.isalpha() and char not in seen:
            seen.add(char)
            matrix.append(char)

    for char in string.ascii_uppercase:
        if char != "J" and char not in seen:
            seen.add(char)
            matrix.append(char)

    return [matrix[i:i + 5] for i in range(0, 25, 5)]

def prepare_plaintext(text):
    text = text.upper().replace("J", "I")
    text = "".join(c for c in text if c.isalpha())

    prepared = ""
    i = 0

    while i < len(text):
        prepared += text[i]

        if i + 1 < len(text):
            if text[i] == text[i + 1]:
                prepared += "X"
                i += 1
            else:
                prepared += text[i + 1]
                i += 2
        else:
            prepared += "X"
            i += 1

    return prepared

def clean_ciphertext(text):
    return "".join(c for c in text.upper() if c.isalpha())

def find_position(matrix, char):
    for row in range(5):
        for col in range(5):
            if matrix[row][col] == char:
                return row, col
    raise ValueError("Character not found in matrix")

def playfair_cipher(text, matrix, encrypt=True):
    result = ""
    shift = 1 if encrypt else -1

    if len(text) % 2 != 0:
        text += "X"

    for i in range(0, len(text), 2):
        a, b = text[i], text[i + 1]
        r1, c1 = find_position(matrix, a)
        r2, c2 = find_position(matrix, b)

        if r1 == r2:
            result += matrix[r1][(c1 + shift) % 5]
            result += matrix[r2][(c2 + shift) % 5]

        elif c1 == c2:
            result += matrix[(r1 + shift) % 5][c1]
            result += matrix[(r2 + shift) % 5][c2]

        else:
            result += matrix[r1][c2]
            result += matrix[r2][c1]

    return result

def playfairencrypt(plaintext, key):
    matrix = generate_key_matrix(key)
    prepared = prepare_plaintext(plaintext)
    return playfair_cipher(prepared, matrix, encrypt=True)

def playfairdecrypt(ciphertext, key):
    matrix = generate_key_matrix(key)
    cleaned = clean_ciphertext(ciphertext)
    return playfair_cipher(cleaned, matrix, encrypt=False)

COMMON_KEYS = ["KEY", "SECRET", "PASSWORD", "COMPUTER", "SECURITY"]

def playfaircrack(ciphertext):
    results = []
    for key in COMMON_KEYS:
        try:
            decrypted = playfairdecrypt(ciphertext, key)
            results.append(f"Key: {key} -> Decrypted: {decrypted}")
        except Exception as e:
            pass
    return "\n".join(results) if results else "No common keys worked."
