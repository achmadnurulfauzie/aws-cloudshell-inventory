import boto3

from discovery_core import DiscoveryContext, aws_call, aws_paginate, default_region

CATEGORY = "supporting"


def discover_supporting(ctx):
    print("Discovering Supporting resources...")
    rows = []

    for region in ctx.regions:
        print(f"  - Region {region}")

        # S3Bucket (global list, but keep run once only)
        if region == ctx.regions[0]:
            s3 = boto3.client("s3", region_name=region)
            buckets, err = aws_call(s3.list_buckets)
            if err:
                rows.append(["S3Bucket", "Global", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
                ctx.add_error(CATEGORY, "S3Bucket", "Global", "s3.list_buckets", err)
            elif buckets:
                bucket_list = buckets.get("Buckets", [])
                ctx.add_summary(CATEGORY, "S3Bucket", len(bucket_list))
                for b in bucket_list:
                    name = b.get("Name")

                    loc, loc_err = aws_call(s3.get_bucket_location, Bucket=name)
                    if loc_err:
                        ctx.add_error(CATEGORY, "S3Bucket", "Global", "s3.get_bucket_location", loc_err)
                    loc_reg = loc.get("LocationConstraint") if loc else None
                    if not loc_reg:
                        loc_reg = "us-east-1"

                    ver, ver_err = aws_call(s3.get_bucket_versioning, Bucket=name)
                    if ver_err:
                        ctx.add_error(CATEGORY, "S3Bucket", "Global", "s3.get_bucket_versioning", ver_err)
                    ver_status = ver.get("Status", "Unversioned") if ver else "-"

                    enc, enc_err = aws_call(s3.get_bucket_encryption, Bucket=name)
                    if enc_err:
                        ctx.add_error(CATEGORY, "S3Bucket", "Global", "s3.get_bucket_encryption", enc_err)
                    enc_status = "Enabled" if enc else "Disabled"

                    rows.append(
                        [
                            "S3Bucket",
                            "Global",
                            name,
                            loc_reg,
                            "-",
                            "-",
                            "-",
                            ver_status,
                            enc_status,
                            "-",
                            "-",
                            "-",
                            "-",
                            "-",
                            "-",
                            "-",
                        ]
                    )

        # LoadBalancer
        elbv2 = boto3.client("elbv2", region_name=region)
        load_balancers, err = aws_paginate(elbv2, "describe_load_balancers", "LoadBalancers")
        if err:
            rows.append(["LoadBalancer", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "LoadBalancer", region, "elbv2.describe_load_balancers", err)
        else:
            ctx.add_summary(CATEGORY, "LoadBalancer", len(load_balancers))
            for lb in load_balancers:
                rows.append(
                    [
                        "LoadBalancer",
                        region,
                        lb.get("LoadBalancerName"),
                        region,
                        lb.get("Type"),
                        lb.get("Scheme"),
                        lb.get("VpcId"),
                        lb.get("State", {}).get("Code"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        lb.get("DNSName"),
                        "-",
                    ]
                )

        # TargetGroup
        target_groups, err = aws_paginate(elbv2, "describe_target_groups", "TargetGroups")
        if err:
            rows.append(["TargetGroup", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "TargetGroup", region, "elbv2.describe_target_groups", err)
        else:
            ctx.add_summary(CATEGORY, "TargetGroup", len(target_groups))
            for tg in target_groups:
                rows.append(
                    [
                        "TargetGroup",
                        region,
                        tg.get("TargetGroupName"),
                        region,
                        tg.get("TargetType"),
                        "-",
                        tg.get("VpcId"),
                        "-",
                        "-",
                        tg.get("Protocol"),
                        tg.get("Port"),
                        tg.get("HealthCheckProtocol"),
                        "-",
                        "-",
                        "-",
                        "-",
                    ]
                )

        # CloudWatchLogGroup
        logs = boto3.client("logs", region_name=region)
        log_groups, err = aws_paginate(logs, "describe_log_groups", "logGroups")
        if err:
            rows.append(["CloudWatchLogGroup", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "CloudWatchLogGroup", region, "logs.describe_log_groups", err)
        else:
            ctx.add_summary(CATEGORY, "CloudWatchLogGroup", len(log_groups))
            for lg in log_groups:
                rows.append(
                    [
                        "CloudWatchLogGroup",
                        region,
                        lg.get("logGroupName"),
                        region,
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        lg.get("retentionInDays", "Never expire"),
                        "-",
                        "-",
                    ]
                )

    # Route53HostedZone (global, run once)
    r53 = boto3.client("route53", region_name="us-east-1")
    zones, err = aws_paginate(r53, "list_hosted_zones", "HostedZones")
    if err:
        rows.append(["Route53HostedZone", "Global", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
        ctx.add_error(CATEGORY, "Route53HostedZone", "Global", "route53.list_hosted_zones", err)
    else:
        ctx.add_summary(CATEGORY, "Route53HostedZone", len(zones))
        for z in zones:
            pub_priv = "Private" if z.get("Config", {}).get("PrivateZone") else "Public"
            rows.append(
                [
                    "Route53HostedZone",
                    "Global",
                    z.get("Name"),
                    "Global",
                    pub_priv,
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    z.get("ResourceRecordSetCount"),
                    "-",
                    z.get("Id"),
                    "-",
                ]
            )

    headers = [
        "ResourceType",
        "Region",
        "Name",
        "Region_Detail",
        "Type",
        "Scheme",
        "VPC_ID",
        "State_or_Versioning",
        "Encryption",
        "Protocol",
        "Port",
        "Health_Check",
        "Record_Count",
        "Retention_Days",
        "Extra",
        "Message",
    ]
    ctx.write_csv(CATEGORY, f"supporting_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_supporting(ctx)
    ctx.write_summary_csv()
    ctx.write_errors_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
