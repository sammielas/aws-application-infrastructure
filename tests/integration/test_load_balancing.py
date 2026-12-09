import pytest


pytestmark = pytest.mark.integration


def test_alb_network_configuration(
    app_alb, vpc, public_subnets
):
    assert app_alb["VpcId"] == vpc["VpcId"]
    assert app_alb["Scheme"] == "internet-facing"
    assert app_alb["Type"] == "application"
    assert app_alb["IpAddressType"] == "ipv4"
    assert app_alb["State"]["Code"] == "active"

    zones = app_alb["AvailabilityZones"]

    assert len(zones) == 2
    assert {
        zone["SubnetId"] for zone in zones
    } == set(public_subnets)

    assert {
        zone["ZoneName"] for zone in zones
    } == {"us-east-1a", "us-east-1b"}


def test_alb_security_group_attachment(
    app_alb, security_groups
):
    expected = security_groups[
        "application-dev-alb-sg"
    ]["GroupId"]

    assert app_alb["SecurityGroups"] == [expected]


def test_alb_attributes(elbv2, app_alb):
    response = elbv2.describe_load_balancer_attributes(
        LoadBalancerArn=app_alb["LoadBalancerArn"]
    )

    attributes = {
        item["Key"]: item["Value"]
        for item in response["Attributes"]
    }

    expected = {
        "deletion_protection.enabled": "true",
        "routing.http.drop_invalid_header_fields.enabled": "true",
        "routing.http2.enabled": "true",
        "load_balancing.cross_zone.enabled": "true",
        "routing.http.desync_mitigation_mode": "defensive",
    }

    for key, value in expected.items():
        assert attributes.get(key) == value, key


def test_target_group_configuration(
    elbv2, app_target_group, app_alb, vpc
):
    target = app_target_group

    assert target["VpcId"] == vpc["VpcId"]
    assert target["Protocol"] == "HTTP"
    assert target["Port"] == 8080
    assert target["TargetType"] == "instance"
    assert target["LoadBalancerArns"] == [
        app_alb["LoadBalancerArn"]
    ]

    response = elbv2.describe_target_group_attributes(
        TargetGroupArn=target["TargetGroupArn"]
    )

    attributes = {
        item["Key"]: item["Value"]
        for item in response["Attributes"]
    }

    assert attributes["deregistration_delay.timeout_seconds"] == "30"
    assert attributes["stickiness.enabled"] == "false"


def test_target_group_health_check(app_target_group):
    target = app_target_group

    assert target["HealthCheckEnabled"] is True
    assert target["HealthCheckProtocol"] == "HTTP"
    assert target["HealthCheckPort"] == "traffic-port"
    assert target["HealthCheckPath"] == "/health"
    assert target["HealthCheckIntervalSeconds"] == 30
    assert target["HealthCheckTimeoutSeconds"] == 5
    assert target["HealthyThresholdCount"] == 2
    assert target["UnhealthyThresholdCount"] == 2
    assert target["Matcher"]["HttpCode"] == "200"
