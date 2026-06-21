import boto3

from discovery_core import DiscoveryContext, aws_paginate, default_region

CATEGORY = "database"


def discover_database(ctx):
    print("Discovering Database resources...")
    rows = []

    for region in ctx.regions:
        print(f"  - Region {region}")
        rds = boto3.client("rds", region_name=region)

        # RDSInstance
        instances, err = aws_paginate(rds, "describe_db_instances", "DBInstances")
        if err:
            rows.append(["RDSInstance", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "RDSInstance", region, "rds.describe_db_instances", err)
        else:
            ctx.add_summary(CATEGORY, "RDSInstance", len(instances))
            for db in instances:
                subnet_grp = db.get("DBSubnetGroup", {})
                endpoint = db.get("Endpoint", {}).get("Address", "-")
                rows.append(
                    [
                        "RDSInstance",
                        region,
                        db.get("DBInstanceIdentifier"),
                        db.get("DBInstanceIdentifier"),
                        db.get("Engine"),
                        db.get("EngineVersion"),
                        db.get("DBInstanceClass"),
                        db.get("AllocatedStorage"),
                        db.get("AvailabilityZone", "MultiAZ" if db.get("MultiAZ") else "-"),
                        subnet_grp.get("VpcId", "-"),
                        subnet_grp.get("DBSubnetGroupName", "-"),
                        "-",
                        endpoint,
                        db.get("DBInstanceStatus"),
                        "-",
                        "-",
                        "-",
                    ]
                )

        # DBSubnetGroup
        subnet_groups, err = aws_paginate(rds, "describe_db_subnet_groups", "DBSubnetGroups")
        if err:
            rows.append(["DBSubnetGroup", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "DBSubnetGroup", region, "rds.describe_db_subnet_groups", err)
        else:
            ctx.add_summary(CATEGORY, "DBSubnetGroup", len(subnet_groups))
            for sg in subnet_groups:
                subnets = ";".join([s.get("SubnetIdentifier") for s in sg.get("Subnets", []) if s.get("SubnetIdentifier")])
                rows.append(
                    [
                        "DBSubnetGroup",
                        region,
                        sg.get("DBSubnetGroupName"),
                        sg.get("DBSubnetGroupName"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        sg.get("VpcId"),
                        sg.get("DBSubnetGroupName"),
                        subnets,
                        "-",
                        sg.get("SubnetGroupStatus"),
                        "-",
                        sg.get("DBSubnetGroupDescription"),
                        "-",
                    ]
                )

        # RDSParameterGroup
        param_groups, err = aws_paginate(rds, "describe_db_parameter_groups", "DBParameterGroups")
        if err:
            rows.append(["RDSParameterGroup", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "RDSParameterGroup", region, "rds.describe_db_parameter_groups", err)
        else:
            ctx.add_summary(CATEGORY, "RDSParameterGroup", len(param_groups))
            for pg in param_groups:
                rows.append(
                    [
                        "RDSParameterGroup",
                        region,
                        pg.get("DBParameterGroupName"),
                        pg.get("DBParameterGroupName"),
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
                        pg.get("DBParameterGroupFamily"),
                        pg.get("Description"),
                        "-",
                    ]
                )

    headers = [
        "ResourceType",
        "Region",
        "ID_or_Name",
        "Name",
        "Engine",
        "Engine_Version",
        "Class",
        "Storage_GB",
        "AZ_or_MultiAZ",
        "VPC_ID",
        "Subnet_Group",
        "Subnets",
        "Endpoint",
        "Status",
        "Family",
        "Description",
        "Message",
    ]
    ctx.write_csv(CATEGORY, f"database_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_database(ctx)
    ctx.write_summary_csv()
    ctx.write_errors_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
