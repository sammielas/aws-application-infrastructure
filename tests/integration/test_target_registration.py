import time

import pytest


pytestmark = pytest.mark.integration


def test_asg_target_group_association(
    app_asg, app_target_group
):
    assert app_asg["TargetGroupARNs"] == [
        app_target_group["TargetGroupArn"]
    ]


def test_registered_targets(app_asg, registered_targets):
    expected = {
        (
            instance["InstanceId"],
            8080,
            instance["AvailabilityZone"],
        )
        for instance in app_asg["Instances"]
    }

    actual = {
        (
            entry["Target"]["Id"],
            entry["Target"]["Port"],
            entry["Target"]["AvailabilityZone"],
        )
        for entry in registered_targets
    }

    assert len(expected) == 2
    assert len(registered_targets) == 2
    assert actual == expected


def test_registered_target_health(
    elbv2, app_target_group, app_asg
):
    expected_ids = {
        instance["InstanceId"]
        for instance in app_asg["Instances"]
    }

    assert len(expected_ids) == 2

    deadline = time.monotonic() + 120

    while True:
        response = elbv2.describe_target_health(
            TargetGroupArn=app_target_group["TargetGroupArn"]
        )

        targets = response["TargetHealthDescriptions"]

        assert len(targets) == 2
        assert {
            entry["Target"]["Id"]
            for entry in targets
        } == expected_ids

        for entry in targets:
            assert entry["Target"]["Port"] == 8080
            assert entry["HealthCheckPort"] == "8080"

        if all(
            entry["TargetHealth"]["State"] == "healthy"
            for entry in targets
        ):
            return

        remaining = deadline - time.monotonic()

        if remaining <= 0:
            pytest.fail(
                f"Targets did not become healthy within "
                f"120 seconds: {targets}"
            )

        time.sleep(min(5, remaining))
