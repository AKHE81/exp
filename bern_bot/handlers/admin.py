from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
from keyboards.admin_kb import (
    admin_main_kb, admin_balance_kb, admin_photo_kb,
    admin_auctions_kb, admin_auction_close_kb, admin_system_kb, admin_logs_kb,
    admin_groups_kb
)
from config import (
    ADMIN_ID, WORK_OFFICE_GRADE_5, WORK_OFFICE_WEEKLY_TEST,
    WORK_SENIOR_PER_10_POINTS, WORK_SENIOR_TEST,
    STATE_NAME, STATE_EMOJI
)

router = Router()

WORK_REWARDS = {
    "office_grade5": WORK_OFFICE_GRADE_5,
    "office_weekly_test": WORK_OFFICE_WEEKLY_TEST,
    "office_senior_points": WORK_SENIOR_PER_10_POINTS,
    "office_senior_test": WORK_SENIOR_TEST,
}


def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


# ── FSM States ─────────────────────────────────────────────────────────────

class AdminStates(StatesGroup):
    # Balance
    bal_add_id = State()
    bal_add_amount = State()
    bal_remove_id = State()
    bal_remove_amount = State()
    bal_set_id = State()
    bal_set_amount = State()
    # Broadcast
    broadcast_text = State()
    # Auction create
    auction_name = State()
    auction_desc = State()
    auction_price = State()
    # Penalty
    penalty_id = State()
    penalty_reason = State()
    penalty_amount = State()
    # Property
    property_name = State()
    property_desc = State()
    property_price = State()
    # Transactions lookup
    tx_lookup_id = State()
    # Group broadcast
    group_broadcast_text = State()


# ── /admin command ─────────────────────────────────────────────────────────

@router.message(Command("admin"))
async def admin_cmd(message: Message):
    if not is_admin(message.from_user.id):
        # Silent ignore for non-admins
        return
    await message.answer(
        "🔐 <b>Панель управления</b>\n\nДобро пожаловать, администратор.",
        parse_mode="HTML",
        reply_markup=admin_main_kb()
    )


@router.callback_query(F.data == "adm_main")
async def adm_main(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.clear()
    await callback.message.edit_text(
        "🔐 <b>Панель управления</b>",
        parse_mode="HTML",
        reply_markup=admin_main_kb()
    )


# ── Balance management ─────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_balance")
async def adm_balance(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        "💰 <b>Управление балансом</b>",
        parse_mode="HTML",
        reply_markup=admin_balance_kb()
    )


@router.callback_query(F.data == "adm_bal_add")
async def adm_bal_add_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.bal_add_id)
    await callback.message.answer("Введите ID пользователя:")
    await callback.answer()


@router.message(AdminStates.bal_add_id)
async def adm_bal_add_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        uid = int(message.text.strip())
        await state.update_data(target_id=uid)
        await state.set_state(AdminStates.bal_add_amount)
        await message.answer("Введите сумму для начисления:")
    except ValueError:
        await message.answer("Некорректный ID.")


@router.message(AdminStates.bal_add_amount)
async def adm_bal_add_amount(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        amount = float(message.text.strip())
        data = await state.get_data()
        uid = data["target_id"]
        await db.update_balance(uid, amount, "admin_add", f"Начисление от администратора")
        await db.log_admin_action(message.from_user.id, "balance_add", uid, f"+{amount}")
        new_bal = await db.get_balance(uid)
        await message.answer(f"✅ Начислено {amount} монет пользователю {uid}.\nНовый баланс: {new_bal:.0f}")
        # Notify user
        try:
            await message.bot.send_message(uid, f"💰 На ваш счёт поступило <b>{amount:.0f} монет</b> от {STATE_NAME}.", parse_mode="HTML")
        except Exception:
            pass
    except ValueError:
        await message.answer("Некорректная сумма.")
    await state.clear()


@router.callback_query(F.data == "adm_bal_remove")
async def adm_bal_remove_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.bal_remove_id)
    await callback.message.answer("Введите ID пользователя:")
    await callback.answer()


