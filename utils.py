"""
utils.py
Small helper utilities: time, captcha generation, formatting.
"""

from __future__ import annotations

import random
import time
from typing import Tuple

def now_ts() -> int:
    """Return current unix timestamp (int)."""
    return int(time.time())

def generate_numeric_captcha(length: int = 4) -> Tuple[str, int]:
    """Return (captcha_str, int_answer)."""
    s = "".join(str(random.randint(0, 9)) for _ in range(length))
    return s, int(s)

def generate_math_captcha() -> Tuple[str, int]:
    """Simple math captcha like '7+3' -> 10."""
    a = random.randint(1, 9)
    b = random.randint(1, 9)
    op = random.choice(["+", "-"])
    if op == "+":
        return f"{a}+{b}", a + b
    else:
        return f"{a}-{b}", a - b
