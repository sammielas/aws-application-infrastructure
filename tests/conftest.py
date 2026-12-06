from pathlib import Path

import pytest

from tests.helpers.emulator_auth import (
    create_session,
    create_client,
    EXPECTED_ACCOUNT,
)


ROOT = Path(__file__).resolve().parents[1]
AUTH_DIR = ROOT / ".private" / "aws-emulator-auth"


@pytest.fixture(scope="session")
def emulator_session():
    session = create_session(AUTH_DIR)
    sts = create_client(session, "sts", AUTH_DIR)

    identity = sts.get_caller_identity()

    if identity["Account"] != EXPECTED_ACCOUNT:
        pytest.fail("Unexpected AWS account. Refusing to continue.")

    return session


@pytest.fixture(scope="session")
def ec2(emulator_session):
    return create_client(emulator_session, "ec2", AUTH_DIR)


@pytest.fixture(scope="session")
def vpc(ec2):
    matches = [
        vpc
        for page in ec2.get_paginator("describe_vpcs").paginate()
        for vpc in page["Vpcs"]
        if {"Key": "Name", "Value": "application-dev"}
        in vpc.get("Tags", [])
    ]

    assert len(matches) == 1, (
        f"Expected exactly one application-dev VPC, "
        f"found {len(matches)}"
    )

    return matches[0]


@pytest.fixture(scope="module")
def security_groups(ec2, vpc):
    expected = {
        "default",
        "application-dev-alb-sg",
        "application-dev-app-sg",
    }

    discovered = [
        group
        for page in ec2.get_paginator(
            "describe_security_groups"
        ).paginate()
        for group in page["SecurityGroups"]
        if group["VpcId"] == vpc["VpcId"]
    ]

    assert len(discovered) == len(expected)

    actual = {
        group["GroupName"]: group
        for group in discovered
    }

    assert set(actual) == expected, (
        f"Missing groups: {expected - set(actual)}; "
        f"Unexpected groups: {set(actual) - expected}"
    )

    assert len({
        group["GroupId"]
        for group in actual.values()
    }) == len(expected)

    for group in actual.values():
        assert group["OwnerId"] == EXPECTED_ACCOUNT

    return actual
