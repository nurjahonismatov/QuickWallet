from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal

from database import queries
from services.wallet_service import WalletService
from states.registration import TopUpStates
from keyboards.wallet import get_topup_amounts_keyboard, get_topup_confirm_keyboard
from keyboards.main_menu import get_main_menu
from middlewares.language import i18n
from utils.validators import is_valid_amount

router = Router(name="topup")


@router.message(Command("topup"))
@router.message(F.text == "💵 Top Up")
@router.callback_query(F.data == "wallet:topup")
async def cmd_topup(event: Message | CallbackQuery, session: AsyncSession, state: FSMContext):
    user = await queries.get_user_by_telegram_id(session, event.from_user.id)
    if not user:
        if isinstance(event, Message):
            await event.answer("Please /start first.")
        else:
            await event.answer("Please /start first.", show_alert=True)
        return

    lang = user.language.value if user.language else "uz"
    text = i18n.get("topup_title", lang)
    kb = get_topup_amounts_keyboard()

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        await event.message.edit_text(text, reply_markup=kb)
        await event.answer()


@router.callback_query(F.data.startswith("topup:"))
async def select_amount(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    value = callback.data.split(":")[1]
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    lang = user.language.value if user and user.language else "uz"

    if value == "custom":
        await state.set_state(TopUpStates.custom_amount)
        await callback.message.edit_text("Enter custom amount (UZS):")
        await callback.answer()
        return

    amount = value
    text = i18n.get("topup_confirm", lang, amount=f"{int(amount):,}", currency="UZS")
    await callback.message.edit_text(text, reply_markup=get_topup_confirm_keyboard(amount))
    await callback.answer()


@router.message(TopUpStates.custom_amount)
async def process_custom_amount(message: Message, state: FSMContext, session: AsyncSession):
    ok, amount = is_valid_amount(message.text or "")
    if not ok or amount is None:
        await message.answer("Invalid amount. Enter a positive number.")
        return

    amount_int = int(amount)
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    lang = user.language.value if user and user.language else "uz"
    text = i18n.get("topup_confirm", lang, amount=f"{amount_int:,}", currency="UZS")
    await state.clear()
    await message.answer(text, reply_markup=get_topup_confirm_keyboard(str(amount_int)))


@router.callback_query(F.data.startswith("topup_confirm:"))
async def confirm_topup(callback: CallbackQuery, session: AsyncSession):
    amount_str = callback.data.split(":")[1]
    try:
        amount = Decimal(amount_str)
    except Exception:
        await callback.answer("Invalid amount", show_alert=True)
        return

    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user or not user.wallet:
        await callback.answer("Wallet not found", show_alert=True)
        return

    lang = user.language.value if user.language else "uz"
    service = WalletService(session)
    success, err, result = await service.top_up(user, amount)

    if success and result:
        text = i18n.get(
            "topup_success",
            lang,
            amount=result["amount"],
            currency=result["currency"],
            balance=result["balance"],
            tx_id=result["tx_id"],
        )
        await callback.message.edit_text(text)
        await callback.message.answer(
            i18n.get("main_menu", lang), reply_markup=get_main_menu(lang)
        )
    else:
        await callback.message.edit_text(err or i18n.get("error", lang))
    await callback.answer()
