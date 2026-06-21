import boto3

from discovery_core import DiscoveryContext, aws_paginate, default_region, tag_name

CATEGORY = "network"


def discover_network(ctx):
    print("Discovering Network resources...")
    rows = []

    for region in ctx.regions:
        print(f"  - Region {region}")
        ec2 = boto3.client("ec2", region_name=region)

        # VPC
        vpcs, err = aws_paginate(ec2, "describe_vpcs", "Vpcs")
        if err:
            rows.append(["VPC", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "VPC", region, "ec2.describe_vpcs", err)
        else:
            ctx.add_summary(CATEGORY, "VPC", len(vpcs))
            for v in vpcs:
                rows.append(
                    [
                        "VPC",
                        region,
                        v.get("VpcId"),
                        tag_name(v.get("Tags")),
                        v.get("VpcId"),
                        v.get("CidrBlock"),
                        "-",
                        v.get("State"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                    ]
                )

        # Subnets
        subnets, err = aws_paginate(ec2, "describe_subnets", "Subnets")
        if err:
            rows.append(["Subnet", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "Subnet", region, "ec2.describe_subnets", err)
        else:
            ctx.add_summary(CATEGORY, "Subnet", len(subnets))
            for s in subnets:
                pub_priv = "Public" if s.get("MapPublicIpOnLaunch") else "Private"
                rows.append(
                    [
                        "Subnet",
                        region,
                        s.get("SubnetId"),
                        tag_name(s.get("Tags")),
                        s.get("VpcId"),
                        s.get("CidrBlock"),
                        s.get("AvailabilityZone"),
                        s.get("State"),
                        pub_priv,
                        "-",
                        s.get("SubnetId"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                    ]
                )

        # InternetGateway
        igws, err = aws_paginate(ec2, "describe_internet_gateways", "InternetGateways")
        if err:
            rows.append(["InternetGateway", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "InternetGateway", region, "ec2.describe_internet_gateways", err)
        else:
            ctx.add_summary(CATEGORY, "InternetGateway", len(igws))
            for i in igws:
                attachments = ";".join([a.get("VpcId") for a in i.get("Attachments", []) if a.get("VpcId")])
                rows.append(
                    [
                        "InternetGateway",
                        region,
                        i.get("InternetGatewayId"),
                        tag_name(i.get("Tags")),
                        attachments,
                        "-",
                        "-",
                        "-",
                        "-",
                        attachments,
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                    ]
                )

        # NatGateway
        ngws, err = aws_paginate(ec2, "describe_nat_gateways", "NatGateways")
        if err:
            rows.append(["NatGateway", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "NatGateway", region, "ec2.describe_nat_gateways", err)
        else:
            ctx.add_summary(CATEGORY, "NatGateway", len(ngws))
            for n in ngws:
                eip = ";".join([a.get("PublicIp") for a in n.get("NatGatewayAddresses", []) if a.get("PublicIp")])
                rows.append(
                    [
                        "NatGateway",
                        region,
                        n.get("NatGatewayId"),
                        tag_name(n.get("Tags")),
                        n.get("VpcId"),
                        "-",
                        "-",
                        n.get("State"),
                        "-",
                        "-",
                        n.get("SubnetId"),
                        eip,
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                    ]
                )

        # RouteTable
        route_tables, err = aws_paginate(ec2, "describe_route_tables", "RouteTables")
        if err:
            rows.append(["RouteTable", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "RouteTable", region, "ec2.describe_route_tables", err)
        else:
            ctx.add_summary(CATEGORY, "RouteTable", len(route_tables))
            for r in route_tables:
                routes = str(len(r.get("Routes", [])))
                associations = str(len(r.get("Associations", [])))
                rows.append(
                    [
                        "RouteTable",
                        region,
                        r.get("RouteTableId"),
                        tag_name(r.get("Tags")),
                        r.get("VpcId"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        routes,
                        "-",
                        "-",
                        "-",
                        associations,
                        "-",
                        "-",
                    ]
                )

        # SecurityGroup
        security_groups, err = aws_paginate(ec2, "describe_security_groups", "SecurityGroups")
        if err:
            rows.append(["SecurityGroup", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "SecurityGroup", region, "ec2.describe_security_groups", err)
        else:
            ctx.add_summary(CATEGORY, "SecurityGroup", len(security_groups))
            for sg in security_groups:
                in_rules = str(len(sg.get("IpPermissions", [])))
                out_rules = str(len(sg.get("IpPermissionsEgress", [])))
                rows.append(
                    [
                        "SecurityGroup",
                        region,
                        sg.get("GroupId"),
                        sg.get("GroupName"),
                        sg.get("VpcId"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        in_rules,
                        out_rules,
                        "-",
                        "-",
                        sg.get("Description"),
                        "-",
                    ]
                )

        # ElasticIP
        addresses, err = aws_paginate(ec2, "describe_addresses", "Addresses")
        if err:
            rows.append(["ElasticIP", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "ElasticIP", region, "ec2.describe_addresses", err)
        else:
            ctx.add_summary(CATEGORY, "ElasticIP", len(addresses))
            for e in addresses:
                rows.append(
                    [
                        "ElasticIP",
                        region,
                        e.get("AllocationId"),
                        tag_name(e.get("Tags")),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        e.get("InstanceId"),
                        e.get("NetworkInterfaceId"),
                        "-",
                        "-",
                        "-",
                        e.get("PublicIp"),
                        "-",
                        "-",
                        "-",
                    ]
                )

    headers = [
        "ResourceType",
        "Region",
        "ID",
        "Name",
        "VPC_ID",
        "CIDR",
        "AZ",
        "State",
        "Public_Private",
        "Attachment",
        "Subnet_ID",
        "EIP",
        "Routes_Summary",
        "Inbound_Rules_Count",
        "Outbound_Rules_Count",
        "Association",
        "Extra",
        "Message",
    ]
    ctx.write_csv(CATEGORY, f"network_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_network(ctx)
    ctx.write_summary_csv()
    ctx.write_errors_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
