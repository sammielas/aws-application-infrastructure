def normalize_group_permissions(group):
    rules = []

    for direction, field in (
        ("ingress", "IpPermissions"),
        ("egress", "IpPermissionsEgress"),
    ):
        for permission in group[field]:
            base = (
                direction,
                permission["IpProtocol"],
                permission.get("FromPort"),
                permission.get("ToPort"),
            )

            targets = []

            for field_name, kind, key in (
                ("IpRanges", "ipv4", "CidrIp"),
                ("Ipv6Ranges", "ipv6", "CidrIpv6"),
                ("PrefixListIds", "prefix-list", "PrefixListId"),
                ("UserIdGroupPairs", "security-group", "GroupId"),
            ):
                for item in permission.get(field_name, []):
                    targets.append((kind, item[key]))

            assert targets, (
                f"Permission has no identifiable target: "
                f"{permission}"
            )

            for target in targets:
                rules.append(base + target)

    return rules


def normalize_individual_rule(rule):
    assert isinstance(rule["IsEgress"], bool)

    direction = "egress" if rule["IsEgress"] else "ingress"

    base = (
        direction,
        rule["IpProtocol"],
        rule.get("FromPort"),
        rule.get("ToPort"),
    )

    targets = []

    for field, kind in (
        ("CidrIpv4", "ipv4"),
        ("CidrIpv6", "ipv6"),
        ("PrefixListId", "prefix-list"),
    ):
        if field in rule:
            targets.append((kind, rule[field]))

    if "ReferencedGroupInfo" in rule:
        targets.append(
            (
                "security-group",
                rule["ReferencedGroupInfo"]["GroupId"],
            )
        )

    assert len(targets) == 1, (
        f"Expected exactly one rule target: {rule}"
    )

    return base + targets[0]
