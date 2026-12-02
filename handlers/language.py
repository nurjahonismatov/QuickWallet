from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from database.models import Language
from keyboards.main_menu import get_language_keyboard, get_main_menu
from middlewares.language import i18n

router = Router(name="language")


@router.message(Command("language"))
@router.message(F.text == "🌐 Language")
async def cmd_language(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await message.answer(
        i18n.get("language_title", lang),
        reply_markup=get_language_keyboard(),
    )


@router.callback_query(F.data.startswith("lang:"))
async def change_language(callback: CallbackQuery, session: AsyncSession):
    lang_code = callback.data.split(":")[1]
    if lang_code not in ("uz", "en", "ru"):
        await callback.answer()
        return

    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if user:
        await queries.update_user_language(session, callback.from_user.id, Language(lang_code))

    text = i18n.get("language_changed", lang_code)
    await callback.message.edit_text(text)
    await callback.message.answer(
        i18n.get("main_menu", lang_code),
        reply_markup=get_main_menu(lang_code),
    )
    await callback.answer()
