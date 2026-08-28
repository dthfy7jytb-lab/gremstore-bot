import os
import json
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

TOKEN = os.getenv("BOT_TOKEN")
DATA_FILE = "products.json"

bot = Bot(token=TOKEN)
dp = Dispatcher()


def load_products():
    if not os.path.exists(DATA_FILE):
        return {}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_products(products):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)


def get_stock(text):
    if not text:
        return None

    text_lower = text.lower()

    for line in text_lower.splitlines():
        if "в наличии" in line:
            numbers = "".join(c for c in line if c.isdigit())

            if numbers:
                return int(numbers)

    return None


@dp.message(Command("start"))
async def start(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📦 Актуальное наличие",
                    callback_data="catalog"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛒 Как заказать",
                    callback_data="order"
                )
            ],
            [
                InlineKeyboardButton(
                    text="📞 Связаться с нами",
                    callback_data="contact"
                )
            ]
        ]
    )

    await message.answer(
        "🛍 <b>GREMSTORE</b>\n\n"
        "Добро пожаловать!\n\n"
        "Здесь можно посмотреть актуальное наличие товаров.",
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@dp.message(Command("catalog"))
async def catalog_command(message: Message):
    await show_catalog(message)


async def show_catalog(message):
    products = load_products()

    if not products:
        await message.answer(
            "📦 Сейчас актуальных товаров нет."
        )
        return

    keyboard = []

    for product_id, product in products.items():
        keyboard.append([
            InlineKeyboardButton(
                text=f"👕 {product['name']}",
                callback_data=f"product:{product_id}"
            )
        ])

    await message.answer(
        "📦 <b>Актуальное наличие:</b>\n\n"
        "Выберите товар:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=keyboard
        ),
        parse_mode="HTML"
    )


@dp.callback_query(F.data == "catalog")
async def catalog_button(callback: CallbackQuery):
    await callback.answer()
    await show_catalog(callback.message)


@dp.callback_query(F.data.startswith("product:"))
async def product_button(callback: CallbackQuery):
    product_id = callback.data.split(":", 1)[1]

    products = load_products()
    product = products.get(product_id)

    if not product:
        await callback.answer("Товар больше недоступен.")
        return

    await callback.answer()

    await bot.copy_message(
        chat_id=callback.message.chat.id,
        from_chat_id=product["channel_id"],
        message_id=product["message_id"]
    )


@dp.callback_query(F.data == "order")
async def order_button(callback: CallbackQuery):
    await callback.answer()

    await callback.message.answer(
        "🛒 <b>Как заказать</b>\n\n"
        "Напишите нам название товара и желаемый размер.",
        parse_mode="HTML"
    )


@dp.callback_query(F.data == "contact")
async def contact_button(callback: CallbackQuery):
    await callback.answer()

    await callback.message.answer(
        "📞 Для связи напишите администратору магазина."
    )


@dp.channel_post()
async def channel_post(message: Message):
    text = message.text or message.caption or ""

    stock = get_stock(text)

    if stock is None:
        return

    lines = text.strip().splitlines()

    if not lines:
        return

    name = lines[0].strip()

    products = load_products()

    product_id = str(abs(hash(name)))

    if stock <= 0:
        products.pop(product_id, None)
    else:
        products[product_id] = {
            "name": name,
            "stock": stock,
            "channel_id": message.chat.id,
            "message_id": message.message_id
        }

    save_products(products)


async def main():
    print("GREMSTORE bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
