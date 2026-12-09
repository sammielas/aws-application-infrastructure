from configparser import ConfigParser

import boto3
from botocore.config import Config


ENDPOINT = "https://127.0.0.1:9297"
REGION = "us-east-1"
EXPECTED_ACCOUNT = "000000000000"


def create_session(auth_dir):
    credentials = auth_dir / "emulator_credentials"
    ca_bundle = auth_dir / "ca.pem"

    for path in (credentials, ca_bundle):
        if not path.is_file():
            raise RuntimeError(f"Missing authentication file: {path}")

    config = ConfigParser(interpolation=None)
    config.read(credentials)

    if not config.has_section("default"):
        raise RuntimeError("Missing default emulator profile")

    profile = config["default"]

    access_key = profile.get("aws_access_key_id", "").strip()
    secret_key = profile.get("aws_secret_access_key", "").strip()

    if not access_key or not secret_key:
        raise RuntimeError("Incomplete emulator credentials")

    return boto3.Session(
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        aws_session_token=profile.get("aws_session_token"),
        region_name=REGION,
    )


def create_client(session, service, auth_dir):
    if service not in {"sts", "ec2", "autoscaling", "elbv2", "acm"}:
        raise ValueError("Unsupported emulator service")

    return session.client(
        service,
        endpoint_url=ENDPOINT,
        verify=str(auth_dir / "ca.pem"),
        config=Config(
            connect_timeout=5,
            read_timeout=10,
            retries={"total_max_attempts": 1},
            proxies={},
        ),
    )
