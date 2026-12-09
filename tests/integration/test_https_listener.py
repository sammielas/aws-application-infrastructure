import os

import pytest


pytestmark = pytest.mark.integration


def test_https_listener_configuration(app_listener, app_alb):
    assert app_listener["Port"] == 443
    assert app_listener["Protocol"] == "HTTPS"
    assert app_listener["LoadBalancerArn"] == app_alb["LoadBalancerArn"]


def test_listener_certificate(acm, app_listener):
    expected_arn = os.environ.get("TF_VAR_certificate_arn")

    assert expected_arn, "Expected certificate ARN is missing"

    certificates = app_listener["Certificates"]

    assert len(certificates) == 1
    assert certificates[0]["CertificateArn"] == expected_arn

    certificate = acm.describe_certificate(
        CertificateArn=expected_arn
    )["Certificate"]

    assert certificate["Status"] == "ISSUED"
    assert certificate["Type"] == "IMPORTED"
    assert certificate["KeyAlgorithm"] == "RSA-2048"
    assert certificate["DomainName"] == "application.test"
    assert "application.test" in certificate["SubjectAlternativeNames"]


def test_listener_tls_policy(app_listener):
    assert (
        app_listener["SslPolicy"]
        == "ELBSecurityPolicy-TLS13-1-2-2021-06"
    )


def test_listener_forwarding(app_listener, app_target_group):
    actions = app_listener["DefaultActions"]

    assert len(actions) == 1
    assert actions[0]["Type"] == "forward"
    assert actions[0]["TargetGroupArn"] == app_target_group["TargetGroupArn"]
