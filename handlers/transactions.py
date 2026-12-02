from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from services.transaction_service import TransactionService
from middlewares.language import i18n

router = Router(name="transactions")


def get_pagination_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    buttons = []
    if page > 1:
        buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"tx_page:{page-1}"))
    buttons.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="noop"))
    if page < total_pages:
        buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"tx_page:{page+1}"))
    if buttons:
        builder.row(*buttons)
    builder.row(InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu"))
    return builder.as_markup()


async def render_transactions(message_or_cb, session, user, page: int = 1):
    lang = user.language.value if user.language else "uz"
    service = TransactionService(session)
    txs, total = await service.get_history(user, page=page, per_page=8)
    total_pages = max(1, (total + 7) // 8)

    text = i18n.get("transactions_title", lang)
    if not txs:
        text += i18n.get("no_transactions", lang)
    else:
        for tx in txs:
            emoji = service.type_emoji(tx.type)
            type_name = service.format_type(tx.type)
            date_str = tx.created_at.strftime("%d.%m.%Y %H:%M") if tx.created_at else ""
            text += i18n.get(
                "tx_item",
                lang,
                emoji=emoji,
                type=type_name,
                amount=f"{tx.amount:,.2f}",
                currency=tx.currency,
                date=date_str,
                tx_id=tx.transaction_id[:8] + "...",
            )

    kb = get_pagination_keyboard(page, total_pages)
    if isinstance(message_or_cb, Message):
        await message_or_cb.answer(text, reply_markup=kb)
    else:
        await message_or_cb.message.edit_text(text, reply_markup=kb)
        await message_or_cb.answer()


@router.message(Command("transactions"))
@router.message(F.text == "📊 Transactions")
@router.callback_query(F.data == "wallet:transactions")
async def cmd_transactions(event: Message | CallbackQuery, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, event.from_user.id)
    if not user:
        if isinstance(event, Message):
            await event.answer("Please /start first.")
        else:
            await event.answer("Please /start", show_alert=True)
        return
    await render_transactions(event, session, user, page=1)


@router.callback_query(F.data.startswith("tx_page:"))
async def tx_page(callback: CallbackQuery, session: AsyncSession):
    page = int(callback.data.split(":")[1])
    user = await queries.get_user_by_telegram_id(session, callback.from_user.id)
    if not user:
        await callback.answer()
        return
    await render_transactions(callback, session, user, page=page)


@router.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery):
    await callback.answer()
