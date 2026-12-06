import pytest

from tests.helpers.security_normalization import (
    normalize_group_permissions,
    normalize_individual_rule,
)


pytestmark = pytest.mark.unit

TARGETS = [
    ("IpRanges", "CidrIp", "CidrIpv4", "ipv4", "10.20.0.0/16"),
    ("Ipv6Ranges", "CidrIpv6", "CidrIpv6", "ipv6", "::/0"),
    ("PrefixListIds", "PrefixListId", "PrefixListId", "prefix-list", "pl-123"),
]


@pytest.mark.parametrize(
    "group_field,key,rule_field,kind,value", TARGETS
)
def test_target_normalization(
    group_field, key, rule_field, kind, value
):
    permission = {
        "IpProtocol": "tcp",
        "FromPort": 443,
        "ToPort": 443,
        group_field: [{key: value}],
    }

    group = {
        "IpPermissions": [],
        "IpPermissionsEgress": [permission],
    }

    rule = {
        "IsEgress": True,
        "IpProtocol": "tcp",
        "FromPort": 443,
        "ToPort": 443,
        rule_field: value,
    }

    expected = ("egress", "tcp", 443, 443, kind, value)

    assert normalize_group_permissions(group) == [expected]
    assert normalize_individual_rule(rule) == expected
