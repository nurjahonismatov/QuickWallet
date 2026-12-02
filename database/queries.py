from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Tuple
from sqlalchemy import select, update, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.models import (
    User, Wallet, Card, Transaction, AgeRestriction,
    UserSettings, Admin, AuditLog,
    AccountStatus, TransactionType, TransactionStatus,
    CardBrand, Language
)
import uuid
import secrets
import string


def generate_wallet_id() -> str:
    """Generate a unique wallet ID like QW-XXXXXXXX"""
    chars = string.ascii_uppercase + string.digits
    random_part = "".join(secrets.choice(chars) for _ in range(8))
    return f"QW-{random_part}"


def generate_transaction_id() -> str:
    return str(uuid.uuid4())


# ==================== USER ====================

async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> Optional[User]:
    result = await session.execute(
        select(User)
        .options(selectinload(User.wallet), selectinload(User.settings))
        .where(User.telegram_id == telegram_id)
    )
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
    result = await session.execute(
        select(User)
        .options(selectinload(User.wallet))
        .where(User.id == user_id)
    )
    return result.scalar_one_or_none()


async def create_user(
    session: AsyncSession,
    telegram_id: int,
    first_name: str,
    last_name: str,
    email: str,
    date_of_birth: date,
    language: Language = Language.UZ,
) -> User:
    user = User(
        telegram_id=telegram_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        date_of_birth=date_of_birth,
        language=language,
        status=AccountStatus.ACTIVE,
    )
    session.add(user)
    await session.flush()

    # Create wallet
    wallet = Wallet(
        wallet_id=generate_wallet_id(),
        user_id=user.id,
        balance=Decimal("0.00"),
        currency="UZS",
        is_demo=True,
    )
    session.add(wallet)

    # Create settings
    settings = UserSettings(
        user_id=user.id,
        language=language,
        notifications_enabled=True,
    )
    session.add(settings)

    await session.commit()

    result = await session.execute(
        select(User)
        .options(selectinload(User.wallet), selectinload(User.settings))
        .where(User.id == user.id)
    )
    return result.scalar_one()

async def update_user_status(
    session: AsyncSession, telegram_id: int, status: AccountStatus
) -> bool:
    result = await session.execute(
        update(User)
        .where(User.telegram_id == telegram_id)
        .values(status=status, updated_at=func.now())
    )
    await session.commit()
    return result.rowcount > 0


async def update_user_language(
    session: AsyncSession, telegram_id: int, language: Language
) -> bool:
    result = await session.execute(
        update(User)
        .where(User.telegram_id == telegram_id)
        .values(language=language, updated_at=func.now())
    )
    # Also update settings
    user = await get_user_by_telegram_id(session, telegram_id)
    if user and user.settings:
        user.settings.language = language
    await session.commit()
    return result.rowcount > 0


async def count_users(session: AsyncSession) -> int:
    result = await session.execute(select(func.count(User.id)))
    return result.scalar() or 0


async def count_users_by_status(session: AsyncSession, status: AccountStatus) -> int:
    result = await session.execute(
        select(func.count(User.id)).where(User.status == status)
    )
    return result.scalar() or 0


# ==================== AGE RESTRICTION ====================

async def get_age_restriction(
    session: AsyncSession, telegram_id: int
) -> Optional[AgeRestriction]:
    result = await session.execute(
        select(AgeRestriction).where(AgeRestriction.telegram_id == telegram_id)
    )
    return result.scalar_one_or_none()


async def create_age_restriction(
    session: AsyncSession,
    telegram_id: int,
    reason: str,
    declared_dob: Optional[date] = None,
) -> AgeRestriction:
    restriction = AgeRestriction(
        telegram_id=telegram_id,
        reason=reason,
        declared_dob=declared_dob,
        status="restricted",
    )
    session.add(restriction)
    await session.commit()
    await session.refresh(restriction)
    return restriction


async def count_restricted(session: AsyncSession) -> int:
    result = await session.execute(select(func.count(AgeRestriction.id)))
    return result.scalar() or 0


# ==================== WALLET ====================

