from cryptography.fernet import Fernet, InvalidToken
from Crypto.Cipher import AES, DES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
from Crypto.Util import Counter
import base64


# ================= COMMON =================

def b64e(x): return base64.b64encode(x).decode()
def b64d(x): return base64.b64decode(x)

def k16(k): return k.encode().ljust(16,b'\0')[:16] if isinstance(k,str) else k[:16]
def k32(k): return k.encode().ljust(32,b'\0')[:32] if isinstance(k,str) else k[:32]


# ================= FERNET =================

def fernet_key(): return Fernet.generate_key()

def fernet_encrypt(msg, key):
    return Fernet(key).encrypt(msg.encode()).decode()

def fernet_decrypt(tok, key):
    try: return Fernet(key).decrypt(tok.encode()).decode()
    except InvalidToken: return "INVALID"


# ================= AES MODES =================

def aes_encrypt(msg, key, mode):
    key = k32(key)
    msg = msg.encode()

    if mode == "ECB":
        c = AES.new(key, AES.MODE_ECB)
        return b64e(c.encrypt(pad(msg,16)))

    if mode == "CBC":
        c = AES.new(key, AES.MODE_CBC)
        return b64e(c.iv + c.encrypt(pad(msg,16)))

    if mode == "CFB":
        c = AES.new(key, AES.MODE_CFB)
        return b64e(c.iv + c.encrypt(msg))

    if mode == "OFB":
        c = AES.new(key, AES.MODE_OFB)
        return b64e(c.iv + c.encrypt(msg))

    if mode == "CTR":
        nonce = get_random_bytes(8)
        ctr = Counter.new(64, prefix=nonce)
        c = AES.new(key, AES.MODE_CTR, counter=ctr)
        return b64e(nonce + c.encrypt(msg))

    if mode == "GCM":
        c = AES.new(key, AES.MODE_GCM)
        ct, tag = c.encrypt_and_digest(msg)
        return b64e(c.nonce + tag + ct)


def aes_decrypt(ct, key, mode):
    key = k32(key)
    raw = b64d(ct)

    if mode == "ECB":
        return unpad(AES.new(key,AES.MODE_ECB).decrypt(raw),16).decode()

    if mode == "CBC":
        iv, data = raw[:16], raw[16:]
        return unpad(AES.new(key,AES.MODE_CBC,iv=iv).decrypt(data),16).decode()

    if mode == "CFB":
        iv, data = raw[:16], raw[16:]
        return AES.new(key,AES.MODE_CFB,iv=iv).decrypt(data).decode()

    if mode == "OFB":
        iv, data = raw[:16], raw[16:]
        return AES.new(key,AES.MODE_OFB,iv=iv).decrypt(data).decode()

    if mode == "CTR":
        nonce, data = raw[:8], raw[8:]
        ctr = Counter.new(64, prefix=nonce)
        return AES.new(key,AES.MODE_CTR,counter=ctr).decrypt(data).decode()

    if mode == "GCM":
        nonce, tag, data = raw[:16], raw[16:32], raw[32:]
        return AES.new(key,AES.MODE_GCM,nonce=nonce).decrypt_and_verify(data,tag).decode()


# ================= DES MODES =================

def des_encrypt(msg, key, mode):
    key = k16(key)[:8]
    msg = msg.encode()

    if mode == "ECB":
        c = DES.new(key, DES.MODE_ECB)
        return b64e(c.encrypt(pad(msg,8)))

    if mode == "CBC":
        c = DES.new(key, DES.MODE_CBC)
        return b64e(c.iv + c.encrypt(pad(msg,8)))

    if mode == "CFB":
        c = DES.new(key, DES.MODE_CFB)
        return b64e(c.iv + c.encrypt(msg))

    if mode == "OFB":
        c = DES.new(key, DES.MODE_OFB)
        return b64e(c.iv + c.encrypt(msg))


def des_decrypt(ct, key, mode):
    key = k16(key)[:8]
    raw = b64d(ct)

    if mode == "ECB":
        return unpad(DES.new(key,DES.MODE_ECB).decrypt(raw),8).decode()

    if mode == "CBC":
        iv, data = raw[:8], raw[8:]
        return unpad(DES.new(key,DES.MODE_CBC,iv=iv).decrypt(data),8).decode()

    if mode == "CFB":
        iv, data = raw[:8], raw[8:]
        return DES.new(key,DES.MODE_CFB,iv=iv).decrypt(data).decode()

    if mode == "OFB":
        iv, data = raw[:8], raw[8:]
        return DES.new(key,DES.MODE_OFB,iv=iv).decrypt(data).decode()
    

def run_all_tests():
    key = "testkey123"
    msg = "CRYPTOGRAPHY TEST"

    print("=== AES MODES ===")
    for mode in ["ECB","CBC","CFB","OFB","CTR","GCM"]:
        try:
            c = aes_encrypt(msg, key, mode)
            p = aes_decrypt(c, key, mode)
            assert p == msg
            print(f"{mode}: OK")
        except Exception as e:
            print(f"{mode}: ERROR -> {e}")

    print("\n=== DES MODES ===")
    for mode in ["ECB","CBC","CFB","OFB"]:
        try:
            c = des_encrypt(msg, key, mode)
            p = des_decrypt(c, key, mode)
            assert p == msg
            print(f"{mode}: OK")
        except Exception as e:
            print(f"{mode}: ERROR -> {e}")

    print("\n=== FERNET ===")
    try:
        fkey = fernet_key()
        c = fernet_encrypt(msg, fkey)
        p = fernet_decrypt(c, fkey)
        assert p == msg
        print("Fernet: OK")
    except Exception as e:
        print("Fernet: ERROR ->", e)

    print("\n=== ECB PATTERN TEST ===")
    m = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    c1 = aes_encrypt(m, key, "ECB")
    c2 = aes_encrypt(m, key, "ECB")
    print("ECB identical:", c1 == c2)

    print("\n=== RANDOMNESS TEST (CBC) ===")
    c1 = aes_encrypt(msg, key, "CBC")
    c2 = aes_encrypt(msg, key, "CBC")
    print("CBC randomness:", c1 != c2)

    print("\n=== TAMPER TEST ===")

    # CBC (no integrity)
    c = aes_encrypt("HELLO", key, "CBC")
    raw = bytearray(b64d(c))
    raw[-1] ^= 1
    try:
        print("CBC tampered:", aes_decrypt(b64e(raw), key, "CBC"))
    except:
        print("CBC error")

    # GCM (authenticated)
    c = aes_encrypt("HELLO", key, "GCM")
    raw = bytearray(b64d(c))
    raw[-1] ^= 1
    try:
        print("GCM tampered:", aes_decrypt(b64e(raw), key, "GCM"))
    except:
        print("GCM detected tampering")


if __name__ == "__main__":
    run_all_tests()