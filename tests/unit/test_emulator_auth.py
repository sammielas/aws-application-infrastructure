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
