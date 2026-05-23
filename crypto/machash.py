"""HMAC helpers."""

from __future__ import annotations

import hashlib
import hmac


def generate_mac(message: str, key: str) -> str:
    """Generate an HMAC-SHA256 digest."""
    return hmac.new(key.encode(), message.encode(), hashlib.sha256).hexdigest()


def verify_mac(message: str, key: str, received_mac: str) -> bool:
    """Verify an HMAC-SHA256 digest in constant time."""
    calculated = generate_mac(message, key)
    return hmac.compare_digest(calculated, received_mac.strip())

