from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from database.models import CardBrand
from services.card_service import CardService
from states.registration import CardStates
from keyboards.cards import (
    get_cards_list_keyboard,
    get_card_actions_keyboard,
    get_brand_keyboard,
    get_card_confirm_default_keyboard,
)
from keyboards.main_menu import get_main_menu
from middlewares.language import i18n
from utils.validators import is_valid_last_four

router = Router(name="cards")


@router.message(Command("cards"))
@router.message(F.text == "💳 My Cards")
async def cmd_cards(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await message.answer("Please /start first.")
        return
    lang = user.language.value if user.language else "uz"
    service = CardService(session)
    cards = await service.list_cards(user)

    text = i18n.get("cards_title", lang)
    if not cards:
        text += i18n.get("no_cards", lang)
    else:
        for c in cards:
            default = " ⭐" if c.is_default else ""
            text += i18n.get(
                "card_item",
                lang,
                nickname=c.nickname,
                brand=c.brand.value,
                last_four=c.last_four,
                default=default,
            ) + "\n"

    await message.answer(text, reply_markup=get_cards_list_keyboard(cards))


@router.callback_query(F.data == "cards:list")
async def cb_cards_list(callback: CallbackQuery, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer("Please /start", show_alert=True)
        return
    lang = user.language.value if user.language else "uz"
    service = CardService(session)
    cards = await service.list_cards(user)

    text = i18n.get("cards_title", lang)
    if not cards:
        text += i18n.get("no_cards", lang)
    else:
        for c in cards:
            default = " ⭐" if c.is_default else ""
            text += i18n.get(
                "card_item",
                lang,
                nickname=c.nickname,
                brand=c.brand.value,
                last_four=c.last_four,
                default=default,
            ) + "\n"

    await callback.message.edit_text(text, reply_markup=get_cards_list_keyboard(cards))
    await callback.answer()


@router.message(F.text == "➕ Add Card")
@router.callback_query(F.data == "card:add")
async def start_add_card(event: Message | CallbackQuery, state: FSMContext, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, event.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    await state.set_state(CardStates.nickname)
    text = i18n.get("add_card_start", lang)
    if isinstance(event, Message):
        await event.answer(text)
    else:
        await event.message.edit_text(text)
        await event.answer()


@router.message(CardStates.nickname)
async def process_nickname(message: Message, state: FSMContext):
    nick = (message.text or "").strip()[:50]
    if len(nick) < 2:
        await message.answer("Nickname too short. Try again.")
        return
    await state.update_data(nickname=nick)
    await state.set_state(CardStates.brand)
    await message.answer(i18n.get("select_brand", "uz"), reply_markup=get_brand_keyboard())


@router.callback_query(F.data.startswith("brand:"), CardStates.brand)
async def process_brand(callback: CallbackQuery, state: FSMContext):
    brand_str = callback.data.split(":")[1]
    await state.update_data(brand=brand_str)
    await state.set_state(CardStates.last_four)
    await callback.message.edit_text(i18n.get("enter_last_four", "uz"))
    await callback.answer()


@router.message(CardStates.last_four)
async def process_last_four(message: Message, state: FSMContext, session: AsyncSession):
    last_four = (message.text or "").strip()
    if not is_valid_last_four(last_four):
        await message.answer("Please enter exactly 4 digits.")
        return

    data = await state.get_data()
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await state.clear()
        await message.answer("Please /start first.")
        return

    lang = user.language.value if user.language else "uz"
    brand = CardBrand(data["brand"])
    service = CardService(session)
    success, err, card = await service.add_card(
        user,
        nickname=data["nickname"],
        brand=brand,
        last_four=last_four,
        is_default=False,
    )
    await state.clear()
    if success and card:
        text = i18n.get(
            "card_added",
            lang,
            nickname=card.nickname,
            brand=card.brand.value,
            last_four=card.last_four,
        )
        await message.answer(text, reply_markup=get_main_menu(lang))
    else:
        await message.answer(err or i18n.get("error", lang))


@router.callback_query(F.data.startswith("card:"))
async def show_card(callback: CallbackQuery, session: AsyncSession):
    if callback.data in ("card:add",):
        return
    try:
        card_id = int(callback.data.split(":")[1])
    except (ValueError, IndexError):
        await callback.answer()
        return

    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer()
        return

    card = await queries.get_card_by_id(session, card_id, user.id)
    if not card:
        await callback.answer("Card not found", show_alert=True)
        return

    text = f"💳 <b>{card.nickname}</b>\n{card.brand.value} •••• {card.last_four}\n"
    if card.is_default:
        text += "⭐ Default card\n"
    text += "\n⚠️ Demo card only."
    await callback.message.edit_text(
        text, reply_markup=get_card_actions_keyboard(card.id, card.is_default)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("card_remove:"))
async def remove_card(callback: CallbackQuery, session: AsyncSession):
    card_id = int(callback.data.split(":")[1])
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer()
        return
    service = CardService(session)
    ok = await service.remove_card(user, card_id)
    lang = user.language.value if user.language else "uz"
    if ok:
        await callback.answer(i18n.get("card_removed", lang))
        # Refresh list
        cards = await service.list_cards(user)
        text = i18n.get("cards_title", lang)
        if not cards:
            text += i18n.get("no_cards", lang)
        await callback.message.edit_text(text, reply_markup=get_cards_list_keyboard(cards))
    else:
        await callback.answer("Failed", show_alert=True)


@router.callback_query(F.data.startswith("card_default:"))
async def set_default(callback: CallbackQuery, session: AsyncSession):
    card_id = int(callback.data.split(":")[1])
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer()
        return
    service = CardService(session)
    ok = await service.set_default(user, card_id)
    lang = user.language.value if user.language else "uz"
    if ok:
        await callback.answer(i18n.get("default_set", lang))
        cards = await service.list_cards(user)
        text = i18n.get("cards_title", lang)
        await callback.message.edit_text(text, reply_markup=get_cards_list_keyboard(cards))
    else:
        await callback.answer("Failed", show_alert=True)
