from aiogram import Router, F
from aiogram.filters import ChatMemberUpdatedFilter, JOIN_TRANSITION, LEAVE_TRANSITION
from aiogram.types import ChatMemberUpdated, Message
import database as db
from config import STATE_NAME, STATE_EMOJI

router = Router()


# ── Bot added to group ─────────────────────────────────────────────────────

@router.my_chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def bot_added_to_group(event: ChatMemberUpdated):
    """Fires when bot is added to a group."""
    chat = event.chat
    if chat.type not in ("group", "supergroup"):
        return

    await db.register_group(chat.id, chat.title or "")

    await event.bot.send_message(
        chat.id,
        f"{STATE_EMOJI} <b>{STATE_NAME} приветствует вас!</b>\n\n"
        f"Я — официальный бот государства Бэрн.\n"
        f"Каждый участник этой группы автоматически становится <b>гражданином Бэрна</b> "
        f"и получает стартовый капитал <b>1000 монет</b>.\n\n"
        f"📜 Напишите мне в личные сообщения /start чтобы начать.\n"
        f"💼 Работайте, платите за услуги, участвуйте в аукционах!\n\n"
        f"⚖️ Основа системы — <b>честность</b>.",
        parse_mode="HTML"
    )

    # Try to set bot as admin (just a prompt, actual promotion requires manual action)
    await event.bot.send_message(
        chat.id,
        "⚙️ Для полноценной работы назначьте меня администратором группы.",
    )


@router.my_chat_member(ChatMemberUpdatedFilter(LEAVE_TRANSITION))
async def bot_removed_from_group(event: ChatMemberUpdated):
    """Fires when bot is removed from a group."""
    await db.remove_group(event.chat.id)


# ── New member joins group ─────────────────────────────────────────────────

@router.chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def new_member_joined(event: ChatMemberUpdated):
    """Fires when a new user joins the group."""
    user = event.new_chat_member.user
    if user.is_bot:
        return

    # Register user in DB
    await db.get_or_create_user(user.id, user.username or "", user.full_name)

    await event.bot.send_message(
        event.chat.id,
        f"👋 Добро пожаловать в государство Бэрн, <b>{user.full_name}</b>!\n\n"
        f"💰 На ваш счёт зачислено <b>1000 монет</b>.\n"
        f"Напишите мне в личные сообщения /start чтобы начать.",
        parse_mode="HTML"
    )

# ── Member leaves group ────────────────────────────────────────────────────

@router.chat_member(ChatMemberUpdatedFilter(LEAVE_TRANSITION))
async def member_left(event: ChatMemberUpdated):
    user = event.old_chat_member.user
    if user.is_bot:
        return
    await event.bot.send_message(
        event.chat.id,
        f"👤 Гражданин <b>{user.full_name}</b> покинул государство Бэрн.",        parse_mode="HTML"
    )


# ── Group announcement helper ──────────────────────────────────────────────

async def announce_to_group(bot, chat_id: int, text: str):
    """Send an official state announcement to a group."""
    await bot.send_message(
        chat_id,
        f"{STATE_EMOJI} <b>{STATE_NAME}</b>\n\n{text}",
        parse_mode="HTML"
    )
