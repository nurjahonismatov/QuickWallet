from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from middlewares.language import i18n

router = Router(name="settings")


def get_settings_keyboard(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🌐 Language", callback_data="settings:lang"))
    builder.row(InlineKeyboardButton(text="🔒 Privacy Policy", callback_data="settings:privacy"))
    builder.row(InlineKeyboardButton(text="📄 Terms of Service", callback_data="settings:terms"))
    builder.row(InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu"))
    return builder.as_markup()


@router.message(Command("settings"))
@router.message(F.text == "⚙️ Settings")
async def cmd_settings(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    text = i18n.get("settings_title", lang)
    await message.answer(text, reply_markup=get_settings_keyboard(lang))


@router.callback_query(F.data == "settings:privacy")
async def privacy(callback: CallbackQuery, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await callback.message.edit_text(
        i18n.get("privacy_policy", lang),
        reply_markup=get_settings_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "settings:terms")
async def terms(callback: CallbackQuery, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await callback.message.edit_text(
        i18n.get("terms", lang),
        reply_markup=get_settings_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "settings:lang")
async def settings_lang(callback: CallbackQuery):
    from keyboards.main_menu import get_language_keyboard
    await callback.message.edit_text(
        i18n.get("language_title", "uz"),
        reply_markup=get_language_keyboard(),
    )
    await callback.answer()
