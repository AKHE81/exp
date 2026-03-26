from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import database as db

router = Router()

# Tax rules
INCOME_TAX_THRESHOLD = 1000   # weekly earnings above this → tax applies
INCOME_TAX_AMOUNT = 200       # fixed tax amount


def tax_menu_kb(owes_tax: bool, already_paid: bool) -> InlineKeyboardMarkup:
    buttons = []
    if owes_tax and not already_paid:
        buttons.append([InlineKeyboardButton(
            text=f"💸 Оплатить налог {INCOME_TAX_AMOUNT} монет",
            callback_data="tax_pay_income"
        )])
    return InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None


@router.message(F.text == "🏛 Налоги")
@router.message(Command("tax"))
async def tax_menu(message: Message):
    uid = message.from_user.id
    balance = await db.get_balance(uid)
    weekly = await db.get_weekly_earnings(uid)
    already_paid = await db.has_paid_income_tax_this_week(uid)
    owes_tax = weekly > INCOME_TAX_THRESHOLD

    # Build status line
    if not owes_tax:
        status = (
            f"✅ Налог не начислен.\n"
            f"Ваш заработок за неделю: <b>{weekly:.0f} монет</b>\n"
            f"Порог: {INCOME_TAX_THRESHOLD} монет — вы ниже порога."
        )
    elif already_paid:
        status = (
            f"✅ Налог за эту неделю уже оплачен.\n"
            f"Заработок за неделю: <b>{weekly:.0f} монет</b>"
        )
    else:
        status = (
            f"⚠️ <b>Начислен налог на доход!</b>\n\n"
            f"Заработок за неделю: <b>{weekly:.0f} монет</b>\n"
            f"Порог: {INCOME_TAX_THRESHOLD} монет\n"
            f"Налог к оплате: <b>{INCOME_TAX_AMOUNT} монет</b>\n\n"
            f"Пожалуйста, оплатите налог. "
            f"Игнорирование обязанностей влечёт штраф."
        )

    kb = tax_menu_kb(owes_tax, already_paid)
    await message.answer(
        f"🏛 <b>Налоговая служба Бэрна</b>\n\n"
        f"💰 Баланс: <b>{balance:.0f} монет</b>\n\n"
        f"{status}",
        parse_mode="HTML",
        reply_markup=kb
    )


@router.callback_query(F.data == "tax_pay_income")
async def tax_pay_income(callback: CallbackQuery):
    uid = callback.from_user.id
    balance = await db.get_balance(uid)
    weekly = await db.get_weekly_earnings(uid)
    already_paid = await db.has_paid_income_tax_this_week(uid)

    if already_paid:
        await callback.answer("Налог уже оплачен на этой неделе!", show_alert=True)
        return

    if weekly <= INCOME_TAX_THRESHOLD:
        await callback.answer("Налог не начислен — заработок ниже порога.", show_alert=True)
        return

    if balance < INCOME_TAX_AMOUNT:
        await callback.answer(
            f"Недостаточно монет! Нужно {INCOME_TAX_AMOUNT}, у вас {balance:.0f}.",
            show_alert=True
        )
        return

    await db.update_balance(uid, -INCOME_TAX_AMOUNT, "income_tax", "Налог на доход (недельный)")
    new_balance = await db.get_balance(uid)

    await callback.message.edit_text(
        f"✅ <b>Налог оплачен!</b>\n\n"
        f"Списано: <b>{INCOME_TAX_AMOUNT} монет</b>\n"
        f"Остаток: <b>{new_balance:.0f} монет</b>\n\n"
        f"Государство Бэрн благодарит вас за честность! 🔮",
        parse_mode="HTML"
    )
