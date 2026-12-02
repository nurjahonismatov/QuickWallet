from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_admin_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📊 Statistics", callback_data="admin:stats"))
    builder.row(InlineKeyboardButton(text="🔍 Search User", callback_data="admin:search"))
    builder.row(InlineKeyboardButton(text="📢 Broadcast", callback_data="admin:broadcast"))
    builder.row(InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu"))
    return builder.as_markup()


def get_user_admin_actions(telegram_id: int, status: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if status == "active":
        builder.row(InlineKeyboardButton(text="🚫 Block", callback_data=f"admin_block:{telegram_id}"))
    else:
        builder.row(InlineKeyboardButton(text="✅ Unblock", callback_data=f"admin_unblock:{telegram_id}"))
    builder.row(InlineKeyboardButton(text="⬅️ Back", callback_data="admin:panel"))
    return builder.as_markup()
