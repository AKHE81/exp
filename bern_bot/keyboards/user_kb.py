from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def main_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💰 Баланс"), KeyboardButton(text="💼 Работа")],
            [KeyboardButton(text="🔌 Услуги"), KeyboardButton(text="🍽 Еда")],
            [KeyboardButton(text="🏛 Налоги"), KeyboardButton(text="🏠 Имущество")],
            [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="👤 Профиль")],
            [KeyboardButton(text="🏦 Банк"), KeyboardButton(text="📈 Биржа")],
        ],
        resize_keyboard=True
    )


def work_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏫 Офис (школа)", callback_data="work_office")],
        [InlineKeyboardButton(text="🧹 Уборщик", callback_data="work_cleaner")],
        [InlineKeyboardButton(text="👨‍🍳 Повар", callback_data="work_cook")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")],
    ])


def office_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📸 Отправить оценку (5)", callback_data="office_grade5")],
        [InlineKeyboardButton(text="📝 Тест недели (+250)", callback_data="office_weekly_test")],
        [InlineKeyboardButton(text="⭐ Старший: 10 баллов (+150)", callback_data="office_senior_points")],
        [InlineKeyboardButton(text="📋 Старший: тест (+500)", callback_data="office_senior_test")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="work_menu")],
    ])


def cleaner_menu_kb(active: bool = False) -> InlineKeyboardMarkup:
    if active:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🛑 Закончить уборку", callback_data="cleaner_stop")],
        ])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ Начать уборку", callback_data="cleaner_start")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="work_menu")],
    ])


def cook_menu_kb(active: bool = False) -> InlineKeyboardMarkup:
    if active:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🛑 Закончить готовку", callback_data="cook_stop")],
        ])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ Начать готовку", callback_data="cook_start")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="work_menu")],
    ])


def services_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📺 Телевизор (100/час)", callback_data="service_tv")],
        [InlineKeyboardButton(text="📱 Телефон (250/час)", callback_data="service_phone")],
        [InlineKeyboardButton(text="💧 Вода (15/стакан)", callback_data="service_water")],
        [InlineKeyboardButton(text="💡 Свет (30/день)", callback_data="service_light")],
        [InlineKeyboardButton(text="🔥 Тепло (15/день)", callback_data="service_heat")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")],
    ])


def tv_menu_kb(active: bool = False) -> InlineKeyboardMarkup:
    if active:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📺 Выключить телевизор", callback_data="tv_stop")],
        ])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📺 Включить телевизор", callback_data="tv_start")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="service_menu")],
    ])


def phone_menu_kb(active: bool = False) -> InlineKeyboardMarkup:
    if active:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📱 Выключить телефон", callback_data="phone_stop")],
        ])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📱 Включить телефон", callback_data="phone_start")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="service_menu")],
    ])


def food_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🍽 Обычная еда (-20)", callback_data="food_regular")],
        [InlineKeyboardButton(text="🍰 Вкусняшка (-50)", callback_data="food_treat")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")],
    ])


def auctions_kb(auctions: list) -> InlineKeyboardMarkup:
    buttons = []
    for a in auctions:
        buttons.append([InlineKeyboardButton(
            text=f"🏷 {a['item_name']} — {a['current_price']} монет",
            callback_data=f"auction_view_{a['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def auction_bid_kb(auction_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Сделать ставку", callback_data=f"auction_bid_{auction_id}")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="property_menu")],
    ])
