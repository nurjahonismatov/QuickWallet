from datetime import date, datetime
from email_validator import validate_email, EmailNotValidError
from typing import Tuple, Optional
import re


def is_valid_email(email: str) -> bool:
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False


def calculate_age(birth_date: date, today: Optional[date] = None) -> int:
    if today is None:
        today = date.today()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


def is_age_allowed(birth_date: date, min_age: int = 13) -> bool:
    return calculate_age(birth_date) >= min_age


def parse_date(date_str: str) -> Optional[date]:
    """Parse date in formats: DD.MM.YYYY, YYYY-MM-DD, DD/MM/YYYY"""
    formats = ["%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt).date()
        except ValueError:
            continue
    return None


def is_valid_name(name: str) -> bool:
    name = name.strip()
    if len(name) < 2 or len(name) > 50:
        return False
    # Allow letters, spaces, hyphens, apostrophes (for international names)
    return bool(re.match(r"^[a-zA-Zа-яА-ЯёЁўқғҳʻʼ' -]+$", name, re.UNICODE))


def is_valid_last_four(last_four: str) -> bool:
    return bool(re.match(r"^\d{4}$", last_four.strip()))


def is_valid_amount(amount_str: str) -> Tuple[bool, Optional[float]]:
    try:
        amount = float(amount_str.replace(",", "").replace(" ", ""))
        if amount <= 0 or amount > 100_000_000:
            return False, None
        return True, amount
    except (ValueError, TypeError):
        return False, None