async def get_wallet_by_user_id(session: AsyncSession, user_id: int) -> Optional[Wallet]:
    result = await session.execute(
        select(Wallet).where(Wallet.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_wallet_balance(
    session: AsyncSession,
    wallet_id: int,
    amount: Decimal,
    operation: str = "add",
) -> Optional[Wallet]:
    """Atomic balance update. operation: 'add' or 'subtract'"""
    result = await session.execute(
        select(Wallet).where(Wallet.id == wallet_id).with_for_update()
    )
    wallet = result.scalar_one_or_none()
    if not wallet:
        return None

    if operation == "add":
        wallet.balance += amount
    elif operation == "subtract":
        if wallet.balance < amount:
            return None  # Insufficient funds
        wallet.balance -= amount
    else:
        raise ValueError("Invalid operation")

    await session.commit()
    await session.refresh(wallet)
    return wallet


async def count_wallets(session: AsyncSession) -> int:
    result = await session.execute(select(func.count(Wallet.id)))
    return result.scalar() or 0


# ==================== CARDS ====================

async def get_user_cards(session: AsyncSession, user_id: int) -> List[Card]:
    result = await session.execute(
        select(Card).where(Card.user_id == user_id).order_by(desc(Card.is_default), Card.created_at)
    )
    return list(result.scalars().all())


async def get_card_by_id(session: AsyncSession, card_id: int, user_id: int) -> Optional[Card]:
    result = await session.execute(
        select(Card).where(and_(Card.id == card_id, Card.user_id == user_id))
    )
    return result.scalar_one_or_none()


async def create_card(
    session: AsyncSession,
    user_id: int,
    nickname: str,
    brand: CardBrand,
    last_four: str,
    is_default: bool = False,
) -> Card:
    if is_default:
        # Unset previous default
        await session.execute(
            update(Card)
            .where(and_(Card.user_id == user_id, Card.is_default == True))
            .values(is_default=False)
        )

    card = Card(
        user_id=user_id,
        nickname=nickname,
        brand=brand,
        last_four=last_four,
        is_default=is_default,
        is_demo=True,
    )
    session.add(card)
    await session.commit()
    await session.refresh(card)
    return card


async def delete_card(session: AsyncSession, card_id: int, user_id: int) -> bool:
    result = await session.execute(
        select(Card).where(and_(Card.id == card_id, Card.user_id == user_id))
    )
    card = result.scalar_one_or_none()
    if not card:
        return False
    await session.delete(card)
    await session.commit()
    return True


async def set_default_card(session: AsyncSession, card_id: int, user_id: int) -> bool:
    # Unset all
    await session.execute(
        update(Card)
        .where(Card.user_id == user_id)
        .values(is_default=False)
    )
    result = await session.execute(
        update(Card)
        .where(and_(Card.id == card_id, Card.user_id == user_id))
        .values(is_default=True)
    )
    await session.commit()
    return result.rowcount > 0


# ==================== TRANSACTIONS ====================

async def create_transaction(
    session: AsyncSession,
    user_id: int,
    wallet_id: int,
    type_: TransactionType,
    amount: Decimal,
    currency: str,
    description: Optional[str] = None,
    status: TransactionStatus = TransactionStatus.COMPLETED,
) -> Transaction:
    tx = Transaction(
        transaction_id=generate_transaction_id(),
        user_id=user_id,
        wallet_id=wallet_id,
        type=type_,
        amount=amount,
        currency=currency,
        status=status,
        description=description,
        is_demo=True,
    )
    session.add(tx)
    await session.commit()
    await session.refresh(tx)
    return tx


async def get_user_transactions(
    session: AsyncSession,
    user_id: int,
    limit: int = 10,
    offset: int = 0,
) -> List[Transaction]:
    result = await session.execute(
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(desc(Transaction.created_at))
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def count_user_transactions(session: AsyncSession, user_id: int) -> int:
    result = await session.execute(
        select(func.count(Transaction.id)).where(Transaction.user_id == user_id)
    )
    return result.scalar() or 0


async def count_all_transactions(session: AsyncSession) -> int:
    result = await session.execute(select(func.count(Transaction.id)))
    return result.scalar() or 0


# ==================== ADMIN ====================

async def is_admin(session: AsyncSession, telegram_id: int) -> bool:
    result = await session.execute(
        select(Admin).where(
            and_(Admin.telegram_id == telegram_id, Admin.is_active == True)
        )
    )
    return result.scalar_one_or_none() is not None


async def create_admin(session: AsyncSession, telegram_id: int, role: str = "admin") -> Admin:
    admin = Admin(telegram_id=telegram_id, role=role, is_active=True)
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin


# ==================== AUDIT ====================

async def log_audit(
    session: AsyncSession,
    action: str,
    actor_telegram_id: Optional[int] = None,
    target_type: Optional[str] = None,
    target_id: Optional[str] = None,
    details: Optional[str] = None,
) -> None:
    log = AuditLog(
        actor_telegram_id=actor_telegram_id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )
    session.add(log)
    await session.commit()
