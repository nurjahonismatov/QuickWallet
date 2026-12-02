from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from states.registration import RegistrationStates
from utils.validators import is_valid_name, is_valid_email, parse_date
from services.security_service import SecurityService
from database import queries
from database.models import Language
from keyboards.main_menu import get_main_menu
from middlewares.language import i18n

router = Router(name="registration")


async def start_registration(message: Message, state: FSMContext):
    await state.set_state(RegistrationStates.first_name)
    await message.answer(i18n.get("registration_start", "uz"))


@router.message(RegistrationStates.first_name)
async def process_first_name(message: Message, state: FSMContext):
    name = message.text.strip() if message.text else ""
    if not is_valid_name(name):
        await message.answer(i18n.get("invalid_name", "uz"))
        return
    await state.update_data(first_name=name)
    await state.set_state(RegistrationStates.last_name)
    await message.answer(i18n.get("enter_last_name", "uz"))


@router.message(RegistrationStates.last_name)
async def process_last_name(message: Message, state: FSMContext):
    name = message.text.strip() if message.text else ""
    if not is_valid_name(name):
        await message.answer(i18n.get("invalid_name", "uz"))
        return
    await state.update_data(last_name=name)
    await state.set_state(RegistrationStates.email)
    await message.answer(i18n.get("enter_email", "uz"))


@router.message(RegistrationStates.email)
async def process_email(message: Message, state: FSMContext):
    email = message.text.strip().lower() if message.text else ""
    if not is_valid_email(email):
        await message.answer(i18n.get("invalid_email", "uz"))
        return
    await state.update_data(email=email)
    await state.set_state(RegistrationStates.date_of_birth)
    await message.answer(i18n.get("enter_dob", "uz"))


@router.message(RegistrationStates.date_of_birth)
async def process_dob(message: Message, state: FSMContext, session: AsyncSession):
    dob_str = message.text.strip() if message.text else ""
    dob = parse_date(dob_str)
    if not dob:
        await message.answer(i18n.get("invalid_dob", "uz"))
        return

    telegram_id = message.from_user.id
    security = SecurityService(session)

    # Age check
    allowed, reason = await security.enforce_age(telegram_id, dob)
    if not allowed:
        await state.clear()
        await message.answer(i18n.get("age_restricted", "uz"))
        return

    data = await state.get_data()
    first_name = data["first_name"]
    last_name = data["last_name"]
    email = data["email"]

    # Check if already registered (race condition)
    existing = await queries.get_user_by_telegram_id(session, telegram_id)
    if existing:
        await state.clear()
        await message.answer(i18n.get("already_registered", "uz"), reply_markup=get_main_menu("uz"))
        return

    try:
        user = await queries.create_user(
            session,
            telegram_id=telegram_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            date_of_birth=dob,
            language=Language.UZ,
        )
        await state.clear()
        text = i18n.get(
            "registration_success",
            "uz",
            wallet_id=user.wallet.wallet_id if user.wallet else "N/A",
        )
        await message.answer(text, reply_markup=get_main_menu("uz"))
    except Exception as e:
        await state.clear()
        await message.answer(i18n.get("error", "uz"))
        raise
