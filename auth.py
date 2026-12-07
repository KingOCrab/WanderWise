"""Account creation and authentication helpers."""
import hashlib
import hmac
import os
from datetime import datetime
from database import get_connection


def _hash_password(password: str, salt: bytes | None = None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 240_000)
    return digest.hex(), salt.hex()


def register_user(username: str, email: str, password: str):
    username, email = username.strip(), email.strip().lower()
    if len(username) < 3:
        raise ValueError("Username must contain at least 3 characters.")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Please enter a valid email address.")
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    password_hash, salt = _hash_password(password)
    try:
        with get_connection() as conn:
            cur = conn.execute("INSERT INTO users(username,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                               (username, email, password_hash, salt, datetime.now().isoformat(timespec="seconds")))
            user_id = cur.lastrowid
            conn.execute("INSERT INTO preferences(user_id,interests,max_budget,preferred_transport) VALUES(?,?,?,?)",
                         (user_id, "Heritage,Local Crafts,Nature", 500000, "Walking"))
        return user_id
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise ValueError("That username or email is already registered.") from exc
        raise


def authenticate(username: str, password: str):
    with get_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE username=? OR email=?", (username.strip(), username.strip())).fetchone()
    if not user:
        return None
    calculated, _ = _hash_password(password, bytes.fromhex(user["password_salt"]))
    if hmac.compare_digest(calculated, user["password_hash"]):
        return {"id": user["id"], "username": user["username"], "email": user["email"]}
    return None
