from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from database.models import AccountStatus
from services.security_service import SecurityService
from keyboards.admin import get_admin_keyboard, get_user_admin_actions
from middlewares.language import i18n
from states.registration import AdminStates

router = Router(name="admin")


@router.message(Command("admin"))
@router.message(Command("stats"))
async def cmd_admin(message: Message, session: AsyncSession):
    security = SecurityService(session)
    if not await security.is_admin(message.from_user.id):
        await message.answer(i18n.get("admin_only", "en"))
        return

    total = await queries.count_users(session)
    active = await queries.count_users_by_status(session, AccountStatus.ACTIVE)
    restricted = await queries.count_restricted(session)
    wallets = await queries.count_wallets(session)
    txs = await queries.count_all_transactions(session)

    text = i18n.get(
        "admin_dashboard",
        "en",
        total_users=total,
        active=active,
        restricted=restricted,
        wallets=wallets,
        transactions=txs,
    )
    await message.answer(text, reply_markup=get_admin_keyboard())


@router.callback_query(F.data == "admin:stats")
@router.callback_query(F.data == "admin:panel")
async def admin_stats(callback: CallbackQuery, session: AsyncSession):
    security = SecurityService(session)
    if not await security.is_admin(callback.from_user.id):
        await callback.answer(i18n.get("admin_only", "en"), show_alert=True)
        return

    total = await queries.count_users(session)
    active = await queries.count_users_by_status(session, AccountStatus.ACTIVE)
    restricted = await queries.count_restricted(session)
    wallets = await queries.count_wallets(session)
    txs = await queries.count_all_transactions(session)

    text = i18n.get(
        "admin_dashboard",
        "en",
        total_users=total,
        active=active,
        restricted=restricted,
        wallets=wallets,
        transactions=txs,
    )
    await callback.message.edit_text(text, reply_markup=get_admin_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin:search")
async def admin_search_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.search_user)
    await callback.message.edit_text("Enter Telegram ID to search:")
    await callback.answer()


@router.message(AdminStates.search_user)
async def admin_search(message: Message, state: FSMContext, session: AsyncSession):
    security = SecurityService(session)
    if not await security.is_admin(message.from_user.id):
        await state.clear()
        return

    try:
        tg_id = int(message.text.strip())
    except ValueError:
        await message.answer("Invalid Telegram ID. Enter a number.")
        return

    await state.clear()
    user = await queries.get_user_by_telegram_id(session, tg_id)
    restriction = await queries.get_age_restriction(session, tg_id)

    if not user and not restriction:
        await message.answer(f"User {tg_id} not found.")
        return

    if restriction and not user:
        text = (
            f"🚫 Restricted account\n"
            f"Telegram ID: <code>{tg_id}</code>\n"
            f"Reason: {restriction.reason}\n"
            f"Date: {restriction.restricted_at}"
        )
        await message.answer(text)
        return

    text = (
        f"👤 User found\n"
        f"Name: {user.first_name} {user.last_name}\n"
        f"Email: {user.email}\n"
        f"Telegram ID: <code>{user.telegram_id}</code>\n"
        f"Status: {user.status.value}\n"
        f"Wallet: {user.wallet.wallet_id if user.wallet else 'N/A'}\n"
        f"Balance: {user.wallet.balance if user.wallet else 0} UZS"
    )
    await message.answer(
        text,
        reply_markup=get_user_admin_actions(user.telegram_id, user.status.value),
    )


@router.callback_query(F.data.startswith("admin_block:"))
async def admin_block(callback: CallbackQuery, session: AsyncSession):
    security = SecurityService(session)
    if not await security.is_admin(callback.from_user.id):
        await callback.answer("Not allowed", show_alert=True)
        return

    tg_id = int(callback.data.split(":")[1])
    ok = await queries.update_user_status(session, tg_id, AccountStatus.BLOCKED)
    await queries.log_audit(
        session,
        action="block_user",
        actor_telegram_id=callback.from_user.id,
        target_type="user",
        target_id=str(tg_id),
    )
    if ok:
        await callback.answer("User blocked")
        await callback.message.edit_text(
            callback.message.text + "\n\n🚫 BLOCKED",
            reply_markup=get_user_admin_actions(tg_id, "blocked"),
        )
    else:
        await callback.answer("Failed", show_alert=True)


@router.callback_query(F.data.startswith("admin_unblock:"))
async def admin_unblock(callback: CallbackQuery, session: AsyncSession):
    security = SecurityService(session)
    if not await security.is_admin(callback.from_user.id):
        await callback.answer("Not allowed", show_alert=True)
        return

    tg_id = int(callback.data.split(":")[1])
    ok = await queries.update_user_status(session, tg_id, AccountStatus.ACTIVE)
    await queries.log_audit(
        session,
        action="unblock_user",
        actor_telegram_id=callback.from_user.id,
        target_type="user",
        target_id=str(tg_id),
    )
    if ok:
        await callback.answer("User unblocked")
        await callback.message.edit_text(
            callback.message.text + "\n\n✅ UNBLOCKED",
            reply_markup=get_user_admin_actions(tg_id, "active"),
        )
    else:
        await callback.answer("Failed", show_alert=True)


@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.broadcast)
    await callback.message.edit_text("Send the message to broadcast to all users:")
    await callback.answer()


@router.message(AdminStates.broadcast)
async def admin_broadcast(message: Message, state: FSMContext, session: AsyncSession):
    security = SecurityService(session)
    if not await security.is_admin(message.from_user.id):
        await state.clear()
        return

    # Simple broadcast — in production use a queue
    # For demo we just acknowledge
    await state.clear()
    await queries.log_audit(
        session,
        action="broadcast",
        actor_telegram_id=message.from_user.id,
        details=message.text[:200] if message.text else "",
    )
    await message.answer(
        "✅ Broadcast queued (demo mode — actual sending requires full implementation with rate limits)."
    )
