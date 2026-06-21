import boto3

from discovery_core import DiscoveryContext, aws_paginate, default_region

CATEGORY = "iam"


def discover_iam(ctx):
    print("Discovering IAM resources...")
    iam = boto3.client("iam", region_name="us-east-1")  # IAM is global
    rows = []

    # IAMInstanceProfile
    profiles, err = aws_paginate(iam, "list_instance_profiles", "InstanceProfiles")
    if err:
        rows.append(["IAMInstanceProfile", "Global", "-", "-", "-", "-", "-", err])
        ctx.add_error(CATEGORY, "IAMInstanceProfile", "Global", "iam.list_instance_profiles", err)
    else:
        ctx.add_summary(CATEGORY, "IAMInstanceProfile", len(profiles))
        for p in profiles:
            roles = ";".join([r.get("RoleName") for r in p.get("Roles", []) if r.get("RoleName")])
            rows.append(["IAMInstanceProfile", "Global", p.get("InstanceProfileName"), roles, p.get("Arn"), "-", "-", "-"])

    # Try to find EC2 roles via roles list
    roles, err = aws_paginate(iam, "list_roles", "Roles")
    if err:
        rows.append(["IAMRoleUsedByEC2", "Global", "-", "-", "-", "-", "-", err])
        ctx.add_error(CATEGORY, "IAMRoleUsedByEC2", "Global", "iam.list_roles", err)
    else:
        ec2_roles = 0
        for r in roles:
            doc = str(r.get("AssumeRolePolicyDocument", ""))
            if "ec2.amazonaws.com" in doc:
                ec2_roles += 1
                rows.append(
                    [
                        "IAMRoleUsedByEC2",
                        "Global",
                        r.get("RoleName"),
                        r.get("RoleName"),
                        r.get("Arn"),
                        "-",
                        "Has EC2 trust policy",
                        "-",
                    ]
                )
        ctx.add_summary(CATEGORY, "IAMRoleUsedByEC2", ec2_roles)

    headers = ["ResourceType", "Region", "Name", "Role", "ARN", "Attached_Policies", "Extra", "Message"]
    ctx.write_csv(CATEGORY, f"iam_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_iam(ctx)
    ctx.write_summary_csv()
    ctx.write_errors_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
