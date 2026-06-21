import boto3

from discovery_core import DiscoveryContext, aws_paginate, default_region, tag_name, tags_to_string

CATEGORY = "compute"


def discover_compute(ctx):
    print("Discovering Compute resources...")
    ec2 = boto3.client("ec2", region_name=ctx.region)
    rows = []

    # EC2Instance
    reservations, err = aws_paginate(ec2, "describe_instances", "Reservations")
    if err:
        rows.append(["EC2Instance", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        instance_count = 0
        for res in reservations:
            for i in res.get("Instances", []):
                instance_count += 1
                iam_prof = i.get("IamInstanceProfile", {}).get("Arn", "-")
                rows.append([
                    "EC2Instance", i.get("InstanceId"), tag_name(i.get("Tags")), i.get("InstanceType"),
                    i.get("State", {}).get("Name"), i.get("Placement", {}).get("AvailabilityZone"),
                    i.get("VpcId"), i.get("SubnetId"), i.get("PrivateIpAddress"), i.get("PublicIpAddress"),
                    i.get("ImageId"), i.get("KeyName"), iam_prof, "-", "-", "-", "-", "-",
                    tags_to_string(i.get("Tags")), "-"
                ])
        ctx.add_summary(CATEGORY, "EC2Instance", instance_count)

    # EBSVolume
    volumes, err = aws_paginate(ec2, "describe_volumes", "Volumes")
    if err:
        rows.append(["EBSVolume", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        ctx.add_summary(CATEGORY, "EBSVolume", len(volumes))
        for v in volumes:
            attachments = ";".join([a.get("InstanceId") for a in v.get("Attachments", [])])
            rows.append([
                "EBSVolume", v.get("VolumeId"), tag_name(v.get("Tags")), "-", v.get("State"),
                v.get("AvailabilityZone"), "-", "-", "-", "-", "-", "-", "-", v.get("VolumeType"),
                v.get("Size"), attachments, v.get("Encrypted"), "-", tags_to_string(v.get("Tags")), "-"
            ])

    # KeyPair
    key_pairs, err = aws_paginate(ec2, "describe_key_pairs", "KeyPairs")
    if err:
        rows.append(["KeyPair", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-", err])
    else:
        ctx.add_summary(CATEGORY, "KeyPair", len(key_pairs))
        for k in key_pairs:
            rows.append([
                "KeyPair", k.get("KeyPairId"), k.get("KeyName"), "-", "-", "-", "-", "-", "-", "-",
                "-", k.get("KeyName"), "-", "-", "-", "-", "-", k.get("KeyFingerprint"),
                tags_to_string(k.get("Tags")), "-"
            ])

    headers = [
        "ResourceType", "ID", "Name", "Instance_Type", "State", "AZ", "VPC_ID", "Subnet_ID",
        "Private_IP", "Public_IP", "AMI", "Key_Pair", "IAM_Profile", "Volume_Type", "Size_GB",
        "Attachment", "Encrypted", "Fingerprint", "All_Tags", "Message"
    ]
    ctx.write_csv(CATEGORY, f"compute_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_compute(ctx)
    ctx.write_summary_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
