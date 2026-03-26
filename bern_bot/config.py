import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))

# Starting balance
START_BALANCE = 1000

# Work rewards
WORK_OFFICE_GRADE_5 = 70
WORK_OFFICE_WEEKLY_TEST = 250
WORK_SENIOR_PER_10_POINTS = 150
WORK_SENIOR_TEST = 500
WORK_CLEANER_PER_MINUTE = 1  # 10 coins per 10 min
WORK_COOK_PER_MINUTE = 1

# Service prices
SERVICE_TV_PER_HOUR = 100
SERVICE_PHONE_PER_HOUR = 250
SERVICE_WATER_PER_GLASS = 15
SERVICE_LIGHT_PER_DAY = 30
SERVICE_HEAT_PER_DAY = 15

# Food prices
FOOD_REGULAR = 20
FOOD_TREAT = 50

# Penalty
PENALTY_WARNING_THRESHOLD = 1  # warnings before penalty
PENALTY_AMOUNT = 50

# Bank & exchange links
BANK_URL = "https://bank.bern-state.example.com"
ABDAQ_URL = "https://abdaq.bern-state.example.com"

# Bot identity
STATE_NAME = "Оракул"
STATE_EMOJI = "🔮"