@router.message(AdminStates.bal_remove_id)
async def adm_bal_remove_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        uid = int(message.text.strip())
        await state.update_data(target_id=uid)
        await state.set_state(AdminStates.bal_remove_amount)
        await message.answer("Введите сумму для снятия:")
    except ValueError:
        await message.answer("Некорректный ID.")


@router.message(AdminStates.bal_remove_amount)
async def adm_bal_remove_amount(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        amount = float(message.text.strip())
        data = await state.get_data()
        uid = data["target_id"]
        await db.update_balance(uid, -amount, "admin_remove", "Снятие администратором")
        await db.log_admin_action(message.from_user.id, "balance_remove", uid, f"-{amount}")
        new_bal = await db.get_balance(uid)
        await message.answer(f"✅ Снято {amount} монет у пользователя {uid}.\nНовый баланс: {new_bal:.0f}")
        try:
            await message.bot.send_message(uid, f"⚠️ С вашего счёта списано <b>{amount:.0f} монет</b> по решению государства.", parse_mode="HTML")
        except Exception:
            pass
    except ValueError:
        await message.answer("Некорректная сумма.")
    await state.clear()


@router.callback_query(F.data == "adm_bal_set")
async def adm_bal_set_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.bal_set_id)
    await callback.message.answer("Введите ID пользователя:")
    await callback.answer()


@router.message(AdminStates.bal_set_id)
async def adm_bal_set_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        uid = int(message.text.strip())
        await state.update_data(target_id=uid)
        await state.set_state(AdminStates.bal_set_amount)
        await message.answer("Введите новый баланс:")
    except ValueError:
        await message.answer("Некорректный ID.")


