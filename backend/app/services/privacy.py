import hashlib
import hmac
import os
import re

SECRET = os.getenv("NAME_HASH_SECRET", "dev-secret")


def normalize_name(name: str) -> str:
    value = re.sub(r"\s+", " ", name.strip().lower())
    return value


def hash_name(name: str) -> str:
    normalized = normalize_name(name)
    return hmac.new(SECRET.encode(), normalized.encode(), hashlib.sha256).hexdigest()


def mask_name(name: str) -> str:
    clean = name.strip()
    if "#" in clean:
        left, right = clean.split("#", 1)
        return f"{left[:8]}#{right[:2]}***"
    if len(clean) <= 4:
        return clean[:1] + "***"
    return clean[:7] + "***"
