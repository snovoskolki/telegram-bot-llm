import os
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = "8594941035:AAEcIITvgaTchUVRc-lySXHWyngRT4EKY7U"
OPENROUTER_API_KEY = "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"
MODEL = "openrouter/auto"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

dialog_history = {}


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привет! Я Telegram-бот с AI. Напиши мне вопрос, и я отвечу."
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Команды:\n/start — начать\n/help — помощь\n\nПросто напиши сообщение, и я отправлю его в AI."
    )


@dp.message()
async def ai_answer(message: Message):
    user_id = message.from_user.id
    user_text = message.text

    if user_id not in dialog_history:
        dialog_history[user_id] = [
            {"role": "system", "content": "Ты полезный Telegram-ассистент. Отвечай кратко и понятно."}
        ]

    dialog_history[user_id].append({"role": "user", "content": user_text})

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=dialog_history[user_id],
        )

        answer = response.choices[0].message.content

        dialog_history[user_id].append({"role": "assistant", "content": answer})

        await message.answer(answer)

    except Exception as e:
        await message.answer(f"Ошибка: {e}")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
