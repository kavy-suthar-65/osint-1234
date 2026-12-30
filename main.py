import asyncio
import logging
import os
from datetime import datetime, timezone

import aiohttp
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_IDS = {
    int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
}
API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://aadhaar-to-mobile-by-jaissu-bhai-iota.vercel.app"
).rstrip("/")
API_KEY = os.getenv("API_KEY", "").strip()
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=12)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
log = logging.getLogger("safe-api-bot")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def main_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="📡 API Status", callback_data="api_status")
    kb.button(text="ℹ️ Help", callback_data="help")
    kb.adjust(1)
    return kb.as_markup()


async def check_api_host() -> tuple[bool, str]:
    """Checks only host availability; does not query personal-data endpoints."""
    headers = {"User-Agent": "Authorized-API-Monitor/1.0"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    try:
        async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
            async with session.get(API_BASE_URL, headers=headers, allow_redirects=True) as r:
                # Any HTTP response means the host is reachable.
                return True, f"Host reachable (HTTP {r.status})"
    except asyncio.TimeoutError:
        return False, "Request timed out."
    except aiohttp.ClientError as exc:
        return False, f"Connection error: {type(exc).__name__}"


@dp.message(CommandStart())
async def start(message: Message):
    name = message.from_user.first_name if message.from_user else "there"
    await message.answer(
        f"👋 Hello, {name}!\n\n"
        "Welcome to your API monitoring bot.\n"
        "This starter safely checks whether your API host is reachable. "
        "It does not perform Aadhaar/PAN/mobile/person lookups.\n\n"
        "Choose an option:",
        reply_markup=main_keyboard()
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Commands:\n"
        "/start — Open menu\n"
        "/help — Show help\n"
        "/status — Check API host availability\n"
        "/admin — Show admin information (admins only)"
    )


@dp.message(Command("status"))
async def status_command(message: Message):
    await message.answer("⏳ Checking API host…")
    ok, detail = await check_api_host()
    icon = "🟢" if ok else "🔴"
    await message.answer(f"{icon} API host status\n{detail}")


@dp.message(Command("admin"))
async def admin_command(message: Message):
    uid = message.from_user.id if message.from_user else 0
    if not is_admin(uid):
        await message.answer("⛔ Admin access only.")
        return
    await message.answer(
        "🛠 Admin panel\n"
        f"Configured admins: {len(ADMIN_IDS)}\n"
        f"API host: {API_BASE_URL}\n"
        "Secrets are loaded from .env and are not displayed."
    )


@dp.callback_query(F.data == "api_status")
async def api_status_callback(query: CallbackQuery):
    await query.answer("Checking…")
    ok, detail = await check_api_host()
    icon = "🟢" if ok else "🔴"
    await query.message.answer(f"{icon} API host status\n{detail}")


@dp.callback_query(F.data == "help")
async def help_callback(query: CallbackQuery):
    await query.answer()
    await query.message.answer(
        "Use /status to check API host availability.\n"
        "Use /help to see all commands."
    )


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing. Add it to your .env file.")
    if not ADMIN_IDS:
        log.warning("ADMIN_IDS is empty. Admin-only commands will be unavailable.")
    log.info("Starting bot…")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        log.info("Bot stopped.")
