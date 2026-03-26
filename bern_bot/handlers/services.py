from datetime import datetime, timezone
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
from keyboards.user_kb import services_menu_kb, tv_menu_kb, phone_menu_kb
from config import (
    SERVICE_TV_PER_HOUR, SERVICE_PHONE_PER_HOUR,
    SERVICE_WATER_PER_GLASS, SERVICE_LIGHT_PER_DAY, SERVICE_HEAT_PER_DAY,
    ADMIN_ID
)

router = Router()


class ServiceProofStates(StatesGroup):
    waiting_water_proof = State()
    waiting_light_proof = State()
    waiting_heat_proof = State()


@router.message(F.text == "🔌 Услуги")
async def services_menu(message: Message):
    await message.answer("🔌 Выберите услугу:", reply_markup=services_menu_kb())


@router.callback_query(F.data == "service_menu")
async def services_menu_cb(callback: CallbackQuery):
    await callback.message.edit_text("🔌 Выберите услугу:", reply_markup=services_menu_kb())


# ── TV ─────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "service_tv")
async def tv_menu(callback: CallbackQuery):
    active = await db.get_active_service(callback.from_user.id, "tv")
    if active:
        started = active["started_at"]
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        elapsed = (datetime.now(timezone.utc) - started).total_seconds() / 3600
        cost = round(elapsed * SERVICE_TV_PER_HOUR)
        await callback.message.edit_text(
            f"📺 Телевизор включён.\n⏱ Время: {elapsed*60:.0f} мин\n💸 Накоплено: {cost} монет",
            reply_markup=tv_menu_kb(active=True)
        )
    else:
        await callback.message.edit_text(
            f"📺 <b>Телевизор</b>\n\nСтоимость: {SERVICE_TV_PER_HOUR} монет/час",
            parse_mode="HTML",
            reply_markup=tv_menu_kb(active=False)
        )


@router.callback_query(F.data == "tv_start")
async def tv_start(callback: CallbackQuery):
    existing = await db.get_active_service(callback.from_user.id, "tv")
    if existing:
        await callback.answer("Телевизор уже включён!", show_alert=True)
        return
    balance = await db.get_balance(callback.from_user.id)
    if balance < SERVICE_TV_PER_HOUR:
        await callback.answer("Недостаточно монет!", show_alert=True)
        return
    log_id = await db.start_service(callback.from_user.id, "tv")
    await callback.message.edit_text(
        "📺 Телевизор включён! Не забудьте выключить.",
        reply_markup=tv_menu_kb(active=True)
    )
    # Log for admin
    try:
        await callback.bot.send_message(
            ADMIN_ID,
            f"📺 Лог: {callback.from_user.full_name} ({callback.from_user.id}) включил телевизор. Log ID: {log_id}"
        )
    except Exception:
        pass


@router.callback_query(F.data == "tv_stop")
async def tv_stop(callback: CallbackQuery):
    active = await db.get_active_service(callback.from_user.id, "tv")
    if not active:
        await callback.answer("Телевизор не включён.", show_alert=True)
        return

    started = active["started_at"]
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    elapsed_hours = (datetime.now(timezone.utc) - started).total_seconds() / 3600
    cost = round(elapsed_hours * SERVICE_TV_PER_HOUR)

    await db.end_service(active["id"], cost)
    await db.update_balance(callback.from_user.id, -cost, "service", f"Телевизор {elapsed_hours*60:.0f} мин")

    await callback.message.edit_text(
        f"📺 Телевизор выключен.\n"
        f"⏱ Время: {elapsed_hours*60:.0f} мин\n"
        f"💸 Списано: <b>{cost} монет</b>",
        parse_mode="HTML",
        reply_markup=tv_menu_kb(active=False)
    )


# ── Phone ──────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "service_phone")
async def phone_menu(callback: CallbackQuery):
    active = await db.get_active_service(callback.from_user.id, "phone")
    if active:
        started = active["started_at"]
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        elapsed = (datetime.now(timezone.utc) - started).total_seconds() / 3600
        cost = round(elapsed * SERVICE_PHONE_PER_HOUR)
        await callback.message.edit_text(
            f"📱 Телефон включён.\n⏱ Время: {elapsed*60:.0f} мин\n💸 Накоплено: {cost} монет",
            reply_markup=phone_menu_kb(active=True)
        )
    else:
        await callback.message.edit_text(
            f"📱 <b>Телефон</b>\n\nСтоимость: {SERVICE_PHONE_PER_HOUR} монет/час",
            parse_mode="HTML",
            reply_markup=phone_menu_kb(active=False)
        )


@router.callback_query(F.data == "phone_start")
async def phone_start(callback: CallbackQuery):
    existing = await db.get_active_service(callback.from_user.id, "phone")
    if existing:
        await callback.answer("Телефон уже включён!", show_alert=True)
        return
    balance = await db.get_balance(callback.from_user.id)
    if balance < SERVICE_PHONE_PER_HOUR:
        await callback.answer("Недостаточно монет!", show_alert=True)
        return
    log_id = await db.start_service(callback.from_user.id, "phone")
    await callback.message.edit_text(
        "📱 Телефон включён! Не забудьте выключить.",
        reply_markup=phone_menu_kb(active=True)
    )
    try:
        await callback.bot.send_message(
            ADMIN_ID,
            f"📱 Лог: {callback.from_user.full_name} ({callback.from_user.id}) включил телефон. Log ID: {log_id}"
        )
    except Exception:
        pass


