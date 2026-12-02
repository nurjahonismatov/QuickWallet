from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from database import queries
from middlewares.language import i18n

router = Router(name="profile")


@router.message(Command("profile"))
@router.message(F.text == "👤 My Profile")
async def cmd_profile(message: Message, session: AsyncSession):
    user = await queries.get_user_by_telegram_id(session, message.from_user.id)
    if not user:
        await message.answer("Please /start first.")
        return

    lang = user.language.value if user.language else "uz"
    wallet_id = user.wallet.wallet_id if user.wallet else "N/A"
    registered = user.created_at.strftime("%d.%m.%Y") if user.created_at else "N/A"

    text = i18n.get(
        "profile_title",
        lang,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        telegram_id=user.telegram_id,
        wallet_id=wallet_id,
        registered=registered,
        status=user.status.value.upper(),
        language=lang.upper(),
    )
    await message.answer(text)
