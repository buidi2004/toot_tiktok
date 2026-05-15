import hashlib
import os


def hash_api_key(raw_key: str) -> str:
    salt = os.getenv("API_KEY_SALT", "")
    payload = f"{salt}{raw_key}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
