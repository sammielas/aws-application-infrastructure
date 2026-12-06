import pytest

from tests.helpers.security_policy import assert_exact_policy


pytestmark = pytest.mark.unit

HTTPS = ("ingress", "tcp", 443, 443, "ipv4", "0.0.0.0/0")
SSH = ("ingress", "tcp", 22, 22, "ipv4", "0.0.0.0/0")


def test_approved_policy_passes():
    assert_exact_policy([HTTPS], [HTTPS])


def test_unexpected_rule_fails():
    with pytest.raises(AssertionError, match="unexpected"):
        assert_exact_policy([HTTPS, SSH], [HTTPS])


def test_missing_rule_fails():
    with pytest.raises(AssertionError, match="missing"):
        assert_exact_policy([], [HTTPS])


def test_duplicate_rule_fails():
    with pytest.raises(AssertionError, match="unexpected"):
        assert_exact_policy([HTTPS, HTTPS], [HTTPS])


def test_empty_policy_passes():
    assert_exact_policy([], [])


def test_unrestricted_egress_fails():
    unrestricted = (
        "egress", "-1", None, None, "ipv4", "0.0.0.0/0"
    )

    with pytest.raises(AssertionError, match="unexpected"):
        assert_exact_policy([unrestricted], [])
