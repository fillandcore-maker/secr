import asyncio
import io
import os
import pandas as pd
import requests
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

BOT_TOKEN = os.getenv("BOT_TOKEN", "9245930832:AAGvrs4Sis0KzkfX4WCzkdGrGcWGGL0eVoc")
SHEET_ID = os.getenv("SHEET_ID", "1kZr5xYURU8AcCQtkztR08qnwVIkYz12HtzEnw2GL0bk")
GID = os.getenv("GID", "0")
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

used_users: set[int] = set()


def load_data_from_sheet() -> dict[str, str]:
    response = requests.get(CSV_URL, timeout=10)
    response.raise_for_status()
    df = pd.read_csv(io.StringIO(response.text), header=None, dtype=str).fillna("")
    data: dict[str, str] = {}
    for _, row in df.iterrows():
        if len(row) >= 2:
            key = str(row.iloc[0]).strip()
            value = str(row.iloc[1]).strip()
            if key:
                data[key] = value
    return data


dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет!\n\n"
        "Напиши номер человека, который тебе выпал, и я подскажу, "
        "что бы он хотел получить в качестве подарка.\n"
        "Ввести число можно только один раз!"
    )


@dp.message(F.text)
async def handle_number(message: Message):
    user_id = message.from_user.id
    user_input = message.text.strip()

    if user_id in used_users:
        await message.answer(
            "Ты уже использовал свою попытку. Повторно вводить числа нельзя."
        )
        return

    if not user_input.isdigit():
        await message.answer(
            "Пожалуйста, введи только число, без лишних слов."
        )
        return

    try:
        data = load_data_from_sheet()
    except Exception:
        await message.answer(
            "Не удалось обновить данные из таблицы. Попробуйте чуть позже."
        )
        return

    used_users.add(user_id)

    if user_input in data:
        await message.answer(data[user_input])
    else:
        await message.answer(f"По запросу «{user_input}» ничего не найдено.")


async def main():
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())