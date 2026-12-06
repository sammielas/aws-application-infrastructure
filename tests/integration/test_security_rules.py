import pytest

from tests.helpers.security_normalization import (
    normalize_group_permissions,
    normalize_individual_rule,
)
from tests.helpers.security_policy import assert_exact_policy


pytestmark = pytest.mark.integration

GROUP_NAMES = [
    "default",
    "application-dev-alb-sg",
    "application-dev-app-sg",
]

EXPECTED_ACCOUNT = "000000000000"


@pytest.fixture(scope="module")
def expected_policy(security_groups):
    alb = security_groups["application-dev-alb-sg"]["GroupId"]
    app = security_groups["application-dev-app-sg"]["GroupId"]

    return {
        "default": [],
        "application-dev-alb-sg": [
            ("ingress", "tcp", 443, 443, "ipv4", "0.0.0.0/0"),
            ("egress", "tcp", 8080, 8080, "security-group", app),
        ],
        "application-dev-app-sg": [
            ("ingress", "tcp", 8080, 8080, "security-group", alb),
        ],
    }


@pytest.mark.parametrize("name", GROUP_NAMES)
def test_group_level_policy(security_groups, expected_policy, name):
    group = security_groups[name]

    for field in ("IpPermissions", "IpPermissionsEgress"):
        for permission in group[field]:
            for reference in permission.get("UserIdGroupPairs", []):
                assert reference["UserId"] == EXPECTED_ACCOUNT

    actual = normalize_group_permissions(group)

    assert_exact_policy(actual, expected_policy[name])


@pytest.mark.parametrize("name", GROUP_NAMES)
def test_rule_level_policy(
    ec2, security_groups, expected_policy, name
):
    group_id = security_groups[name]["GroupId"]

    rules = [
        rule
        for page in ec2.get_paginator(
            "describe_security_group_rules"
        ).paginate()
        for rule in page["SecurityGroupRules"]
        if rule["GroupId"] == group_id
    ]

    for rule in rules:
        assert rule["GroupOwnerId"] == EXPECTED_ACCOUNT

        if "ReferencedGroupInfo" in rule:
            assert (
                rule["ReferencedGroupInfo"]["UserId"]
                == EXPECTED_ACCOUNT
            )

    actual = [
        normalize_individual_rule(rule)
        for rule in rules
    ]

    assert_exact_policy(actual, expected_policy[name])
