import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import get_settings
from database.db import init_db, close_db
from utils.logger import setup_logging, get_logger
from middlewares.database import DatabaseMiddleware
from middlewares.language import LanguageMiddleware

# Handlers
from handlers.start import router as start_router
from handlers.registration import router as registration_router
from handlers.wallet import router as wallet_router
from handlers.cards import router as cards_router
from handlers.topup import router as topup_router
from handlers.transactions import router as transactions_router
from handlers.profile import router as profile_router
from handlers.settings import router as settings_router
from handlers.language import router as language_router
from handlers.admin import router as admin_router

logger = get_logger(__name__)


async def main():
    setup_logging()
    settings = get_settings()

    if not settings.bot_token or settings.bot_token == "your_telegram_bot_token_here":
        logger.error("BOT_TOKEN is not set. Please configure .env file.")
        return

    # Initialize database
    try:
        await init_db()
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        logger.error("Make sure PostgreSQL is running and DATABASE_URL is correct.")
        return

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Middlewares
    dp.update.middleware(DatabaseMiddleware())
    dp.update.middleware(LanguageMiddleware())

    # Routers
    dp.include_router(start_router)
    dp.include_router(registration_router)
    dp.include_router(wallet_router)
    dp.include_router(cards_router)
    dp.include_router(topup_router)
    dp.include_router(transactions_router)
    dp.include_router(profile_router)
    dp.include_router(settings_router)
    dp.include_router(language_router)
    dp.include_router(admin_router)

    logger.info("QuickWallet bot starting...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Demo mode: {settings.demo_mode}")
    logger.info(f"Admins: {settings.admin_id_list}")

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await close_db()
        await bot.session.close()
        logger.info("Bot stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user.")