@router.callback_query(F.data == "phone_stop")
async def phone_stop(callback: CallbackQuery):
    active = await db.get_active_service(callback.from_user.id, "phone")
    if not active:
        await callback.answer("Телефон не включён.", show_alert=True)
        return

    started = active["started_at"]
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    elapsed_hours = (datetime.now(timezone.utc) - started).total_seconds() / 3600
    cost = round(elapsed_hours * SERVICE_PHONE_PER_HOUR)

    await db.end_service(active["id"], cost)
    await db.update_balance(callback.from_user.id, -cost, "service", f"Телефон {elapsed_hours*60:.0f} мин")

    await callback.message.edit_text(
        f"📱 Телефон выключен.\n"
        f"⏱ Время: {elapsed_hours*60:.0f} мин\n"
        f"💸 Списано: <b>{cost} монет</b>",
        parse_mode="HTML",
        reply_markup=phone_menu_kb(active=False)
    )


# ── Water / Light / Heat ───────────────────────────────────────────────────

@router.callback_query(F.data == "service_water")
async def service_water(callback: CallbackQuery, state: FSMContext):
    balance = await db.get_balance(callback.from_user.id)
    if balance < SERVICE_WATER_PER_GLASS:
        await callback.answer("Недостаточно монет!", show_alert=True)
        return
    await state.set_state(ServiceProofStates.waiting_water_proof)
    await callback.message.answer(
        f"💧 Отправьте фото стакана воды как подтверждение.\nСтоимость: {SERVICE_WATER_PER_GLASS} монет."
    )
    await callback.answer()


@router.message(ServiceProofStates.waiting_water_proof, F.photo)
async def water_proof(message: Message, state: FSMContext):
    await db.update_balance(message.from_user.id, -SERVICE_WATER_PER_GLASS, "service", "Вода (1 стакан)")
    new_balance = await db.get_balance(message.from_user.id)
    await db.add_proof(message.from_user.id, message.photo[-1].file_id, "water", "Вода 1 стакан")
    await message.answer(f"💧 Оплачено! -{SERVICE_WATER_PER_GLASS} монет. Баланс: <b>{new_balance:.0f}</b>", parse_mode="HTML")
    await state.clear()


@router.message(ServiceProofStates.waiting_water_proof)
async def water_proof_wrong(message: Message):
    await message.answer("📸 Отправьте фото стакана воды.")


@router.callback_query(F.data == "service_light")
async def service_light(callback: CallbackQuery, state: FSMContext):
    balance = await db.get_balance(callback.from_user.id)
    if balance < SERVICE_LIGHT_PER_DAY:
        await callback.answer("Недостаточно монет!", show_alert=True)
        return
    await state.set_state(ServiceProofStates.waiting_light_proof)
    await callback.message.answer(
        f"💡 Отправьте фото включённого света как подтверждение.\nСтоимость: {SERVICE_LIGHT_PER_DAY} монет/день."
    )
    await callback.answer()


@router.message(ServiceProofStates.waiting_light_proof, F.photo)
async def light_proof(message: Message, state: FSMContext):
    await db.update_balance(message.from_user.id, -SERVICE_LIGHT_PER_DAY, "service", "Свет (1 день)")
    new_balance = await db.get_balance(message.from_user.id)
    await db.add_proof(message.from_user.id, message.photo[-1].file_id, "light", "Свет 1 день")
    await message.answer(f"💡 Оплачено! -{SERVICE_LIGHT_PER_DAY} монет. Баланс: <b>{new_balance:.0f}</b>", parse_mode="HTML")
    await state.clear()


@router.message(ServiceProofStates.waiting_light_proof)
async def light_proof_wrong(message: Message):
    await message.answer("📸 Отправьте фото включённого света.")


@router.callback_query(F.data == "service_heat")
async def service_heat(callback: CallbackQuery, state: FSMContext):
    balance = await db.get_balance(callback.from_user.id)
    if balance < SERVICE_HEAT_PER_DAY:
        await callback.answer("Недостаточно монет!", show_alert=True)
        return
    await state.set_state(ServiceProofStates.waiting_heat_proof)
    await callback.message.answer(
        f"🔥 Отправьте фото как подтверждение использования тепла.\nСтоимость: {SERVICE_HEAT_PER_DAY} монет/день."
    )
    await callback.answer()


@router.message(ServiceProofStates.waiting_heat_proof, F.photo)
async def heat_proof(message: Message, state: FSMContext):
    await db.update_balance(message.from_user.id, -SERVICE_HEAT_PER_DAY, "service", "Тепло (1 день)")
    new_balance = await db.get_balance(message.from_user.id)
    await db.add_proof(message.from_user.id, message.photo[-1].file_id, "heat", "Тепло 1 день")
    await message.answer(f"🔥 Оплачено! -{SERVICE_HEAT_PER_DAY} монет. Баланс: <b>{new_balance:.0f}</b>", parse_mode="HTML")
    await state.clear()


@router.message(ServiceProofStates.waiting_heat_proof)
async def heat_proof_wrong(message: Message):
    await message.answer("📸 Отправьте фото подтверждения.")
