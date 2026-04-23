import random
import math

# ----------------------------
# Prime Testing (√n optimisation)
# ----------------------------
def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0 and n != 2:
        return False
    for i in range(3, int(math.sqrt(n)) + 1, 2):
        if n % i == 0:
            return False
    return True


# ----------------------------
# Prime Generation
# ----------------------------
def generate_prime(min_val=1000, max_val=5000):
    while True:
        candidate = random.randint(min_val, max_val)
        if is_prime(candidate):
            return candidate


# ----------------------------
# Extended Euclidean Algorithm
# ----------------------------
def mod_inverse(e, phi):
    def egcd(a, b):
        if a == 0:
            return b, 0, 1
        g, y, x = egcd(b % a, a)
        return g, x - (b // a) * y, y

    g, x, _ = egcd(e, phi)
    if g != 1:
        raise Exception("Modular inverse does not exist")
    return x % phi


# ----------------------------
# Key Generation (No globals)
# ----------------------------
def generate_keys():
    p = generate_prime()
    q = generate_prime()

    while p == q:
        q = generate_prime()

    n = p * q
    phi = (p - 1) * (q - 1)

    e = random.randrange(3, phi)
    while math.gcd(e, phi) != 1:
        e = random.randrange(3, phi)

    d = mod_inverse(e, phi)

    public_key = (e, n)
    private_key = (d, n)

    return public_key, private_key


# ----------------------------
# Encryption (Character-wise, educational only)
# ----------------------------
def encryptrsa(message, public_key):
    e, n = public_key
    encoded = [ord(c) for c in message]
    ciphertext = [pow(m, e, n) for m in encoded]
    return ciphertext


# ----------------------------
# Decryption
# ----------------------------
def decryptrsa(ciphertext, private_key):
    d, n = private_key

    if isinstance(ciphertext, str):
        try:
            ciphertext = [int(x) for x in ciphertext.strip().split()]
        except:
            return "Invalid ciphertext format"

    decoded = [pow(c, d, n) for c in ciphertext]
    message = ''.join(chr(m) for m in decoded)
    return message


# # ----------------------------
# # Example Usage
# # ----------------------------
# if __name__ == "__main__":
#     public_key, private_key = generate_keys()

#     print("Public Key:", public_key)
#     print("Private Key:", private_key)

#     msg = input("Enter message: ")

#     cipher = encrypt(msg, public_key)
#     print("Ciphertext:", cipher)

#     decrypted = decrypt(cipher, private_key)
#     print("Decrypted:", decrypted)