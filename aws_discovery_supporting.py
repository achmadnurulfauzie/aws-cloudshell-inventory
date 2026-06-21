import boto3

from discovery_core import DiscoveryContext, aws_call, aws_paginate, default_region

CATEGORY = "supporting"


def discover_supporting(ctx):
    print("Discovering Supporting resources...")
    rows = []

    # S3Bucket
    s3 = boto3.client("s3", region_name=ctx.region)
    buckets, err = aws_call(s3.list_buckets)
    if err:
        rows.append(["S3Bucket", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    elif buckets:
        bucket_list = buckets.get("Buckets", [])
        ctx.add_summary(CATEGORY, "S3Bucket", len(bucket_list))
        for b in bucket_list:
            name = b.get("Name")

            # Check region
            loc, _ = aws_call(s3.get_bucket_location, Bucket=name)
            loc_reg = loc.get("LocationConstraint") if loc else None
            if not loc_reg:
                loc_reg = "us-east-1"

            # Check versioning
            ver, _ = aws_call(s3.get_bucket_versioning, Bucket=name)
            ver_status = ver.get("Status", "Unversioned") if ver else "-"

            # Check encryption
            enc, _ = aws_call(s3.get_bucket_encryption, Bucket=name)
            enc_status = "Enabled" if enc else "Disabled"

            rows.append([
                "S3Bucket", name, loc_reg, "-", "-", "-", "-", ver_status, enc_status, "-", "-", "-", "-", "-", "-", "-"
            ])

    # LoadBalancer
    elbv2 = boto3.client("elbv2", region_name=ctx.region)
    load_balancers, err = aws_paginate(elbv2, "describe_load_balancers", "LoadBalancers")
    if err:
        rows.append(["LoadBalancer", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        ctx.add_summary(CATEGORY, "LoadBalancer", len(load_balancers))
        for lb in load_balancers:
            rows.append([
                "LoadBalancer", lb.get("LoadBalancerName"), ctx.region, lb.get("Type"), lb.get("Scheme"),
                lb.get("VpcId"), lb.get("State", {}).get("Code"), "-", "-", "-", "-", "-", "-", "-",
                lb.get("DNSName"), "-"
            ])

    # TargetGroup
    target_groups, err = aws_paginate(elbv2, "describe_target_groups", "TargetGroups")
    if err:
        rows.append(["TargetGroup", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        ctx.add_summary(CATEGORY, "TargetGroup", len(target_groups))
        for tg in target_groups:
            rows.append([
                "TargetGroup", tg.get("TargetGroupName"), ctx.region, tg.get("TargetType"), "-",
                tg.get("VpcId"), "-", "-", "-", tg.get("Protocol"), tg.get("Port"), tg.get("HealthCheckProtocol"),
                "-", "-", "-", "-"
            ])

    # Route53HostedZone
    r53 = boto3.client("route53", region_name="us-east-1")  # Route53 is global
    zones, err = aws_paginate(r53, "list_hosted_zones", "HostedZones")
    if err:
        rows.append(["Route53HostedZone", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        ctx.add_summary(CATEGORY, "Route53HostedZone", len(zones))
        for z in zones:
            pub_priv = "Private" if z.get("Config", {}).get("PrivateZone") else "Public"
            rows.append([
                "Route53HostedZone", z.get("Name"), "Global", pub_priv, "-", "-", "-", "-", "-", "-", "-", "-",
                z.get("ResourceRecordSetCount"), "-", z.get("Id"), "-"
            ])

    # CloudWatchLogGroup
    logs = boto3.client("logs", region_name=ctx.region)
    log_groups, err = aws_paginate(logs, "describe_log_groups", "logGroups")
    if err:
        rows.append(["CloudWatchLogGroup", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        ctx.add_summary(CATEGORY, "CloudWatchLogGroup", len(log_groups))
        for lg in log_groups:
            rows.append([
                "CloudWatchLogGroup", lg.get("logGroupName"), ctx.region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-",
                lg.get("retentionInDays", "Never expire"), "-", "-"
            ])

    headers = [
        "ResourceType", "Name", "Region", "Type", "Scheme", "VPC_ID", "State", "Versioning",
        "Encryption", "Protocol", "Port", "Health_Check", "Record_Count", "Retention_Days", "Extra", "Message"
    ]
    ctx.write_csv(CATEGORY, f"supporting_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_supporting(ctx)
    ctx.write_summary_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
