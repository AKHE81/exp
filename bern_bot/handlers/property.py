from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
from keyboards.user_kb import auctions_kb, auction_bid_kb

router = Router()


class AuctionStates(StatesGroup):
    waiting_bid = State()


@router.message(F.text == "🏠 Имущество")
async def property_menu(message: Message):
    auctions = await db.get_active_auctions()
    if not auctions:
        await message.answer(
            "🏠 <b>Имущество и аукционы</b>\n\nАктивных аукционов пока нет.\nСледите за объявлениями от государства!",
            parse_mode="HTML"
        )
        return
    await message.answer(
        "🏠 <b>Активные аукционы</b>\n\nВыберите лот для участия:",
        parse_mode="HTML",
        reply_markup=auctions_kb(auctions)
    )


@router.callback_query(F.data == "property_menu")
async def property_menu_cb(callback: CallbackQuery):
    auctions = await db.get_active_auctions()
    if not auctions:
        await callback.message.edit_text(
            "🏠 Активных аукционов пока нет.",
        )
        return
    await callback.message.edit_text(
        "🏠 <b>Активные аукционы</b>:",
        parse_mode="HTML",
        reply_markup=auctions_kb(auctions)
    )


@router.callback_query(F.data.startswith("auction_view_"))
async def auction_view(callback: CallbackQuery):
    auction_id = int(callback.data.split("_")[2])
    auction = await db.get_auction(auction_id)
    if not auction:
        await callback.answer("Аукцион не найден.", show_alert=True)
        return

    bidder_text = "нет ставок"
    if auction["current_bidder"]:
        bidder_text = f"ID {auction['current_bidder']}"

    await callback.message.edit_text(
        f"🏷 <b>{auction['item_name']}</b>\n\n"
        f"📝 {auction['description']}\n\n"
        f"💰 Стартовая цена: {auction['start_price']} монет\n"
        f"📈 Текущая ставка: <b>{auction['current_price']} монет</b>\n"
        f"👤 Лидер: {bidder_text}",
        parse_mode="HTML",
        reply_markup=auction_bid_kb(auction_id)
    )


@router.callback_query(F.data.startswith("auction_bid_"))
async def auction_bid_request(callback: CallbackQuery, state: FSMContext):
    auction_id = int(callback.data.split("_")[2])
    auction = await db.get_auction(auction_id)
    if not auction:
        await callback.answer("Аукцион не найден.", show_alert=True)
        return

    await state.set_state(AuctionStates.waiting_bid)
    await state.update_data(auction_id=auction_id, min_bid=float(auction["current_price"]) + 1)
    await callback.message.answer(
        f"💸 Введите вашу ставку.\n"
        f"Минимальная ставка: <b>{float(auction['current_price']) + 1:.0f} монет</b>",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(AuctionStates.waiting_bid)
async def auction_bid_submit(message: Message, state: FSMContext):
    data = await state.get_data()
    auction_id = data["auction_id"]
    min_bid = data["min_bid"]

    try:
        bid = float(message.text.strip())
    except ValueError:
        await message.answer("Введите корректную сумму.")
        return

    if bid < min_bid:
        await message.answer(f"Ставка должна быть не менее {min_bid:.0f} монет.")
        return

    balance = await db.get_balance(message.from_user.id)
    if balance < bid:
        await message.answer(f"Недостаточно монет! Ваш баланс: {balance:.0f}")
        await state.clear()
        return

    await db.place_bid(auction_id, message.from_user.id, bid)
    auction = await db.get_auction(auction_id)

    await message.answer(
        f"✅ Ставка <b>{bid:.0f} монет</b> принята!\n"
        f"Вы лидируете в аукционе «{auction['item_name']}».",
        parse_mode="HTML"
    )
    await state.clear()
