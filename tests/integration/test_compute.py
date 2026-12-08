import pytest


pytestmark = pytest.mark.integration

EXPECTED_AMI = "ami-00000000000000025"
EXPECTED_INSTANCE_TYPE = "t3.micro"
EXPECTED_AZS = {"us-east-1a", "us-east-1b"}


def test_launch_template_configuration(app_launch_template_version):
    data = app_launch_template_version["LaunchTemplateData"]

    assert data["ImageId"] == EXPECTED_AMI
    assert data["InstanceType"] == EXPECTED_INSTANCE_TYPE


def test_launch_template_security(
    app_launch_template_version, security_groups
):
    data = app_launch_template_version["LaunchTemplateData"]
    app_sg = security_groups["application-dev-app-sg"]["GroupId"]

    interfaces = data["NetworkInterfaces"]

    assert len(interfaces) == 1
    assert interfaces[0]["AssociatePublicIpAddress"] is False
    assert interfaces[0]["Groups"] == [app_sg]

    metadata = data["MetadataOptions"]

    assert metadata["HttpTokens"] == "required"
    assert metadata["HttpEndpoint"] == "enabled"


def test_launch_template_storage(app_launch_template_version):
    data = app_launch_template_version["LaunchTemplateData"]

    mappings = data["BlockDeviceMappings"]

    assert len(mappings) == 1
    assert mappings[0]["DeviceName"] == "/dev/xvda"

    volume = mappings[0]["Ebs"]

    assert volume["Encrypted"] is True
    assert volume["VolumeSize"] == 10
    assert volume["VolumeType"] == "gp3"
    assert volume["DeleteOnTermination"] is True


def test_asg_capacity(app_asg):
    assert app_asg["MinSize"] == 2
    assert app_asg["DesiredCapacity"] == 2
    assert app_asg["MaxSize"] == 4
    assert app_asg["HealthCheckType"] == "EC2"


def test_asg_private_subnets(app_asg, private_subnets):
    actual = app_asg["VPCZoneIdentifier"].split(",")

    assert len(actual) == 2
    assert set(actual) == set(private_subnets)


def test_asg_launch_template(app_asg, app_launch_template):
    template = app_asg["LaunchTemplate"]

    assert (
        template["LaunchTemplateId"]
        == app_launch_template["LaunchTemplateId"]
    )

    assert (
        template["Version"]
        == str(app_launch_template["LatestVersionNumber"])
    )


def test_asg_instance_health(app_asg):
    instances = app_asg["Instances"]

    assert len(instances) == 2

    for instance in instances:
        assert instance["HealthStatus"] == "Healthy"
        assert instance["LifecycleState"] == "InService"

        assert (
            instance["LaunchTemplate"]["LaunchTemplateId"]
            == app_asg["LaunchTemplate"]["LaunchTemplateId"]
        )

        assert (
            instance["LaunchTemplate"]["Version"]
            == app_asg["LaunchTemplate"]["Version"]
        )


def test_asg_availability_zone_distribution(app_asg):
    assert len(app_asg["Instances"]) == 2

    actual = {
        instance["AvailabilityZone"]
        for instance in app_asg["Instances"]
    }

    assert actual == EXPECTED_AZS


def test_instance_configuration(app_instances):
    for instance in app_instances:
        assert instance["ImageId"] == EXPECTED_AMI
        assert instance["InstanceType"] == EXPECTED_INSTANCE_TYPE
        assert instance["State"]["Name"] == "running"


def test_instance_network_security(
    app_instances, private_subnets, security_groups, vpc
):
    app_sg = security_groups["application-dev-app-sg"]["GroupId"]

    for instance in app_instances:
        assert instance["VpcId"] == vpc["VpcId"]
        assert instance["SubnetId"] in private_subnets
        assert instance.get("PublicIpAddress") is None
        assert instance.get("PrivateIpAddress")

        assert [
            group["GroupId"]
            for group in instance["SecurityGroups"]
        ] == [app_sg]

        for interface in instance["NetworkInterfaces"]:
            assert not interface.get(
                "Association", {}
            ).get("PublicIp")

        subnet = private_subnets[instance["SubnetId"]]

        assert (
            instance["Placement"]["AvailabilityZone"]
            == subnet["AvailabilityZone"]
        )

    assert {
        instance["Placement"]["AvailabilityZone"]
        for instance in app_instances
    } == EXPECTED_AZS


def test_instance_metadata(app_instances):
    for instance in app_instances:
        metadata = instance["MetadataOptions"]

        assert metadata["State"] == "applied"
        assert metadata["HttpTokens"] == "required"
        assert metadata["HttpEndpoint"] == "enabled"
        assert metadata["HttpPutResponseHopLimit"] == 1


def test_instance_root_volumes(ec2, app_instances):
    for instance in app_instances:
        mappings = [
            mapping
            for mapping in instance["BlockDeviceMappings"]
            if mapping["DeviceName"] == "/dev/xvda"
        ]

        assert len(mappings) == 1

        attachment = mappings[0]["Ebs"]

        assert attachment["DeleteOnTermination"] is True
        assert attachment["Status"] == "attached"

        response = ec2.describe_volumes(
            VolumeIds=[attachment["VolumeId"]]
        )

        volumes = response["Volumes"]

        assert len(volumes) == 1

        volume = volumes[0]

        assert volume["Encrypted"] is True
        assert volume["Size"] == 10
        assert volume["VolumeType"] == "gp3"
        assert volume["State"] == "in-use"

        assert (
            volume["AvailabilityZone"]
            == instance["Placement"]["AvailabilityZone"]
        )

        assert len(volume["Attachments"]) == 1

        assert (
            volume["Attachments"][0]["InstanceId"]
            == instance["InstanceId"]
        )
