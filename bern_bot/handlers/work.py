from datetime import datetime, timezone
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
from keyboards.user_kb import work_menu_kb, office_menu_kb, cleaner_menu_kb, cook_menu_kb
from config import (
    WORK_OFFICE_GRADE_5, WORK_OFFICE_WEEKLY_TEST,
    WORK_SENIOR_PER_10_POINTS, WORK_SENIOR_TEST,
    WORK_CLEANER_PER_MINUTE, WORK_COOK_PER_MINUTE,
    ADMIN_ID
)

router = Router()


class WorkStates(StatesGroup):
    waiting_office_photo = State()
    waiting_office_photo_type = State()


# ── Entry points ───────────────────────────────────────────────────────────

@router.message(F.text == "💼 Работа")
async def work_menu(message: Message):
    await message.answer("💼 Выберите вид работы:", reply_markup=work_menu_kb())


@router.callback_query(F.data == "work_menu")
async def work_menu_cb(callback: CallbackQuery):
    await callback.message.edit_text("💼 Выберите вид работы:", reply_markup=work_menu_kb())


# ── Office ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "work_office")
async def office_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🏫 <b>Офис (школа)</b>\n\nВыберите тип работы:",
        parse_mode="HTML",
        reply_markup=office_menu_kb()
    )


@router.callback_query(F.data.in_({"office_grade5", "office_weekly_test", "office_senior_points", "office_senior_test"}))
async def office_photo_request(callback: CallbackQuery, state: FSMContext):
    labels = {
        "office_grade5": ("оценку 5", WORK_OFFICE_GRADE_5),
        "office_weekly_test": ("тест недели", WORK_OFFICE_WEEKLY_TEST),
        "office_senior_points": ("10 баллов (старший)", WORK_SENIOR_PER_10_POINTS),
        "office_senior_test": ("тест (старший)", WORK_SENIOR_TEST),
    }
    label, reward = labels[callback.data]
    await state.set_state(WorkStates.waiting_office_photo)
    await state.update_data(work_type=callback.data, reward=reward, label=label)
    await callback.message.answer(
        f"📸 Отправьте фото подтверждения ({label}).\n"
        f"После проверки администратором вы получите <b>{reward} монет</b>.",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(WorkStates.waiting_office_photo, F.photo)
async def office_photo_received(message: Message, state: FSMContext):
    data = await state.get_data()
    work_type = data.get("work_type")
    label = data.get("label")
    file_id = message.photo[-1].file_id

    photo_id = await db.add_photo_queue(
        message.from_user.id, file_id, work_type,
        f"Работа: {label} | Пользователь: {message.from_user.full_name}"
    )

    await message.answer(
        "✅ Фото отправлено на проверку!\n"
        "Как только администратор подтвердит — монеты поступят на счёт.",
        parse_mode="HTML"
    )
    await state.clear()

    # Notify admin silently
    try:
        await message.bot.send_photo(
            ADMIN_ID,
            file_id,
            caption=f"📸 Новое фото на проверку\n"
                    f"ID: {photo_id} | Тип: {label}\n"
                    f"От: {message.from_user.full_name} ({message.from_user.id})"
        )
    except Exception:
        pass


@router.message(WorkStates.waiting_office_photo)
async def office_photo_wrong(message: Message):
    await message.answer("📸 Пожалуйста, отправьте именно фото.")


# ── Cleaner ────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "work_cleaner")
async def cleaner_menu(callback: CallbackQuery):
    active = await db.get_active_work(callback.from_user.id, "cleaner")
    if active:
        started = active["started_at"]
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        elapsed = int((datetime.now(timezone.utc) - started).total_seconds() // 60)
        await callback.message.edit_text(
            f"🧹 Уборка идёт уже <b>{elapsed} мин</b>.\nЗаработано: ~{elapsed * WORK_CLEANER_PER_MINUTE} монет",
            parse_mode="HTML",
            reply_markup=cleaner_menu_kb(active=True)
        )
    else:
        await callback.message.edit_text(
            "🧹 <b>Уборщик</b>\n\n10 минут = 10 монет",
            parse_mode="HTML",
            reply_markup=cleaner_menu_kb(active=False)
        )


@router.callback_query(F.data == "cleaner_start")
async def cleaner_start(callback: CallbackQuery):
    existing = await db.get_active_work(callback.from_user.id, "cleaner")
    if existing:
        await callback.answer("Уборка уже идёт!", show_alert=True)
        return
    await db.start_work(callback.from_user.id, "cleaner")
    await callback.message.edit_text(
        "🧹 Уборка началась! Нажмите «Закончить» когда завершите.",
        reply_markup=cleaner_menu_kb(active=True)
    )


@router.callback_query(F.data == "cleaner_stop")
async def cleaner_stop(callback: CallbackQuery):
    active = await db.get_active_work(callback.from_user.id, "cleaner")
    if not active:
        await callback.answer("Активной уборки нет.", show_alert=True)
        return

    started = active["started_at"]
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    elapsed_minutes = (datetime.now(timezone.utc) - started).total_seconds() / 60
    earned = round(elapsed_minutes * WORK_CLEANER_PER_MINUTE)

    await db.end_work(active["id"], earned)
    await db.update_balance(callback.from_user.id, earned, "work", f"Уборка {elapsed_minutes:.0f} мин")

    await callback.message.edit_text(
        f"✅ Уборка завершена!\n"
        f"⏱ Время: {elapsed_minutes:.0f} мин\n"
        f"💰 Заработано: <b>{earned} монет</b>",
        parse_mode="HTML",
        reply_markup=cleaner_menu_kb(active=False)
    )


# ── Cook ───────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "work_cook")
async def cook_menu(callback: CallbackQuery):
    active = await db.get_active_work(callback.from_user.id, "cook")
    if active:
        started = active["started_at"]
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        elapsed = int((datetime.now(timezone.utc) - started).total_seconds() // 60)
        await callback.message.edit_text(
            f"👨‍🍳 Готовка идёт уже <b>{elapsed} мин</b>.\nЗаработано: ~{elapsed * WORK_COOK_PER_MINUTE} монет",
            parse_mode="HTML",
            reply_markup=cook_menu_kb(active=True)
        )
    else:
        await callback.message.edit_text(
            "👨‍🍳 <b>Повар</b>\n\n10 минут = 10 монет",
            parse_mode="HTML",
            reply_markup=cook_menu_kb(active=False)
        )


@router.callback_query(F.data == "cook_start")
async def cook_start(callback: CallbackQuery):
    existing = await db.get_active_work(callback.from_user.id, "cook")
    if existing:
        await callback.answer("Готовка уже идёт!", show_alert=True)
        return
    await db.start_work(callback.from_user.id, "cook")
    await callback.message.edit_text(
        "👨‍🍳 Готовка началась! Нажмите «Закончить» когда завершите.",
        reply_markup=cook_menu_kb(active=True)
    )


@router.callback_query(F.data == "cook_stop")
async def cook_stop(callback: CallbackQuery):
    active = await db.get_active_work(callback.from_user.id, "cook")
    if not active:
        await callback.answer("Активной готовки нет.", show_alert=True)
        return

    started = active["started_at"]
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    elapsed_minutes = (datetime.now(timezone.utc) - started).total_seconds() / 60
    earned = round(elapsed_minutes * WORK_COOK_PER_MINUTE)

    await db.end_work(active["id"], earned)
    await db.update_balance(callback.from_user.id, earned, "work", f"Готовка {elapsed_minutes:.0f} мин")

    await callback.message.edit_text(
        f"✅ Готовка завершена!\n"
        f"⏱ Время: {elapsed_minutes:.0f} мин\n"
        f"💰 Заработано: <b>{earned} монет</b>",
        parse_mode="HTML",
        reply_markup=cook_menu_kb(active=False)
    )
