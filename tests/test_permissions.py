import pytest
from config import cfg

def test_admins_configured():
    # at least list exists
    assert isinstance(cfg.ADMIN_IDS, list)
