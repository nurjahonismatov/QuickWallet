from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from database import queries
from database.models import AccountStatus
from utils.validators import calculate_age, is_age_allowed
from config import get_settings
from typing import Tuple, Optional


class SecurityService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.settings = get_settings()

    async def check_user_access(self, telegram_id: int) -> Tuple[bool, Optional[str]]:
        """
        Returns (allowed, reason)
        Checks age restriction and account status.
        """
        # Check permanent age restriction first
        restriction = await queries.get_age_restriction(self.session, telegram_id)
        if restriction:
            return False, "restricted"

        user = await queries.get_user_by_telegram_id(self.session, telegram_id)
        if user:
            if user.status == AccountStatus.BLOCKED:
                return False, "blocked"
            if user.status == AccountStatus.RESTRICTED:
                return False, "restricted"
        return True, None

    async def enforce_age(
        self, telegram_id: int, dob: date
    ) -> Tuple[bool, Optional[str]]:
        """
        Check age. If under min_age, create restriction and return False.
        """
        if is_age_allowed(dob, self.settings.min_age):
            return True, None

        # Create permanent restriction
        await queries.create_age_restriction(
            self.session,
            telegram_id=telegram_id,
            reason=f"Declared age under {self.settings.min_age}",
            declared_dob=dob,
        )
        return False, "age_restricted"

    async def is_admin(self, telegram_id: int) -> bool:
        if telegram_id in self.settings.admin_id_list:
            return True
        return await queries.is_admin(self.session, telegram_id)
