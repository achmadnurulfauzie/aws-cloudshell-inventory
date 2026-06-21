import boto3

from discovery_core import DiscoveryContext, aws_call, aws_paginate, default_region, safe, tag_name, tags_to_string

CATEGORY = "compute"


def discover_compute(ctx):
    print("Discovering Compute resources...")
    rows = []

    for region in ctx.regions:
        print(f"  - Region {region}")
        ec2 = boto3.client("ec2", region_name=region)

        # EC2Instance
        reservations, err = aws_paginate(ec2, "describe_instances", "Reservations")
        if err:
            rows.append(
                [
                    "EC2Instance",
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
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    err,
                ]
            )
            ctx.add_error(CATEGORY, "EC2Instance", region, "ec2.describe_instances", err)
        else:
            instance_count = 0
            for res in reservations:
                for i in res.get("Instances", []):
                    instance_count += 1
                    iam_prof = i.get("IamInstanceProfile", {}).get("Arn", "-")
                    rows.append(
                        [
                            "EC2Instance",
                            region,
                            i.get("InstanceId"),
                            tag_name(i.get("Tags")),
                            i.get("InstanceType"),
                            i.get("State", {}).get("Name"),
                            i.get("Placement", {}).get("AvailabilityZone"),
                            i.get("VpcId"),
                            i.get("SubnetId"),
                            i.get("PrivateIpAddress"),
                            i.get("PublicIpAddress"),
                            i.get("ImageId"),
                            i.get("KeyName"),
                            iam_prof,
                            "-",
                            "-",
                            "-",
                            "-",
                            tags_to_string(i.get("Tags")),
                            "-",
                        ]
                    )
            ctx.add_summary(CATEGORY, "EC2Instance", instance_count)

        # EBSVolume
        volumes, err = aws_paginate(ec2, "describe_volumes", "Volumes")
        if err:
            rows.append(
                [
                    "EBSVolume",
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
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    err,
                ]
            )
            ctx.add_error(CATEGORY, "EBSVolume", region, "ec2.describe_volumes", err)
        else:
            ctx.add_summary(CATEGORY, "EBSVolume", len(volumes))
            for v in volumes:
                attachments = ";".join([a.get("InstanceId") for a in v.get("Attachments", []) if a.get("InstanceId")])
                rows.append(
                    [
                        "EBSVolume",
                        region,
                        v.get("VolumeId"),
                        tag_name(v.get("Tags")),
                        "-",
                        v.get("State"),
                        v.get("AvailabilityZone"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        v.get("VolumeType"),
                        v.get("Size"),
                        attachments,
                        safe(v.get("Encrypted")),
                        tags_to_string(v.get("Tags")),
                        "-",
                    ]
                )

        # KeyPair
        key_pairs, err = aws_paginate(ec2, "describe_key_pairs", "KeyPairs")
        if err:
            rows.append(
                [
                    "KeyPair",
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
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    err,
                ]
            )
            ctx.add_error(CATEGORY, "KeyPair", region, "ec2.describe_key_pairs", err)
        else:
            ctx.add_summary(CATEGORY, "KeyPair", len(key_pairs))
            for k in key_pairs:
                rows.append(
                    [
                        "KeyPair",
                        region,
                        k.get("KeyPairId"),
                        k.get("KeyName"),
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        k.get("KeyName"),
                        "-",
                        "-",
                        "-",
                        "-",
                        k.get("KeyFingerprint"),
                        tags_to_string(k.get("Tags")),
                        "-",
                    ]
                )

        # EKSCluster
        eks = boto3.client("eks", region_name=region)
        clusters, err = aws_paginate(eks, "list_clusters", "clusters")
        if err:
            rows.append(["EKSCluster", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "EKSCluster", region, "eks.list_clusters", err)
        else:
            ctx.add_summary(CATEGORY, "EKSCluster", len(clusters))
            for name in clusters:
                cluster, describe_err = aws_call(eks.describe_cluster, name=name)
                if describe_err:
                    rows.append(["EKSCluster", region, name, name, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", describe_err])
                    ctx.add_error(CATEGORY, "EKSCluster", region, "eks.describe_cluster", describe_err)
                    continue
                c = (cluster or {}).get("cluster", {})
                vpc_cfg = c.get("resourcesVpcConfig", {})
                rows.append(
                    [
                        "EKSCluster",
                        region,
                        c.get("arn"),
                        c.get("name"),
                        "-",
                        c.get("status"),
                        "-",
                        vpc_cfg.get("vpcId"),
                        ";".join(vpc_cfg.get("subnetIds", [])) if vpc_cfg.get("subnetIds") else "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        c.get("roleArn"),
                        "-",
                        c.get("version"),
                        "-",
                        "-",
                        c.get("endpoint"),
                        "-",
                    ]
                )

        # ECSCluster
        ecs = boto3.client("ecs", region_name=region)
        cluster_arns, err = aws_paginate(ecs, "list_clusters", "clusterArns")
        if err:
            rows.append(["ECSCluster", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "ECSCluster", region, "ecs.list_clusters", err)
        else:
            ctx.add_summary(CATEGORY, "ECSCluster", len(cluster_arns))
            if cluster_arns:
                described, describe_err = aws_call(ecs.describe_clusters, clusters=cluster_arns)
                if describe_err:
                    rows.append(["ECSCluster", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", describe_err])
                    ctx.add_error(CATEGORY, "ECSCluster", region, "ecs.describe_clusters", describe_err)
                else:
                    clusters_data = (described or {}).get("clusters", [])
                    for c in clusters_data:
                        rows.append(
                            [
                                "ECSCluster",
                                region,
                                c.get("clusterArn"),
                                c.get("clusterName"),
                                "-",
                                c.get("status"),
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
                                "-",
                                "-",
                                safe(c.get("registeredContainerInstancesCount"), "0"),
                                "-",
                            ]
                        )

        # ECRRepository
        ecr = boto3.client("ecr", region_name=region)
        repos, err = aws_paginate(ecr, "describe_repositories", "repositories")
        if err:
            rows.append(["ECRRepository", region, "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
            ctx.add_error(CATEGORY, "ECRRepository", region, "ecr.describe_repositories", err)
        else:
            ctx.add_summary(CATEGORY, "ECRRepository", len(repos))
            for r in repos:
                rows.append(
                    [
                        "ECRRepository",
                        region,
                        r.get("repositoryArn"),
                        r.get("repositoryName"),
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
                        "-",
                        "-",
                        safe(r.get("imageTagMutability")),
                        "-",
                        r.get("repositoryUri"),
                        "-",
                    ]
                )

    headers = [
        "ResourceType",
        "Region",
        "ID",
        "Name",
        "Instance_Type",
        "State",
        "AZ",
        "VPC_ID",
        "Subnet_ID",
        "Private_IP",
        "Public_IP",
        "AMI",
        "Key_Pair",
        "IAM_Profile",
        "Volume_Type",
        "Size_GB",
        "Attachment",
        "Extra_1",
        "Extra_2",
        "Message",
    ]
    ctx.write_csv(CATEGORY, f"compute_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_compute(ctx)
    ctx.write_summary_csv()
    ctx.write_errors_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
