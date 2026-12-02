from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from services.wallet_service import WalletService
from keyboards.wallet import get_wallet_keyboard
from keyboards.main_menu import get_main_menu
from middlewares.language import i18n

router = Router(name="wallet")


async def show_wallet(message_or_callback, session: AsyncSession, user):
    lang = user.language.value if user.language else "uz"
    service = WalletService(session)
    info = await service.get_wallet_info(user)
    if not info:
        text = i18n.get("error", lang)
        if isinstance(message_or_callback, Message):
            await message_or_callback.answer(text)
        else:
            await message_or_callback.message.edit_text(text)
        return

    text = i18n.get(
        "wallet_title",
        lang,
        wallet_id=info["wallet_id"],
        balance=info["balance"],
        currency=info["currency"],
        status=info["status"].upper(),
    )
    kb = get_wallet_keyboard()
    if isinstance(message_or_callback, Message):
        await message_or_callback.answer(text, reply_markup=kb)
    else:
        await message_or_callback.message.edit_text(text, reply_markup=kb)
        await message_or_callback.answer()


@router.message(Command("wallet"))
@router.message(F.text == "💰 My Wallet")
async def cmd_wallet(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await message.answer("Please /start first.")
        return
    await show_wallet(message, session, user)


@router.callback_query(F.data == "wallet:show")
async def cb_wallet(callback: CallbackQuery, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer("Please /start first.", show_alert=True)
        return
    await show_wallet(callback, session, user)
