from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def admin_main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Управление балансом", callback_data="adm_balance")],
        [InlineKeyboardButton(text="📸 Проверка фото", callback_data="adm_photos")],
        [InlineKeyboardButton(text="🧾 Доказательства покупок", callback_data="adm_proofs")],
        [InlineKeyboardButton(text="📊 Логи и статистика", callback_data="adm_logs")],
        [InlineKeyboardButton(text="🏠 Аукционы", callback_data="adm_auctions")],
        [InlineKeyboardButton(text="📢 Сообщение от государства", callback_data="adm_broadcast")],
        [InlineKeyboardButton(text="👥 Группы", callback_data="adm_groups")],
        [InlineKeyboardButton(text="⚙️ Управление системой", callback_data="adm_system")],
    ])


def admin_balance_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Выдать деньги", callback_data="adm_bal_add")],
        [InlineKeyboardButton(text="➖ Снять деньги", callback_data="adm_bal_remove")],
        [InlineKeyboardButton(text="🔧 Установить баланс", callback_data="adm_bal_set")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="adm_main")],
    ])


def admin_photo_kb(photo_id: int, user_id: int, work_type: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"adm_photo_approve_{photo_id}_{user_id}_{work_type}"),
            InlineKeyboardButton(text="❌ Отклонить", callback_data=f"adm_photo_reject_{photo_id}_{user_id}"),
        ],
        [InlineKeyboardButton(text="◀️ К списку", callback_data="adm_photos")],
    ])


def admin_auctions_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Создать аукцион", callback_data="adm_auction_create")],
        [InlineKeyboardButton(text="📋 Активные аукционы", callback_data="adm_auction_list")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="adm_main")],
    ])


def admin_auction_close_kb(auction_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔒 Завершить аукцион", callback_data=f"adm_auction_close_{auction_id}")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="adm_auction_list")],
    ])


def admin_system_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Изменить цены услуг", callback_data="adm_sys_prices")],
        [InlineKeyboardButton(text="⚠️ Выдать штраф", callback_data="adm_sys_penalty")],
        [InlineKeyboardButton(text="🏠 Добавить имущество", callback_data="adm_sys_property")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="adm_main")],
    ])


def admin_logs_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📈 Рейтинг балансов", callback_data="adm_log_balances")],
        [InlineKeyboardButton(text="🔍 Транзакции игрока", callback_data="adm_log_txs")],
        [InlineKeyboardButton(text="📜 История действий", callback_data="adm_log_history")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="adm_main")],
    ])


def admin_groups_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Список групп", callback_data="adm_groups_list")],
        [InlineKeyboardButton(text="📢 Объявление в все группы", callback_data="adm_groups_broadcast")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="adm_main")],
    ])
