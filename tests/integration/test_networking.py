import pytest


pytestmark = pytest.mark.integration

EXPECTED_SUBNETS = {
    "10.20.1.0/24": ("us-east-1a", "use1-az1", "public"),
    "10.20.2.0/24": ("us-east-1b", "use1-az2", "public"),
    "10.20.11.0/24": ("us-east-1a", "use1-az1", "private"),
    "10.20.12.0/24": ("us-east-1b", "use1-az2", "private"),
}


def test_emulator_connectivity(ec2):
    response = ec2.describe_vpcs()

    assert response["ResponseMetadata"]["HTTPStatusCode"] == 200
    assert "Vpcs" in response


def test_vpc_configuration(vpc):
    assert vpc["CidrBlock"] == "10.20.0.0/16"
    assert vpc["State"] == "available"
    assert vpc["OwnerId"] == "000000000000"
    assert vpc["IsDefault"] is False


@pytest.mark.parametrize(
    "attribute,response_key",
    [
        ("enableDnsSupport", "EnableDnsSupport"),
        ("enableDnsHostnames", "EnableDnsHostnames"),
    ],
)
def test_vpc_dns(ec2, vpc, attribute, response_key):
    response = ec2.describe_vpc_attribute(
        VpcId=vpc["VpcId"],
        Attribute=attribute,
    )

    assert response[response_key]["Value"] is True


def test_subnet_configuration(ec2, vpc):
    subnets = [
        subnet
        for page in ec2.get_paginator("describe_subnets").paginate()
        for subnet in page["Subnets"]
        if subnet["VpcId"] == vpc["VpcId"]
    ]

    assert len(subnets) == 4

    actual = {}

    for subnet in subnets:
        tags = {
            tag["Key"]: tag["Value"]
            for tag in subnet.get("Tags", [])
        }

        assert subnet["MapPublicIpOnLaunch"] is False
        assert subnet["State"] == "available"
        assert subnet["CidrBlock"] not in actual

        actual[subnet["CidrBlock"]] = (
            subnet["AvailabilityZone"],
            subnet["AvailabilityZoneId"],
            tags.get("Tier"),
        )

    assert actual == EXPECTED_SUBNETS
