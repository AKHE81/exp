from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
import database as db
from utils.cache import get_user, set_user
from config import BANK_URL, ABDAQ_URL, STATE_NAME, STATE_EMOJI

router = Router()


@router.message(F.text == "💰 Баланс")
async def balance_cmd(message: Message):
    balance = await db.get_balance(message.from_user.id)
    stats = await db.get_user_stats(message.from_user.id)
    await message.answer(
        f"💰 <b>Ваш баланс</b>\n\n"
        f"Текущий баланс: <b>{balance:.0f} монет</b>\n\n"
        f"📊 Статистика:\n"
        f"  ➕ Заработано всего: {stats['earned']:.0f} монет\n"
        f"  ➖ Потрачено всего: {stats['spent']:.0f} монет\n"
        f"  📋 Транзакций: {stats['tx_count']}",
        parse_mode="HTML"
    )


@router.message(F.text == "📊 Статистика")
async def stats_cmd(message: Message):
    stats = await db.get_user_stats(message.from_user.id)
    balance = await db.get_balance(message.from_user.id)
    penalties = await db.get_user_penalties(message.from_user.id)

    await message.answer(
        f"📊 <b>Ваша статистика</b>\n\n"
        f"💰 Баланс: <b>{balance:.0f} монет</b>\n"
        f"➕ Заработано: {stats['earned']:.0f} монет\n"
        f"➖ Потрачено: {stats['spent']:.0f} монет\n"
        f"📋 Транзакций: {stats['tx_count']}\n"
        f"⚠️ Штрафов: {len(penalties)}\n\n"
        f"Продолжайте в том же духе, гражданин! 💪",
        parse_mode="HTML"
    )


@router.message(F.text == "🏦 Банк")
async def bank_cmd(message: Message):
    await message.answer(
        f"🏦 <b>Банк государства Бэрн</b>\n\n"
        f"Официальный сайт банка:\n{BANK_URL}",
        parse_mode="HTML"
    )


@router.message(F.text == "📈 Биржа")
async def abdaq_cmd(message: Message):
    await message.answer(
        f"📈 <b>Биржа ABDAQ</b>\n\n"
        f"Официальный сайт биржи:\n{ABDAQ_URL}",
        parse_mode="HTML"
    )


@router.message(Command("profile"))
@router.message(Command("me"))
@router.message(F.text == "👤 Профиль")
async def profile_cmd(message: Message):
    uid = message.from_user.id
    balance = await db.get_balance(uid)
    stats = await db.get_user_stats(uid)
    penalties = await db.get_user_penalties(uid)

    # Refresh cache
    set_user(uid, {
        "user_id": uid,
        "username": message.from_user.username or "",
        "full_name": message.from_user.full_name,
        "balance": balance,
        "earned": stats["earned"],
        "spent": stats["spent"],
        "tx_count": stats["tx_count"],
    })

    cached = get_user(uid)
    username_line = f"@{cached['username']}" if cached["username"] else "не указан"

    # Determine citizen rank
    if balance >= 5000:
        rank = "🥇 Богатый гражданин"
    elif balance >= 2000:
        rank = "🥈 Зажиточный гражданин"
    elif balance >= 500:
        rank = "🥉 Обычный гражданин"
    else:
        rank = "📉 Бедный гражданин"

    await message.answer(
        f"👤 <b>Профиль гражданина Бэрна</b>\n\n"
        f"🪪 Имя: <b>{cached['full_name']}</b>\n"
        f"📱 Username: {username_line}\n"
        f"🆔 ID: <code>{uid}</code>\n\n"
        f"💰 Баланс: <b>{balance:.0f} монет</b>\n"
        f"🏅 Статус: {rank}\n\n"
        f"📊 Статистика:\n"
        f"  ➕ Заработано: {stats['earned']:.0f} монет\n"
        f"  ➖ Потрачено: {stats['spent']:.0f} монет\n"
        f"  📋 Транзакций: {stats['tx_count']}\n"
        f"  ⚠️ Штрафов: {len(penalties)}",
        parse_mode="HTML"
    )
