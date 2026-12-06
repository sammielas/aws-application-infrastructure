import pytest

from tests.helpers.security_normalization import (
    normalize_group_permissions,
    normalize_individual_rule,
)


pytestmark = pytest.mark.unit

HTTPS = ("ingress", "tcp", 443, 443, "ipv4", "0.0.0.0/0")


def test_group_permission_normalization():
    group = {
        "IpPermissions": [
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            }
        ],
        "IpPermissionsEgress": [],
    }

    assert normalize_group_permissions(group) == [HTTPS]


def test_individual_rule_normalization():
    rule = {
        "IsEgress": False,
        "IpProtocol": "tcp",
        "FromPort": 443,
        "ToPort": 443,
        "CidrIpv4": "0.0.0.0/0",
    }

    assert normalize_individual_rule(rule) == HTTPS


def test_empty_group_normalization():
    group = {
        "IpPermissions": [],
        "IpPermissionsEgress": [],
    }

    assert normalize_group_permissions(group) == []


def test_permission_without_target_fails():
    group = {
        "IpPermissions": [],
        "IpPermissionsEgress": [
            {
                "IpProtocol": "tcp",
                "FromPort": 8080,
                "ToPort": 8080,
            }
        ],
    }

    with pytest.raises(AssertionError, match="no identifiable target"):
        normalize_group_permissions(group)


def test_individual_rule_without_target_fails():
    rule = {
        "IsEgress": True,
        "IpProtocol": "tcp",
        "FromPort": 8080,
        "ToPort": 8080,
    }

    with pytest.raises(AssertionError, match="exactly one"):
        normalize_individual_rule(rule)


def test_ambiguous_rule_target_fails():
    rule = {
        "IsEgress": False,
        "IpProtocol": "tcp",
        "FromPort": 443,
        "ToPort": 443,
        "CidrIpv4": "0.0.0.0/0",
        "CidrIpv6": "::/0",
    }

    with pytest.raises(AssertionError, match="exactly one"):
        normalize_individual_rule(rule)
