from unittest.mock import Mock

import pytest

from tests.helpers.emulator_auth import (
    create_session,
    create_client,
)


pytestmark = pytest.mark.unit


def test_missing_credentials(tmp_path):
    (tmp_path / "ca.pem").touch()

    with pytest.raises(RuntimeError, match="Missing authentication"):
        create_session(tmp_path)


def test_missing_ca_bundle(tmp_path):
    (tmp_path / "emulator_credentials").touch()

    with pytest.raises(RuntimeError, match="Missing authentication"):
        create_session(tmp_path)


def test_missing_default_profile(tmp_path):
    (tmp_path / "ca.pem").touch()

    (tmp_path / "emulator_credentials").write_text(
        "[other]\n"
    )

    with pytest.raises(RuntimeError, match="Missing default"):
        create_session(tmp_path)


def test_incomplete_credentials(tmp_path):
    (tmp_path / "ca.pem").touch()

    (tmp_path / "emulator_credentials").write_text(
        "[default]\n"
        "aws_access_key_id = test\n"
    )

    with pytest.raises(RuntimeError, match="Incomplete"):
        create_session(tmp_path)


def test_unsupported_service(tmp_path):
    session = Mock()

    with pytest.raises(ValueError, match="Unsupported"):
        create_client(session, "s3", tmp_path)

    session.client.assert_not_called()


def test_autoscaling_client_configuration(tmp_path):
    session = Mock()

    create_client(session, "autoscaling", tmp_path)

    session.client.assert_called_once()

    args, kwargs = session.client.call_args

    assert args == ("autoscaling",)
    assert kwargs["endpoint_url"] == "https://127.0.0.1:9297"
    assert kwargs["verify"] == str(tmp_path / "ca.pem")
    assert kwargs["config"].proxies == {}
    assert kwargs["config"].connect_timeout == 5
    assert kwargs["config"].read_timeout == 10
    assert kwargs["config"].retries == {
        "total_max_attempts": 1
    }


@pytest.mark.parametrize("service", ["elbv2", "acm"])
def test_load_balancing_client_configuration(tmp_path, service):
    session = Mock()

    create_client(session, service, tmp_path)

    session.client.assert_called_once()

    args, kwargs = session.client.call_args

    assert args == (service,)
    assert kwargs["endpoint_url"] == "https://127.0.0.1:9297"
    assert kwargs["verify"] == str(tmp_path / "ca.pem")
    assert kwargs["config"].proxies == {}
    assert kwargs["config"].connect_timeout == 5
    assert kwargs["config"].read_timeout == 10
    assert kwargs["config"].retries == {
        "total_max_attempts": 1
    }
