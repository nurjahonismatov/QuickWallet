import pytest
from datetime import date
from utils.validators import (
    is_valid_email,
    calculate_age,
    is_age_allowed,
    parse_date,
    is_valid_name,
    is_valid_last_four,
    is_valid_amount,
)


def test_valid_email():
    assert is_valid_email("user@example.com") is True
    assert is_valid_email("invalid") is False
    assert is_valid_email("a@b.c") is False


def test_calculate_age():
    today = date(2026, 12, 2)
    assert calculate_age(date(2000, 1, 1), today) == 26
    assert calculate_age(date(2013, 12, 3), today) == 12
    assert calculate_age(date(2013, 12, 1), today) == 13


def test_age_allowed():
    assert is_age_allowed(date(2010, 1, 1), 13) is True
    assert is_age_allowed(date(2015, 1, 1), 13) is False


def test_parse_date():
    assert parse_date("15.05.1995") == date(1995, 5, 15)
    assert parse_date("1995-05-15") == date(1995, 5, 15)
    assert parse_date("15/05/1995") == date(1995, 5, 15)
    assert parse_date("invalid") is None


def test_valid_name():
    assert is_valid_name("Ali") is True
    assert is_valid_name("O'Connor") is True
    assert is_valid_name("A") is False
    assert is_valid_name("123") is False


def test_last_four():
    assert is_valid_last_four("1234") is True
    assert is_valid_last_four("12") is False
    assert is_valid_last_four("abcd") is False


def test_amount():
    ok, val = is_valid_amount("10000")
    assert ok and val == 10000.0
    ok, val = is_valid_amount("-5")
    assert not ok
