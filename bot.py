import os
import json
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup

TOKEN = os.getenv("BOT_TOKEN")
DATA_FILE = "products.json"

bot = Bot(token=TOKEN)
dp = Dispatcher()


def load_products():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_products(products):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)


def stock_text():
    products = load_products()

    if not products:
        return "📦 Сейчас товаров в наличии нет."

    text = "🛍 **GREMSTORE — наличие**\n\n"

    for product in products:
        name = product.get("name", "Без названия")
        price = product.get("price", "Цена не указана")
        size = product.get("size", "Размер не указан")
        quantity = product.get("quantity", 0)

        if quantity > 0:
            text += (
                f"👕 **{name}**\n"
                f"💰 Цена: {price} ₽\n"
                f"📏 Размер: {size}\n"
                f"📦 В наличии: {quantity} шт.\n\n"
            )

    return text


@dp.message(Command("start"))
async def start(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📦 Посмотреть наличие",
                    callback_data="stock"
                )
            ]
        ]
    )

    await message.answer(
        "👋 Добро пожаловать в GREMSTORE!\n\n"
        "Нажми кнопку ниже, чтобы посмотреть актуальное наличие.",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "stock")
async def stock_callback(callback):
    await callback.message.edit_text(
        stock_text(),
        parse_mode="Markdown"
    )


@dp.message(Command("stock"))
async def stock_command(message: Message):
    await message.answer(
        stock_text(),
        parse_mode="Markdown"
    )


@dp.message(Command("add"))
async def add_product(message: Message):
    parts = message.text.split("|")

    if len(parts) != 5:
        await message.answer(
            "❌ Неверный формат.\n\n"
            "Используй:\n"
            "/add | Название | Цена | Размер | Количество"
        )
        return

    _, name, price, size, quantity = [x.strip() for x in parts]

    try:
        quantity = int(quantity)
    except:
        await message.answer("❌ Количество должно быть числом.")
        return

    products = load_products()

    products.append({
        "name": name,
        "price": price,
        "size": size,
        "quantity": quantity
    })

    save_products(products)

    await message.answer(
        f"✅ Товар добавлен!\n\n"
        f"👕 {name}\n"
        f"💰 {price} ₽\n"
        f"📏 {size}\n"
        f"📦 {quantity} шт."
    )


@dp.message(Command("clear"))
async def clear_products(message: Message):
    save_products([])
    await message.answer("🗑 Наличие очищено.")


async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не установлен!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
