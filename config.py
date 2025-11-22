import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
API_URL = os.getenv('API_URL')  # URL твоего API
ADMIN_ID = os.getenv('ADMIN_ID')  # Твой ID в Telegram для тестирования