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


@pytest.fixture(scope="session")
def autoscaling(emulator_session):
    return create_client(
        emulator_session, "autoscaling", AUTH_DIR
    )


@pytest.fixture(scope="module")
def app_asg(autoscaling):
    response = autoscaling.describe_auto_scaling_groups(
        AutoScalingGroupNames=["application-dev-app"]
    )

    groups = response["AutoScalingGroups"]

    assert len(groups) == 1
    assert groups[0]["AutoScalingGroupName"] == "application-dev-app"

    return groups[0]


@pytest.fixture(scope="module")
def app_launch_template(ec2):
    response = ec2.describe_launch_templates(
        LaunchTemplateNames=["application-dev-app"]
    )

    templates = response["LaunchTemplates"]

    assert len(templates) == 1

    return templates[0]


@pytest.fixture(scope="module")
def app_launch_template_version(ec2, app_launch_template):
    response = ec2.describe_launch_template_versions(
        LaunchTemplateId=app_launch_template["LaunchTemplateId"],
        Versions=[
            str(app_launch_template["LatestVersionNumber"])
        ],
    )

    versions = response["LaunchTemplateVersions"]

    assert len(versions) == 1

    return versions[0]


@pytest.fixture(scope="module")
def private_subnets(ec2, vpc):
    subnets = [
        subnet
        for page in ec2.get_paginator("describe_subnets").paginate()
        for subnet in page["Subnets"]
        if subnet["VpcId"] == vpc["VpcId"]
        and {"Key": "Tier", "Value": "private"}
        in subnet.get("Tags", [])
    ]

    assert len(subnets) == 2

    return {
        subnet["SubnetId"]: subnet
        for subnet in subnets
    }


@pytest.fixture(scope="module")
def app_instances(ec2, app_asg):
    instance_ids = [
        instance["InstanceId"]
        for instance in app_asg["Instances"]
    ]

    assert len(instance_ids) == 2
    assert len(set(instance_ids)) == 2

    response = ec2.describe_instances(
        InstanceIds=instance_ids
    )

    instances = [
        instance
        for reservation in response["Reservations"]
        for instance in reservation["Instances"]
    ]

    assert len(instances) == 2
    assert {
        instance["InstanceId"] for instance in instances
    } == set(instance_ids)

    return instances


@pytest.fixture(scope="session")
def elbv2(emulator_session):
    return create_client(emulator_session, "elbv2", AUTH_DIR)


@pytest.fixture(scope="session")
def acm(emulator_session):
    return create_client(emulator_session, "acm", AUTH_DIR)


@pytest.fixture(scope="module")
def app_alb(elbv2):
    response = elbv2.describe_load_balancers(
        Names=["application-dev-alb"]
    )

    matches = response["LoadBalancers"]

    assert len(matches) == 1
    assert matches[0]["LoadBalancerName"] == "application-dev-alb"

    return matches[0]


@pytest.fixture(scope="module")
def app_target_group(elbv2):
    response = elbv2.describe_target_groups(
        Names=["application-dev-tg"]
    )

    matches = response["TargetGroups"]

    assert len(matches) == 1
    assert matches[0]["TargetGroupName"] == "application-dev-tg"

    return matches[0]


@pytest.fixture(scope="module")
def public_subnets(ec2, vpc):
    subnets = [
        subnet
        for page in ec2.get_paginator("describe_subnets").paginate()
        for subnet in page["Subnets"]
        if subnet["VpcId"] == vpc["VpcId"]
        and {"Key": "Tier", "Value": "public"}
        in subnet.get("Tags", [])
    ]

    assert len(subnets) == 2

    return {
        subnet["SubnetId"]: subnet
        for subnet in subnets
    }


@pytest.fixture(scope="module")
def public_subnets(ec2, vpc):
    subnets = [
        subnet
        for page in ec2.get_paginator("describe_subnets").paginate()
        for subnet in page["Subnets"]
        if subnet["VpcId"] == vpc["VpcId"]
        and {"Key": "Tier", "Value": "public"}
        in subnet.get("Tags", [])
    ]

    assert len(subnets) == 2

    return {
        subnet["SubnetId"]: subnet
        for subnet in subnets
    }


@pytest.fixture(scope="module")
def app_listener(elbv2, app_alb):
    listeners = [
        listener
        for page in elbv2.get_paginator("describe_listeners").paginate(
            LoadBalancerArn=app_alb["LoadBalancerArn"]
        )
        for listener in page["Listeners"]
    ]

    assert len(listeners) == 1

    return listeners[0]


@pytest.fixture(scope="module")
def registered_targets(elbv2, app_target_group):
    response = elbv2.describe_target_health(
        TargetGroupArn=app_target_group["TargetGroupArn"]
    )

    return response["TargetHealthDescriptions"]
