from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from services.security_service import SecurityService
from keyboards.main_menu import get_main_menu, get_language_keyboard
from middlewares.language import i18n
from database.models import Language

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession, state: FSMContext):
    await state.clear()
    telegram_id = message.from_user.id

    security = SecurityService(session)
    allowed, reason = await security.check_user_access(telegram_id)

    if not allowed:
        lang = "uz"
        if reason == "blocked":
            text = i18n.get("blocked", lang)
        else:
            text = i18n.get("restricted", lang)
        await message.answer(text)
        return

    user = await queries.get_user_by_telegram_id(session, telegram_id)
    if user:
        lang = user.language.value if user.language else "uz"
        text = i18n.get("already_registered", lang)
        await message.answer(text, reply_markup=get_main_menu(lang))
        return

    # New user — start registration
    text = i18n.get("welcome", "uz")
    await message.answer(text)
    # Continue to registration handler
    from handlers.registration import start_registration
    await start_registration(message, state)


@router.message(Command("help"))
async def cmd_help(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await message.answer(i18n.get("help_text", lang))


@router.message(Command("about"))
async def cmd_about(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await message.answer(i18n.get("about_text", lang))


@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery, session: AsyncSession, state: FSMContext):
    await state.clear()
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await callback.message.edit_text(
        i18n.get("main_menu", lang),
        reply_markup=None,
    )
    await callback.message.answer(
        i18n.get("main_menu", lang),
        reply_markup=get_main_menu(lang),
    )
    await callback.answer()
