from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from database import queries
from database.models import TransactionType, TransactionStatus, User
from typing import Optional, Tuple


class WalletService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_wallet_info(self, user: User) -> Optional[dict]:
        if not user.wallet:
            return None
        w = user.wallet
        return {
            "wallet_id": w.wallet_id,
            "balance": f"{w.balance:,.2f}",
            "currency": w.currency,
            "is_demo": w.is_demo,
            "status": user.status.value,
        }

    async def top_up(
        self, user: User, amount: Decimal
    ) -> Tuple[bool, Optional[str], Optional[dict]]:
        """Perform a demo top-up. Returns (success, error_message, result_data)"""
        if not user.wallet:
            return False, "Wallet not found", None

        if amount <= 0:
            return False, "Invalid amount", None

        wallet = await queries.update_wallet_balance(
            self.session, user.wallet.id, amount, operation="add"
        )
        if not wallet:
            return False, "Failed to update balance", None

        tx = await queries.create_transaction(
            self.session,
            user_id=user.id,
            wallet_id=wallet.id,
            type_=TransactionType.DEMO_TOPUP,
            amount=amount,
            currency=wallet.currency,
            description=f"Demo top-up of {amount} {wallet.currency}",
            status=TransactionStatus.COMPLETED,
        )

        return True, None, {
            "amount": f"{amount:,.2f}",
            "currency": wallet.currency,
            "balance": f"{wallet.balance:,.2f}",
            "tx_id": tx.transaction_id,
        }
