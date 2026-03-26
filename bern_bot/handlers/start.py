from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
import database as db
from keyboards.user_kb import main_menu_kb
from config import STATE_NAME, STATE_EMOJI

router = Router()

WELCOME_TEXT = f"""
{STATE_EMOJI} <b>Добро пожаловать в государство Бэрн!</b>

Я — <b>{STATE_NAME}</b>, голос государства.
Вы стали полноправным гражданином нашего государства.
На вашем счету уже <b>1000 монет</b> — стартовый капитал.

━━━━━━━━━━━━━━━━━━━━━━
📜 <b>КАК РАБОТАЕТ СИСТЕМА</b>
━━━━━━━━━━━━━━━━━━━━━━

💼 <b>Работа</b> — зарабатывайте монеты:
  • Офис/школа: отправляйте фото оценок
  • Уборщик: работайте по таймеру
  • Повар: готовьте по таймеру

🔌 <b>Услуги</b> — платите за использование:
  • Телевизор: 100 монет/час
  • Телефон: 250 монет/час
  • Вода: 15 монет/стакан
  • Свет: 30 монет/день
  • Тепло: 15 монет/день

🍽 <b>Еда</b> — питайтесь честно:
  • Обычная еда: 20 монет
  • Вкусняшки: 50 монет

🏛 <b>Налоги</b> — платите вовремя

🏠 <b>Имущество</b> — участвуйте в аукционах

━━━━━━━━━━━━━━━━━━━━━━
⚖️ <b>ПРИНЦИПЫ ГОСУДАРСТВА</b>
━━━━━━━━━━━━━━━━━━━━━━

✅ Все платежи — добровольные и ручные
✅ Основа системы — <b>честность</b>
⚠️ За игнорирование обязанностей — штрафы
💪 {STATE_NAME} верит в вас и поддерживает каждого гражданина!

Используйте меню ниже для навигации 👇
"""


@router.message(CommandStart())
async def cmd_start(message: Message):
    await db.get_or_create_user(
        message.from_user.id,
        message.from_user.username or "",
        message.from_user.full_name
    )
    balance = await db.get_balance(message.from_user.id)
    await message.answer(
        WELCOME_TEXT + f"\n💰 Ваш текущий баланс: <b>{balance:.0f} монет</b>",
        parse_mode="HTML",
        reply_markup=main_menu_kb()
    )
