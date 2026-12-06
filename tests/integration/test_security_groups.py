import pytest


pytestmark = pytest.mark.integration


def test_security_group_inventory(security_groups):
    assert len(security_groups) == 3
