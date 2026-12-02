from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_wallet_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💵 Top Up", callback_data="wallet:topup"),
        InlineKeyboardButton(text="📊 Transactions", callback_data="wallet:transactions"),
    )
    builder.row(InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu"))
    return builder.as_markup()


def get_topup_amounts_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    amounts = [
        ("10 000 UZS", "10000"),
        ("50 000 UZS", "50000"),
        ("100 000 UZS", "100000"),
        ("500 000 UZS", "500000"),
    ]
    for text, value in amounts:
        builder.row(InlineKeyboardButton(text=text, callback_data=f"topup:{value}"))
    builder.row(InlineKeyboardButton(text="✏️ Custom amount", callback_data="topup:custom"))
    builder.row(InlineKeyboardButton(text="⬅️ Back", callback_data="main_menu"))
    return builder.as_markup()


def get_topup_confirm_keyboard(amount: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Confirm", callback_data=f"topup_confirm:{amount}"),
        InlineKeyboardButton(text="❌ Cancel", callback_data="main_menu"),
    )
    return builder.as_markup()
