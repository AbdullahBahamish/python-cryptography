def simple_hash(message):
    h = 0
    for ch in message:
        h ^= ord(ch)  # XOR operation 
    return h

def generate_mac(message, key):
    combined = key + message
    return simple_hash(combined)

def verify_mac(message, key, received_mac):
   calculated = generate_mac(message, key)
   return calculated == received_mac

