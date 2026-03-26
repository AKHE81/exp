from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
from keyboards.user_kb import food_menu_kb
from config import FOOD_REGULAR, FOOD_TREAT, ADMIN_ID, STATE_NAME, STATE_EMOJI

router = Router()


class FoodStates(StatesGroup):
    waiting_treat_photo = State()
    waiting_regular_proof = State()


@router.message(F.text == "🍽 Еда")
async def food_menu(message: Message):
    balance = await db.get_balance(message.from_user.id)
    await message.answer(
        f"🍽 <b>Меню</b>\n\nВаш баланс: <b>{balance:.0f} монет</b>",
        parse_mode="HTML",
        reply_markup=food_menu_kb()
    )


@router.callback_query(F.data == "food_regular")
async def food_regular(callback: CallbackQuery, state: FSMContext):
    balance = await db.get_balance(callback.from_user.id)
    if balance < FOOD_REGULAR:
        await callback.answer("Недостаточно монет на обычную еду!", show_alert=True)
        return
    await state.set_state(FoodStates.waiting_regular_proof)
    await callback.message.answer(
        f"🍽 Отправьте фото вашей еды как подтверждение.\nСтоимость: {FOOD_REGULAR} монет."
    )
    await callback.answer()


@router.message(FoodStates.waiting_regular_proof, F.photo)
async def food_regular_proof(message: Message, state: FSMContext):
    balance = await db.get_balance(message.from_user.id)
    if balance < FOOD_REGULAR:
        await message.answer("Недостаточно монет!")
        await state.clear()
        return
    file_id = message.photo[-1].file_id
    await db.add_proof(message.from_user.id, file_id, "food_regular", "Обычная еда")
    await db.update_balance(message.from_user.id, -FOOD_REGULAR, "food", "Обычная еда")
    new_balance = await db.get_balance(message.from_user.id)
    await message.answer(
        f"🍽 Приятного аппетита! Списано {FOOD_REGULAR} монет.\nБаланс: <b>{new_balance:.0f} монет</b>",
        parse_mode="HTML"
    )
    await state.clear()
    try:
        await message.bot.send_photo(ADMIN_ID, file_id,
            caption=f"🍽 Доказательство еды\n{message.from_user.full_name} ({message.from_user.id})\n-{FOOD_REGULAR} монет")
    except Exception:
        pass


@router.message(FoodStates.waiting_regular_proof)
async def food_regular_proof_wrong(message: Message):
    await message.answer("📸 Пожалуйста, отправьте фото еды.")


@router.callback_query(F.data == "food_treat")
async def food_treat_request(callback: CallbackQuery, state: FSMContext):
    balance = await db.get_balance(callback.from_user.id)
    if balance < FOOD_TREAT:
        await callback.answer("Недостаточно монет на вкусняшку!", show_alert=True)
        return
    await state.set_state(FoodStates.waiting_treat_photo)
    await callback.message.answer(
        f"🍰 Отправьте фото вкусняшки для подтверждения.\nСтоимость: {FOOD_TREAT} монет."
    )
    await callback.answer()


@router.message(FoodStates.waiting_treat_photo, F.photo)
async def food_treat_photo(message: Message, state: FSMContext):
    balance = await db.get_balance(message.from_user.id)
    if balance < FOOD_TREAT:
        await message.answer("Недостаточно монет!")
        await state.clear()
        return
    file_id = message.photo[-1].file_id
    await db.add_proof(message.from_user.id, file_id, "food_treat", "Вкусняшка")
    await db.update_balance(message.from_user.id, -FOOD_TREAT, "food", "Вкусняшка")
    new_balance = await db.get_balance(message.from_user.id)
    await message.answer(
        f"🍰 Наслаждайтесь! Списано {FOOD_TREAT} монет.\nБаланс: <b>{new_balance:.0f} монет</b>",
        parse_mode="HTML"
    )
    await state.clear()
    try:
        await message.bot.send_photo(ADMIN_ID, file_id,
            caption=f"🍰 Доказательство вкусняшки\n{message.from_user.full_name} ({message.from_user.id})\n-{FOOD_TREAT} монет")
    except Exception:
        pass


@router.message(FoodStates.waiting_treat_photo)
async def food_treat_wrong(message: Message):
    await message.answer("📸 Пожалуйста, отправьте фото вкусняшки.")
