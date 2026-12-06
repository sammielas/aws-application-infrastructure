import pytest

from tests.helpers.security_normalization import (
    normalize_group_permissions,
    normalize_individual_rule,
)


pytestmark = pytest.mark.unit


def test_security_group_reference():
    reference = {
        "GroupId": "sg-123",
        "UserId": "000000000000",
    }

    group = {
        "IpPermissions": [{
            "IpProtocol": "tcp",
            "FromPort": 8080,
            "ToPort": 8080,
            "UserIdGroupPairs": [reference],
        }],
        "IpPermissionsEgress": [],
    }

    rule = {
        "IsEgress": False,
        "IpProtocol": "tcp",
        "FromPort": 8080,
        "ToPort": 8080,
        "ReferencedGroupInfo": reference,
    }

    expected = (
        "ingress", "tcp", 8080, 8080,
        "security-group", "sg-123",
    )

    assert normalize_group_permissions(group) == [expected]
    assert normalize_individual_rule(rule) == expected


def test_multiple_permission_targets():
    group = {
        "IpPermissions": [{
            "IpProtocol": "tcp",
            "FromPort": 443,
            "ToPort": 443,
            "IpRanges": [
                {"CidrIp": "10.20.1.0/24"},
                {"CidrIp": "10.20.2.0/24"},
            ],
            "Ipv6Ranges": [{"CidrIpv6": "::/0"}],
        }],
        "IpPermissionsEgress": [],
    }

    assert normalize_group_permissions(group) == [
        ("ingress", "tcp", 443, 443, "ipv4", "10.20.1.0/24"),
        ("ingress", "tcp", 443, 443, "ipv4", "10.20.2.0/24"),
        ("ingress", "tcp", 443, 443, "ipv6", "::/0"),
    ]
