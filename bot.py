import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
import aiohttp
import json
from datetime import datetime

from config import BOT_TOKEN, API_URL, ADMIN_ID

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


class Task:
    def __init__(self, task_text, date):
        self.task_text = task_text
        self.date = date

    def __str__(self):
        return f"📋 {self.task_text}\n📅 Срок: {self.date}"


async def fetch_all_tasks_from_api():
    """Функция для получения ВСЕХ задач из API"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(API_URL) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"Получены данные из API: {data}")
                    return data
                else:
                    logger.error(f"Ошибка API: {response.status}")
                    return None
    except Exception as e:
        logger.error(f"Ошибка при получении задач: {e}")
        return None


@dp.message(Command("clear"))
async def cmd_clear(message: Message):
    """Очистить локальный кеш (если используется)"""
    # Если у тебя был кеш в tasks_storage - очищаем его
    # Но в текущей версии мы не храним задачи локально

    await message.answer("🔄 Локальный кеш очищен. Используйте /tasks для загрузки свежих данных из API")
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🤖 Привет! Я бот для управления задачами.\n\n"
        "Команды:\n"
        "/tasks - показать все задачи из API\n"
        "/update - обновить задачи из API"
    )


@dp.message(Command("tasks"))
async def cmd_tasks(message: Message):
    """Показать все задачи из API"""
    await message.answer("🔄 Загружаю задачи из API...")

    tasks_data = await fetch_all_tasks_from_api()

    if not tasks_data:
        await message.answer("❌ Не удалось загрузить задачи из API")
        return

    if not tasks_data:
        await message.answer("📭 В API нет задач")
        return

    tasks_text = "📋 Все задачи из API:\n\n"

    for i, task_data in enumerate(tasks_data, 1):
        try:
            task = Task(
                task_text=task_data.get('task', 'Без названия'),
                date=task_data.get('date', 'Не указана')
            )
            tasks_text += f"{i}. {task}\n\n"
        except Exception as e:
            logger.error(f"Ошибка обработки задачи: {e}")
            continue

    # Разбиваем сообщение если слишком длинное
    if len(tasks_text) > 4096:
        for x in range(0, len(tasks_text), 4096):
            await message.answer(tasks_text[x:x + 4096])
    else:
        await message.answer(tasks_text)


@dp.message(Command("update"))
async def cmd_update(message: Message):
    """Обновить задачи из API"""
    tasks_data = await fetch_all_tasks_from_api()

    if not tasks_data:
        await message.answer("❌ Не удалось обновить задачи из API")
        return

    task_count = len(tasks_data)
    await message.answer(f"✅ Задачи обновлены! Получено {task_count} задач\nИспользуйте /tasks для просмотра")


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "📚 Помощь по боту:\n\n"
        "Бот получает задачи напрямую из API.\n\n"
        "Команды:\n"
        "/tasks - показать все задачи\n"
        "/update - обновить задачи\n\n"
        "API должен возвращать JSON в формате:\n"
        '[{"task": "текст", "date": "дата"}, ...]'
    )


async def auto_update_notification():
    """Автоматическое уведомление о новых задачах"""
    last_tasks_count = 0

    while True:
        try:
            tasks_data = await fetch_all_tasks_from_api()

            if tasks_data:
                current_count = len(tasks_data)

                if current_count > last_tasks_count and last_tasks_count > 0:
                    new_tasks = current_count - last_tasks_count
                    await bot.send_message(
                        ADMIN_ID,
                        f"🆕 Появились новые задачи! (+{new_tasks})\nИспользуйте /tasks для просмотра"
                    )

                last_tasks_count = current_count

            # Проверяем каждые 60 секунд
            await asyncio.sleep(60)

        except Exception as e:
            logger.error(f"Ошибка в auto_update: {e}")
            await asyncio.sleep(120)


async def main():
    """Основная функция"""
    logger.info("Starting bot...")

    # Запускаем фоновую задачу для уведомлений
    asyncio.create_task(auto_update_notification())

    # Запускаем бота
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())