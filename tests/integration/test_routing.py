import pytest


pytestmark = pytest.mark.integration


def attached_gateways(ec2, vpc_id):
    return [
        gateway
        for page in ec2.get_paginator(
            "describe_internet_gateways"
        ).paginate()
        for gateway in page["InternetGateways"]
        if any(
            attachment["VpcId"] == vpc_id
            for attachment in gateway["Attachments"]
        )
    ]


def test_internet_gateway(ec2, vpc):
    gateways = attached_gateways(ec2, vpc["VpcId"])

    assert len(gateways) == 1
    assert gateways[0]["Attachments"] == [
        {
            "VpcId": vpc["VpcId"],
            "State": "available",
        }
    ]


def assert_routes(table, expected):
    routes = table["Routes"]

    actual = {
        (
            route.get("DestinationCidrBlock"),
            route.get("GatewayId"),
            route.get("State"),
        )
        for route in routes
    }

    assert len(routes) == len(expected)
    assert actual == expected, (
        f"Route policy violation: {table['RouteTableId']}; "
        f"missing={expected - actual}; "
        f"unexpected={actual - expected}"
    )


def test_route_table_configuration(ec2, vpc):
    vpc_id = vpc["VpcId"]

    subnets = [
        subnet
        for page in ec2.get_paginator("describe_subnets").paginate()
        for subnet in page["Subnets"]
        if subnet["VpcId"] == vpc_id
    ]

    tables = [
        table
        for page in ec2.get_paginator("describe_route_tables").paginate()
        for table in page["RouteTables"]
        if table["VpcId"] == vpc_id
    ]

    gateways = attached_gateways(ec2, vpc_id)

    assert len(gateways) == 1
    assert len(tables) == 4
    assert len(subnets) == 4

    public_cidrs = {"10.20.1.0/24", "10.20.2.0/24"}
    private_cidrs = {"10.20.11.0/24", "10.20.12.0/24"}

    assert {s["CidrBlock"] for s in subnets} == (
        public_cidrs | private_cidrs
    )

    public_tables = set()
    private_tables = set()

    local_route = ("10.20.0.0/16", "local", "active")

    for subnet in subnets:
        matches = [
            table
            for table in tables
            if any(
                assoc.get("SubnetId") == subnet["SubnetId"]
                for assoc in table["Associations"]
            )
        ]

        assert len(matches) == 1

        table = matches[0]
        expected = {local_route}

        if subnet["CidrBlock"] in public_cidrs:
            public_tables.add(table["RouteTableId"])
            expected.add(
                ("0.0.0.0/0", gateways[0]["InternetGatewayId"], "active")
            )
        else:
            private_tables.add(table["RouteTableId"])

        assert_routes(table, expected)

    assert len(public_tables) == 1
    assert len(private_tables) == 2
    assert public_tables.isdisjoint(private_tables)

    main_tables = [
        table
        for table in tables
        if any(
            assoc.get("Main") is True
            for assoc in table["Associations"]
        )
    ]

    assert len(main_tables) == 1
    assert main_tables[0]["RouteTableId"] not in (
        public_tables | private_tables
    )

    assert_routes(main_tables[0], {local_route})