@router.message(AdminStates.bal_set_amount)
async def adm_bal_set_amount(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        amount = float(message.text.strip())
        data = await state.get_data()
        uid = data["target_id"]
        await db.set_balance(uid, amount)
        await db.log_admin_action(message.from_user.id, "balance_set", uid, f"={amount}")
        await message.answer(f"✅ Баланс пользователя {uid} установлен: {amount:.0f} монет")
    except ValueError:
        await message.answer("Некорректная сумма.")
    await state.clear()


# ── Photo review ───────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_photos")
async def adm_photos(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    photos = await db.get_pending_photos()
    if not photos:
        await callback.message.edit_text(
            "📸 Очередь фото пуста.",
            reply_markup=admin_main_kb()
        )
        return
    await callback.message.edit_text(
        f"📸 Фото на проверке: <b>{len(photos)}</b>\n\nОтправляю первое...",
        parse_mode="HTML"
    )
    photo = photos[0]
    await callback.message.answer_photo(
        photo["file_id"],
        caption=(
            f"📸 Фото #{photo['id']}\n"
            f"👤 {photo['full_name']} (ID: {photo['user_id']})\n"
            f"💼 Тип: {photo['work_type']}\n"
            f"📝 {photo['description']}"
        ),
        reply_markup=admin_photo_kb(photo["id"], photo["user_id"], photo["work_type"])
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_photo_approve_"))
async def adm_photo_approve(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    parts = callback.data.split("_")
    # adm_photo_approve_{photo_id}_{user_id}_{work_type}
    photo_id = int(parts[3])
    user_id = int(parts[4])
    work_type = parts[5]

    reward = WORK_REWARDS.get(work_type, 0)
    await db.update_photo_status(photo_id, "approved")
    await db.update_balance(user_id, reward, "work_approved", f"Одобрено фото: {work_type}")
    await db.log_admin_action(callback.from_user.id, "photo_approve", user_id, f"photo_id={photo_id}, reward={reward}")

    await callback.message.edit_caption(
        caption=f"✅ Фото #{photo_id} одобрено. Начислено {reward} монет пользователю {user_id}."
    )
    try:
        await callback.bot.send_message(
            user_id,
            f"✅ Ваша работа подтверждена! На счёт начислено <b>{reward} монет</b>.",
            parse_mode="HTML"
        )
    except Exception:
        pass
    await callback.answer("Одобрено!")


@router.callback_query(F.data.startswith("adm_photo_reject_"))
async def adm_photo_reject(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    parts = callback.data.split("_")
    photo_id = int(parts[3])
    user_id = int(parts[4])

    await db.update_photo_status(photo_id, "rejected")
    await db.log_admin_action(callback.from_user.id, "photo_reject", user_id, f"photo_id={photo_id}")

    await callback.message.edit_caption(
        caption=f"❌ Фото #{photo_id} отклонено."
    )
    try:
        await callback.bot.send_message(
            user_id,
            "❌ К сожалению, ваша работа не была подтверждена. Попробуйте ещё раз!"
        )
    except Exception:
        pass
    await callback.answer("Отклонено.")


# ── Logs & Stats ───────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_logs")
async def adm_logs(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        "📊 <b>Логи и статистика</b>",
        parse_mode="HTML",
        reply_markup=admin_logs_kb()
    )


@router.callback_query(F.data == "adm_log_balances")
async def adm_log_balances(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    rows = await db.get_all_stats()
    lines = ["📈 <b>Рейтинг балансов</b>\n"]
    for i, row in enumerate(rows[:20], 1):
        lines.append(f"{i}. {row['full_name']} — <b>{row['amount']:.0f}</b> монет")
    await callback.message.edit_text(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=admin_logs_kb()
    )


@router.callback_query(F.data == "adm_log_history")
async def adm_log_history(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    logs = await db.get_admin_logs(20)
    lines = ["📜 <b>История действий</b>\n"]
    for log in logs:
        lines.append(
            f"• {log['action']} → user {log['target_user_id']} | {log['details']} "
            f"[{log['created_at'].strftime('%d.%m %H:%M')}]"
        )
    await callback.message.edit_text(
        "\n".join(lines) if len(lines) > 1 else "История пуста.",
        parse_mode="HTML",
        reply_markup=admin_logs_kb()
    )


# ── Auctions ───────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_auctions")
async def adm_auctions(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        "🏠 <b>Управление аукционами</b>",
        parse_mode="HTML",
        reply_markup=admin_auctions_kb()
    )


@router.callback_query(F.data == "adm_auction_create")
async def adm_auction_create(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.auction_name)
    await callback.message.answer("Введите название предмета аукциона:")
    await callback.answer()


@router.message(AdminStates.auction_name)
async def adm_auction_name(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(auction_name=message.text.strip())
    await state.set_state(AdminStates.auction_desc)
    await message.answer("Введите описание предмета:")


@router.message(AdminStates.auction_desc)
async def adm_auction_desc(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(auction_desc=message.text.strip())
    await state.set_state(AdminStates.auction_price)
    await message.answer("Введите стартовую цену:")


@router.message(AdminStates.auction_price)
async def adm_auction_price(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        price = float(message.text.strip())
        data = await state.get_data()
        auction_id = await db.create_auction(data["auction_name"], data["auction_desc"], price)
        await db.log_admin_action(message.from_user.id, "auction_create", details=f"id={auction_id}, item={data['auction_name']}")
        await message.answer(f"✅ Аукцион #{auction_id} создан: «{data['auction_name']}» от {price:.0f} монет")

        # Notify all users
        users = await db.get_all_users()
        for user in users:
            try:
                await message.bot.send_message(
                    user["user_id"],
                    f"{STATE_EMOJI} <b>{STATE_NAME} объявляет аукцион!</b>\n\n"
                    f"🏷 <b>{data['auction_name']}</b>\n"
                    f"📝 {data['auction_desc']}\n"
                    f"💰 Стартовая цена: {price:.0f} монет\n\n"
                    f"Используйте /property для участия.",
                    parse_mode="HTML"
                )
            except Exception:
                pass
    except ValueError:
        await message.answer("Некорректная цена.")
    await state.clear()


@router.callback_query(F.data == "adm_auction_list")
async def adm_auction_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    auctions = await db.get_active_auctions()
    if not auctions:
        await callback.message.edit_text("Активных аукционов нет.", reply_markup=admin_auctions_kb())
        return
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = [[InlineKeyboardButton(
        text=f"🔒 Завершить: {a['item_name']} ({a['current_price']} монет)",
        callback_data=f"adm_auction_close_{a['id']}"
    )] for a in auctions]
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="adm_auctions")])
    await callback.message.edit_text(
        "📋 Активные аукционы:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )


@router.callback_query(F.data.startswith("adm_auction_close_"))
async def adm_auction_close(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    auction_id = int(callback.data.split("_")[3])
    auction = await db.get_auction(auction_id)
    if not auction:
        await callback.answer("Аукцион не найден.", show_alert=True)
        return

    await db.close_auction(auction_id)
    await db.log_admin_action(callback.from_user.id, "auction_close", details=f"id={auction_id}")

    winner_text = "победителя нет"
    if auction["current_bidder"]:
        winner_id = auction["current_bidder"]
        final_price = float(auction["current_price"])
        await db.update_balance(winner_id, -final_price, "auction", f"Победа в аукционе: {auction['item_name']}")
        winner_text = f"победитель ID {winner_id}, цена {final_price:.0f} монет"
        try:
            await callback.bot.send_message(
                winner_id,
                f"🎉 <b>Поздравляем!</b>\n\nВы выиграли аукцион «{auction['item_name']}»!\n"
                f"С вашего счёта списано <b>{final_price:.0f} монет</b>.",
                parse_mode="HTML"
            )
        except Exception:
            pass

    await callback.message.edit_text(
        f"✅ Аукцион #{auction_id} завершён.\n{winner_text}",
        reply_markup=admin_auctions_kb()
    )


# ── Broadcast ──────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_broadcast")
async def adm_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.broadcast_text)
    await callback.message.answer(f"📢 Введите текст сообщения от {STATE_NAME}:")
    await callback.answer()


@router.message(AdminStates.broadcast_text)
async def adm_broadcast_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    text = message.text.strip()
    users = await db.get_all_users()
    sent = 0
    for user in users:
        try:
            await message.bot.send_message(
                user["user_id"],
                f"{STATE_EMOJI} <b>{STATE_NAME}</b>\n\n{text}",
                parse_mode="HTML"
            )
            sent += 1
        except Exception:
            pass
    await db.log_admin_action(message.from_user.id, "broadcast", details=f"sent={sent}")
    await message.answer(f"✅ Сообщение отправлено {sent} гражданам.")
    await state.clear()


# ── System management ──────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_system")
async def adm_system(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        "⚙️ <b>Управление системой</b>",
        parse_mode="HTML",
        reply_markup=admin_system_kb()
    )


@router.callback_query(F.data == "adm_sys_penalty")
async def adm_sys_penalty_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.penalty_id)
    await callback.message.answer("Введите ID пользователя для штрафа:")
    await callback.answer()


@router.message(AdminStates.penalty_id)
async def adm_penalty_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        uid = int(message.text.strip())
        await state.update_data(target_id=uid)
        await state.set_state(AdminStates.penalty_reason)
        await message.answer("Введите причину штрафа:")
    except ValueError:
        await message.answer("Некорректный ID.")


@router.message(AdminStates.penalty_reason)
async def adm_penalty_reason(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(reason=message.text.strip())
    await state.set_state(AdminStates.penalty_amount)
    await message.answer("Введите сумму штрафа:")


@router.message(AdminStates.penalty_amount)
async def adm_penalty_amount(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        amount = float(message.text.strip())
        data = await state.get_data()
        uid = data["target_id"]
        reason = data["reason"]
        await db.add_penalty(uid, reason, amount)
        await db.update_balance(uid, -amount, "penalty", f"Штраф: {reason}")
        await db.log_admin_action(message.from_user.id, "penalty", uid, f"reason={reason}, amount={amount}")
        await message.answer(f"✅ Штраф {amount} монет выдан пользователю {uid}.")
        try:
            await message.bot.send_message(
                uid,
                f"⚠️ <b>Уведомление от {STATE_NAME}</b>\n\n"
                f"Вам выписан штраф: <b>{amount:.0f} монет</b>\n"
                f"Причина: {reason}\n\n"
                f"Пожалуйста, соблюдайте правила государства.",
                parse_mode="HTML"
            )
        except Exception:
            pass
    except ValueError:
        await message.answer("Некорректная сумма.")
    await state.clear()


@router.callback_query(F.data == "adm_sys_property")
async def adm_sys_property_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.property_name)
    await callback.message.answer("Введите название имущества:")
    await callback.answer()


@router.message(AdminStates.property_name)
async def adm_property_name(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(prop_name=message.text.strip())
    await state.set_state(AdminStates.property_desc)
    await message.answer("Введите описание:")


@router.message(AdminStates.property_desc)
async def adm_property_desc(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.update_data(prop_desc=message.text.strip())
    await state.set_state(AdminStates.property_price)
    await message.answer("Введите цену:")


@router.message(AdminStates.property_price)
async def adm_property_price(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        price = float(message.text.strip())
        data = await state.get_data()
        import aiosqlite
        from database import DB_PATH
        async with aiosqlite.connect(DB_PATH) as conn:
            await conn.execute(
                "INSERT INTO properties(name, description, price) VALUES(?,?,?)",
                (data["prop_name"], data["prop_desc"], price)
            )
            await conn.commit()
        await db.log_admin_action(message.from_user.id, "property_add", details=f"name={data['prop_name']}")
        await message.answer(f"✅ Имущество «{data['prop_name']}» добавлено.")
    except ValueError:
        await message.answer("Некорректная цена.")
    await state.clear()


@router.callback_query(F.data == "adm_sys_prices")
async def adm_sys_prices(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    import config
    await callback.message.edit_text(
        f"💸 <b>Текущие цены услуг</b>\n\n"
        f"📺 Телевизор: {config.SERVICE_TV_PER_HOUR}/час\n"
        f"📱 Телефон: {config.SERVICE_PHONE_PER_HOUR}/час\n"
        f"💧 Вода: {config.SERVICE_WATER_PER_GLASS}/стакан\n"
        f"💡 Свет: {config.SERVICE_LIGHT_PER_DAY}/день\n"
        f"🔥 Тепло: {config.SERVICE_HEAT_PER_DAY}/день\n\n"
        f"Для изменения цен отредактируйте config.py и перезапустите бота.",
        parse_mode="HTML",
        reply_markup=admin_system_kb()
    )


# ── Transactions lookup ────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_log_txs")
async def adm_log_txs_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.tx_lookup_id)
    await callback.message.answer("Введите ID пользователя для просмотра транзакций:")
    await callback.answer()


@router.message(AdminStates.tx_lookup_id)
async def adm_log_txs_show(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    try:
        uid = int(message.text.strip())
    except ValueError:
        await message.answer("Некорректный ID.")
        await state.clear()
        return

    txs = await db.get_user_transactions(uid, limit=20)
    balance = await db.get_balance(uid)

    if not txs:
        await message.answer(f"У пользователя {uid} нет транзакций.")
        await state.clear()
        return

    lines = [f"💳 <b>Транзакции пользователя {uid}</b>\nБаланс: <b>{balance:.0f} монет</b>\n"]
    for tx in txs:
        sign = "➕" if tx["amount"] > 0 else "➖"
        lines.append(
            f"{sign} {abs(tx['amount']):.0f} — {tx['description']} "
            f"<i>[{tx['created_at'][:16]}]</i>"
        )

    await message.answer("\n".join(lines), parse_mode="HTML")
    await state.clear()


# ── Groups management ──────────────────────────────────────────────────────

@router.callback_query(F.data == "adm_groups")
async def adm_groups(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text(
        "👥 <b>Управление группами</b>",
        parse_mode="HTML",
        reply_markup=admin_groups_kb()
    )


@router.callback_query(F.data == "adm_groups_list")
async def adm_groups_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    groups = await db.get_all_groups()
    if not groups:
        await callback.message.edit_text(
            "Бот ещё не добавлен ни в одну группу.",
            reply_markup=admin_groups_kb()
        )
        return
    lines = ["👥 <b>Группы с ботом:</b>\n"]
    for g in groups:
        lines.append(f"• {g['title']} (ID: <code>{g['chat_id']}</code>)")
    await callback.message.edit_text(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=admin_groups_kb()
    )


@router.callback_query(F.data == "adm_groups_broadcast")
async def adm_groups_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.group_broadcast_text)
    await callback.message.answer("📢 Введите текст объявления для всех групп:")
    await callback.answer()


@router.message(AdminStates.group_broadcast_text)
async def adm_groups_broadcast_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    text = message.text.strip()
    groups = await db.get_all_groups()
    sent = 0
    for group in groups:
        try:
            await message.bot.send_message(
                group["chat_id"],
                f"{STATE_EMOJI} <b>{STATE_NAME}</b>\n\n{text}",
                parse_mode="HTML"
            )
            sent += 1
        except Exception:
            pass
    await db.log_admin_action(message.from_user.id, "group_broadcast", details=f"sent_to={sent}_groups")
    await message.answer(f"✅ Объявление отправлено в {sent} групп(ы).")
    await state.clear()


# ── Proof queue (purchase confirmations) ──────────────────────────────────

@router.callback_query(F.data == "adm_proofs")
async def adm_proofs(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    proofs = await db.get_pending_proofs()
    if not proofs:
        await callback.message.edit_text("🧾 Очередь доказательств пуста.", reply_markup=admin_main_kb())
        return
    await callback.message.edit_text(f"🧾 Доказательств на проверке: <b>{len(proofs)}</b>", parse_mode="HTML")
    proof = proofs[0]
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ OK", callback_data=f"adm_proof_ok_{proof['id']}"),
        InlineKeyboardButton(text="❌ Нарушение", callback_data=f"adm_proof_bad_{proof['id']}_{proof['user_id']}"),
    ]])
    await callback.message.answer_photo(
        proof["file_id"],
        caption=(
            f"🧾 Доказательство #{proof['id']}\n"
            f"👤 {proof['full_name']} (ID: {proof['user_id']})\n"
            f"📋 Тип: {proof['action_type']}\n"
            f"📝 {proof['description']}"
        ),
        reply_markup=kb
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_proof_ok_"))
async def adm_proof_ok(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    proof_id = int(callback.data.split("_")[3])
    await db.update_proof_status(proof_id, "approved")
    await callback.message.edit_caption(caption=f"✅ Доказательство #{proof_id} принято.")
    await callback.answer("Принято!")


@router.callback_query(F.data.startswith("adm_proof_bad_"))
async def adm_proof_bad(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    parts = callback.data.split("_")
    proof_id = int(parts[3])
    user_id = int(parts[4])
    await db.update_proof_status(proof_id, "rejected")
    # Issue automatic penalty
    penalty = 50
    await db.add_penalty(user_id, "Нарушение: поддельное доказательство", penalty)
    await db.update_balance(user_id, -penalty, "penalty", "Штраф: поддельное доказательство")
    await callback.message.edit_caption(caption=f"❌ Доказательство #{proof_id} отклонено. Штраф {penalty} монет выдан.")
    try:
        await callback.bot.send_message(
            user_id,
            f"⚠️ <b>{STATE_NAME}</b>\n\nВаше доказательство было отклонено.\n"
            f"Выписан штраф: <b>{penalty} монет</b>.\nБудьте честны!",
            parse_mode="HTML"
        )
    except Exception:
        pass
    await callback.answer("Отклонено, штраф выдан.")
