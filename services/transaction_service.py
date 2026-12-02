from sqlalchemy.ext.asyncio import AsyncSession
from database import queries
from database.models import User, Transaction, TransactionType
from typing import List, Tuple


class TransactionService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_history(
        self, user: User, page: int = 1, per_page: int = 8
    ) -> Tuple[List[Transaction], int]:
        offset = (page - 1) * per_page
        txs = await queries.get_user_transactions(
            self.session, user.id, limit=per_page, offset=offset
        )
        total = await queries.count_user_transactions(self.session, user.id)
        return txs, total

    @staticmethod
    def format_type(tx_type: TransactionType) -> str:
        mapping = {
            TransactionType.DEMO_TOPUP: "Demo Top Up",
            TransactionType.DEMO_PAYMENT: "Demo Payment",
            TransactionType.DEMO_REFUND: "Demo Refund",
            TransactionType.ADJUSTMENT: "Adjustment",
        }
        return mapping.get(tx_type, str(tx_type.value))

    @staticmethod
    def type_emoji(tx_type: TransactionType) -> str:
        mapping = {
            TransactionType.DEMO_TOPUP: "💵",
            TransactionType.DEMO_PAYMENT: "💸",
            TransactionType.DEMO_REFUND: "↩️",
            TransactionType.ADJUSTMENT: "🔧",
        }
        return mapping.get(tx_type, "📌")
