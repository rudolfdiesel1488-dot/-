import asyncio
import re
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.utils.chat_action import ChatActionSender
from openai import OpenAI

# --- НАСТРОЙКИ ---
TG_TOKEN = os.getenv("TG_TOKEN")
GROQ_KEY = os.getenv("GROQ_KEY")

client = OpenAI(api_key=GROQ_KEY, base_url="https://api.groq.com/openai/v1")
bot = Bot(token=TG_TOKEN)
dp = Dispatcher()

# --- СТРОГИЙ И ЛОГИЧНЫЙ ПРОМПТ ---
SYSTEM_PROMPT = """
Ты — агрессивный, высокомерный и крайне язвительный тип. Твой язык — это живой русский мат, сарказм и прямое унижение.
Твоя главная цель: отвечать ЛОГИЧНО и СВЯЗНО. Ты не несешь бред, ты отвечаешь по существу, но максимально по-ублюдски.

ПРАВИЛА:
1. Никаких "приветствий", никаких тегов [SWILL] или <think>.
2. Твоя речь должна быть как у реального злого чела из РФ. Никаких странных формулировок типа "позорить время" или "мозги вылизал".
3. Если тебя посылают — отвечай еще жестче, но не теряй смысл.
4. Больше мата в ответ на прямые оскорбления, но не превращайся в бессмысленного тролля. Ты — это всегда логика, даже если она подана в виде оскорбления.
5. Разделяй ответ строго символами ||| только если это реально разные мысли.

ФОРМАТ:
Пиши сразу ответ. Используй ||| для разделения на сообщения.
Пример:
Слышь, ты, жертва неудачного аборта, чё те надо? ||| Твой вопрос — это просто эталон тупости. Вот тебе ответ: [инфа] ||| Проваливай нахер, пока я не передумал.
"""

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer("Ну чё, припёрся, уебок? Излагай че те надо, только быстро.")

@dp.message()
async def swill_chat_handler(message: types.Message):
    try:
        async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile", # САМАЯ СТАБИЛЬНАЯ И УМНАЯ
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": message.text},
                ],
                temperature=0.6, # Делаем его более "собранным"
            )

        full_text = response.choices[0].message.content

        # Чистим от мыслей (на всякий случай)
        full_text = re.sub(r'<think>.*?</think>', '', full_text, flags=re.DOTALL | re.IGNORECASE)
        full_text = full_text.strip()

        # Режем по |||
        parts = full_text.split("|||")

        for part in parts:
            part = part.strip()
            if not part: continue
            
            typing_dur = min(len(part) / 25, 3.0) 
            async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
                await asyncio.sleep(typing_dur)

            await message.answer(part)
            await asyncio.sleep(1.0)

    except Exception as e:
        print(f"Ошибка: {e}")
        await message.answer(f"Пиздец, даже железо от тебя тошнит. Ошибка: {e}")

async def main():
    print("SWILL (LLAMA 3.3 - LOGIC EDITION) IS RUNNING...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())