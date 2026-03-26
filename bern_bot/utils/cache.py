# In-memory user cache (like localStorage but server-side)
# Stores frequently accessed user data to avoid DB hits on every message

from typing import Dict, Any

_user_cache: Dict[int, Dict[str, Any]] = {}


def set_user(user_id: int, data: Dict[str, Any]):
    _user_cache[user_id] = data


def get_user(user_id: int) -> Dict[str, Any] | None:
    return _user_cache.get(user_id)


def update_user(user_id: int, **kwargs):
    if user_id in _user_cache:
        _user_cache[user_id].update(kwargs)
    else:
        _user_cache[user_id] = kwargs


def get_balance_cached(user_id: int) -> float | None:
    user = _user_cache.get(user_id)
    return user.get("balance") if user else None


def set_balance_cached(user_id: int, amount: float):
    update_user(user_id, balance=amount)


def invalidate(user_id: int):
    _user_cache.pop(user_id, None)


def all_cached_users() -> Dict[int, Dict[str, Any]]:
    return dict(_user_cache)
