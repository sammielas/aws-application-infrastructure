"""Independent acceptance checks for the AWS development VPC."""

import argparse
import os

import boto3

REGION = "eu-west-2"

EXPECTED_TAGS = {
    "Name": "application-dev-vpc",
    "Environment": "dev",
    "Project": "application-infrastructure",
    "ManagedBy": "Terraform",
}


def check(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")

    print(f"PASS: {message}")


parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=["deployed", "destroyed"])
parser.add_argument("--account", required=True)
parser.add_argument("--default-vpc", required=True)
args = parser.parse_args()

check(
    not any(k.startswith("AWS_") for k in os.environ),
    "No AWS environment overrides",
)

session = boto3.Session(
    profile_name="portfolio-dev",
    region_name=REGION,
)

identity = session.client("sts").get_caller_identity()

check(identity["Account"] == args.account, "Correct AWS account")

check(
    ":assumed-role/AWSReservedSSO_ReadOnlyAccess_"
    in identity["Arn"],
    "Read-only verification identity",
)

ec2 = session.client("ec2")

vpcs = [
    vpc
    for page in ec2.get_paginator("describe_vpcs").paginate()
    for vpc in page["Vpcs"]
]

default = [v for v in vpcs if v["IsDefault"]]
custom = [v for v in vpcs if not v["IsDefault"]]

check(
    len(default) == 1 and default[0]["VpcId"] == args.default_vpc,
    "Original default VPC preserved",
)

if args.mode == "destroyed":
    check(not custom, "No remaining custom VPCs")
    print("\nRESULT: CLEANUP VERIFIED")
    raise SystemExit(0)

check(len(custom) == 1, "Exactly one custom VPC")

vpc = custom[0]
vpc_id = vpc["VpcId"]

check(vpc["State"] == "available", "VPC available")
check(vpc["CidrBlock"] == "10.20.0.0/16", "Correct CIDR")

tags = {t["Key"]: t["Value"] for t in vpc.get("Tags", [])}

check(
    all(tags.get(k) == v for k, v in EXPECTED_TAGS.items()),
    "Required ownership tags",
)

for attribute, key in [
    ("enableDnsSupport", "EnableDnsSupport"),
    ("enableDnsHostnames", "EnableDnsHostnames"),
]:
    result = ec2.describe_vpc_attribute(
        VpcId=vpc_id,
        Attribute=attribute,
    )
    check(result[key]["Value"], f"{attribute} enabled")

filters = [{"Name": "vpc-id", "Values": [vpc_id]}]

check(
    not ec2.describe_subnets(Filters=filters)["Subnets"],
    "No subnets created",
)

check(
    not ec2.describe_internet_gateways(
        Filters=[{
            "Name": "attachment.vpc-id",
            "Values": [vpc_id],
        }]
    )["InternetGateways"],
    "No attached internet gateway",
)

print(f"\nVPC ID: {vpc_id}")
print("RESULT: DEPLOYMENT VERIFIED")
