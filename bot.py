import asyncio
import json
import os
import random
import re
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message

# Твой токен от @BotFather
TOKEN = "9087063896:AAGWoWpLJwAkdtco-bOSJrIIynu_ufS_Tl0"
STATS_FILE = "chat_counts.json"
USERS_FILE = "chat_users.json"

bot = Bot(token=TOKEN)
dp = Dispatcher()


def load_json(filename: str) -> dict:
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception as e:
            print(f"Не удалось прочитать {filename}, создаю заново: {e}")
    return {}


def save_json(filename: str, data: dict) -> None:
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception as e:
        print(f"Ошибка сохранения {filename}: {e}")


counts = load_json(STATS_FILE)
chat_users = load_json(USERS_FILE)


def normalize_text(raw: str) -> str:
    # Убираем знаки препинания и лишние пробелы, переводим в нижний регистр
    cleaned = re.sub(r"[^\w\s]", " ", raw.lower())
    return " ".join(cleaned.split())


@dp.message(F.chat.type.in_({"group", "supergroup"}))
async def handle_group_message(message: Message):
    if not message.from_user or message.from_user.is_bot:
        return

    chat_id = str(message.chat.id)
    user_id = str(message.from_user.id)
    text = normalize_text(message.text or "")

    # Считаем сообщение
    counts[chat_id] = counts.get(chat_id, 0) + 1
    save_json(STATS_FILE, counts)

    # Запоминаем участника
    display_name = (
        f"@{message.from_user.username}"
        if message.from_user.username
        else (message.from_user.first_name or "кто-то")
    )
    if chat_id not in chat_users or not isinstance(chat_users[chat_id], dict):
        chat_users[chat_id] = {}
    chat_users[chat_id][user_id] = display_name
    save_json(USERS_FILE, chat_users)

    # Команда "скок соо"
    if "скок соо" in text:
        await message.reply(f"Сообщений в чате: {counts[chat_id]}")

    # Команда "соо бот кто лучше"
    elif "соо бот кто лучше" in text:
        options = ["ты", "я"]
        users_in_chat = list(chat_users[chat_id].values())
        if users_in_chat:
            options.append(random.choice(users_in_chat))
        await message.reply(random.choice(options))


async def main():
    print("Бот запущен! Можешь проверять в чате.")
    while True:
        try:
            await dp.start_polling(bot)
        except Exception as e:
            print(f"Сбой сети: {e}. Перезапускаю через 5 секунд...")
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())
