from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

hasher = PasswordHash.recommended()
DUMMY_HASH = hasher.hash("not-a-real-password")


def create_token(user_id: str) -> str:
    payload = {"sub": user_id, "exp": datetime.now(UTC) + timedelta(minutes=30)}
    key = get_settings().jwt_secret.get_secret_value()
    return jwt.encode(payload, key, algorithm="HS256")


def read_token(token: str) -> str:
    key = get_settings().jwt_secret.get_secret_value()
    payload = jwt.decode(
        token, key, algorithms=["HS256"], options={"require": ["sub", "exp"]}
    )
    return payload["sub"]
