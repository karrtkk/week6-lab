"""Utility functions with multiple logical branches used for Week 6 lab.
- safe_divide: divide with ZeroDivision protection and type validation
- classify_password_strength: simple password strength classifier
- send_discount_email: collaborates with an injected email_client (for mocking)
"""
from __future__ import annotations

import math
import re
from typing import Protocol, Optional


def safe_divide(a: float, b: float) -> float:
    """Divides *a* by *b*.
    Returns ``float('inf')`` if ``b == 0``.
    Raises ``TypeError`` if inputs are not int/float-like.
    """
    # Type validation to create additional branches for tests
    for val, name in ((a, "a"), (b, "b")):
        if not isinstance(val, (int, float)):
            raise TypeError(f"{name} must be int or float, got {type(val).__name__}")
    try:
        return a / b
    except ZeroDivisionError:
        return float('inf')


def classify_password_strength(password: str) -> str:
    """Classify a password as 'weak', 'medium', or 'strong'.

    Rules (kept intentionally simple for the lab):
    - If password is not a string -> TypeError.
    - Blank or length < 6  -> 'weak'.
    - Length >= 10 and at least 3 of the following classes -> 'strong':
        * lowercase letters
        * uppercase letters
        * digits
        * special characters (non-alnum)
    - Otherwise (>=6 with >=2 classes) -> 'medium'.

    These rules are for *practice only* and are not production-grade.
    """
    if not isinstance(password, str):
        raise TypeError("password must be a string")
    if not password or len(password) < 6:
        return "weak"

    classes = 0
    if re.search(r"[a-z]", password): classes += 1
    if re.search(r"[A-Z]", password): classes += 1
    if re.search(r"\d", password): classes += 1
    if re.search(r"[^A-Za-z0-9]", password): classes += 1

    if len(password) >= 10 and classes >= 3:
        return "strong"
    return "medium" if classes >= 2 else "weak"


class EmailClient(Protocol):
    def send(self, to: str, subject: str, body: str) -> Optional[str]:
        ...


def send_discount_email(to_email: str, percent: float, email_client: EmailClient) -> bool:
    """Send a discount email via *email_client* and return True if it appears sent.

    Branches to test:
    - invalid *to_email* or *percent* -> ValueError
    - email_client raises -> handle and return False
    - email_client returns a falsy message id -> False
    - otherwise -> True
    """
    if not isinstance(to_email, str) or not to_email or '@' not in to_email:
        raise ValueError("to_email must be a valid email string")
    if not isinstance(percent, (int, float)) or not (0 < percent <= 100):
        raise ValueError("percent must be a number in (0, 100]")

    subject = f"Exclusive {percent:.0f}% off just for you!"
    body = f"Hello! Enjoy {percent:.0f}% off with code SAVE{int(percent)}. Limited time only."

    try:
        msg_id = email_client.send(to_email, subject, body)
    except Exception:
        return False
    return bool(msg_id)
