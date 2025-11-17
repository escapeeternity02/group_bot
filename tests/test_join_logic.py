import pytest
from handlers.join_gate import generate_numeric_captcha, generate_math_captcha

def test_generate_numeric_captcha():
    s, ans = generate_numeric_captcha(4)
    assert len(s) == 4
    assert int(s) == ans

def test_generate_math_captcha():
    q, a = generate_math_captcha()
    assert isinstance(q, str)
    assert isinstance(a, int)
