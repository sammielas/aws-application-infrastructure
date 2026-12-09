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


def test_registered_target_health(registered_targets):
    assert len(registered_targets) == 2

    for entry in registered_targets:
        assert entry["HealthCheckPort"] == "8080"
        assert entry["TargetHealth"]["State"] == "healthy"
