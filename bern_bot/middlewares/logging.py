from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
import database as db
from utils.cache import set_user, get_user


class UserRegistrationMiddleware(BaseMiddleware):
    """
    Auto-registers users on any message/callback.
    Loads user data into in-memory cache on first seen.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user = None
        if isinstance(event, Message) and event.from_user:
            user = event.from_user
        elif isinstance(event, CallbackQuery) and event.from_user:
            user = event.from_user

        if user:
            # Register if new
            await db.get_or_create_user(user.id, user.username or "", user.full_name)

            # Load into cache if not already there
            if get_user(user.id) is None:
                balance = await db.get_balance(user.id)
                stats = await db.get_user_stats(user.id)
                set_user(user.id, {
                    "user_id": user.id,
                    "username": user.username or "",
                    "full_name": user.full_name,
                    "balance": balance,
                    "earned": stats["earned"],
                    "spent": stats["spent"],
                    "tx_count": stats["tx_count"],
                })

        return await handler(event, data)
