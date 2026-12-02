from sqlalchemy.ext.asyncio import AsyncSession
from database import queries
from database.models import CardBrand, User, Card
from typing import List, Optional, Tuple
import random


class CardService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_cards(self, user: User) -> List[Card]:
        return await queries.get_user_cards(self.session, user.id)

    async def add_card(
        self,
        user: User,
        nickname: str,
        brand: CardBrand,
        last_four: str,
        is_default: bool = False,
    ) -> Tuple[bool, Optional[str], Optional[Card]]:
        if not last_four.isdigit() or len(last_four) != 4:
            return False, "Last four must be 4 digits", None

        # If first card, make default
        existing = await self.list_cards(user)
        if not existing:
            is_default = True

        card = await queries.create_card(
            self.session,
            user_id=user.id,
            nickname=nickname.strip()[:50],
            brand=brand,
            last_four=last_four,
            is_default=is_default,
        )
        return True, None, card

    async def remove_card(self, user: User, card_id: int) -> bool:
        return await queries.delete_card(self.session, card_id, user.id)

    async def set_default(self, user: User, card_id: int) -> bool:
        return await queries.set_default_card(self.session, card_id, user.id)

    @staticmethod
    def generate_demo_last_four() -> str:
        return f"{random.randint(1000, 9999)}"
