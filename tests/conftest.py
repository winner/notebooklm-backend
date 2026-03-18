import pytest
from config.settings import settings


@pytest.fixture
def test_settings():
    return settings
