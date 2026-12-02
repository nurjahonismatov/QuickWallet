from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


def get_main_menu(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="💰 My Wallet"),
        KeyboardButton(text="💳 My Cards"),
    )
    builder.row(
        KeyboardButton(text="➕ Add Card"),
        KeyboardButton(text="💵 Top Up"),
    )
    builder.row(
        KeyboardButton(text="📊 Transactions"),
        KeyboardButton(text="👤 My Profile"),
    )
    builder.row(
        KeyboardButton(text="⚙️ Settings"),
        KeyboardButton(text="🌐 Language"),
    )
    builder.row(KeyboardButton(text="❓ Help"))
    return builder.as_markup(resize_keyboard=True)


def get_back_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⬅️ Back", callback_data="back"),
        InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_confirm_keyboard(action: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Confirm", callback_data=f"confirm:{action}"),
        InlineKeyboardButton(text="❌ Cancel", callback_data="cancel"),
    )
    return builder.as_markup()


def get_language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang:uz"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
    )
    builder.row(
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
    )
    builder.row(InlineKeyboardButton(text="⬅️ Back", callback_data="main_menu"))
    return builder.as_markup()
