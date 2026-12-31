import hashlib
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from redis import Redis
from redis.exceptions import RedisError

from app.core.config import get_settings


@lru_cache
def get_redis() -> Redis:
    url = get_settings().redis_url.get_secret_value()
    return Redis.from_url(url, socket_connect_timeout=2, socket_timeout=2)


RedisDep = Annotated[Redis, Depends(get_redis)]


def hit(redis: Redis, key: str, limit: int, seconds: int) -> None:
    try:
        pipe = redis.pipeline()
        pipe.incr(key)
        pipe.expire(key, seconds, nx=True)
        count, _ = pipe.execute()
    except RedisError:
        raise HTTPException(503, "Please try again later")
    if count > limit:
        raise HTTPException(429, "Too many attempts",
                            headers={"Retry-After": str(seconds)})


def limit_login(request: Request, redis: RedisDep,
                form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> None:
    ip = request.client.host if request.client else "unknown"
    email = hashlib.sha256(form.username.lower().encode()).hexdigest()
    hit(redis, f"login:{ip}", 30, 900)
    hit(redis, f"login:{ip}:{email}", 5, 900)


def limit_register(request: Request, redis: RedisDep) -> None:
    ip = request.client.host if request.client else "unknown"
    hit(redis, f"register:{ip}", 10, 3600)
