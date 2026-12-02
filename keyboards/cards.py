from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List
from database.models import Card


def get_cards_list_keyboard(cards: List[Card]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for card in cards:
        default_mark = " ⭐" if card.is_default else ""
        text = f"{card.nickname} •••• {card.last_four}{default_mark}"
        builder.row(InlineKeyboardButton(text=text, callback_data=f"card:{card.id}"))
    builder.row(InlineKeyboardButton(text="➕ Add Card", callback_data="card:add"))
    builder.row(InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu"))
    return builder.as_markup()


def get_card_actions_keyboard(card_id: int, is_default: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if not is_default:
        builder.row(InlineKeyboardButton(text="⭐ Set as Default", callback_data=f"card_default:{card_id}"))
    builder.row(InlineKeyboardButton(text="🗑 Remove", callback_data=f"card_remove:{card_id}"))
    builder.row(InlineKeyboardButton(text="⬅️ Back", callback_data="cards:list"))
    return builder.as_markup()


def get_brand_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    brands = [
        ("Uzcard", "Uzcard"),
        ("Humo", "Humo"),
        ("Visa", "Visa"),
        ("Mastercard", "Mastercard"),
    ]
    for text, value in brands:
        builder.row(InlineKeyboardButton(text=text, callback_data=f"brand:{value}"))
    builder.row(InlineKeyboardButton(text="❌ Cancel", callback_data="main_menu"))
    return builder.as_markup()


def get_card_confirm_default_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Yes", callback_data="card_default_yes"),
        InlineKeyboardButton(text="❌ No", callback_data="card_default_no"),
    )
    return builder.as_markup()
