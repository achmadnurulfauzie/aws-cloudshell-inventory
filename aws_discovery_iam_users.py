import boto3

from discovery_core import DiscoveryContext, aws_paginate, default_region, safe

CATEGORY = "iam_users"


def _format_joined(values):
    cleaned = []
    seen = set()
    for value in values:
        if not value:
            continue
        text = str(value)
        if text in seen:
            continue
        seen.add(text)
        cleaned.append(text)
    return ";".join(cleaned) if cleaned else "-"


def discover_iam_users(ctx):
    print("Discovering IAM users resources...")
    iam = boto3.client("iam", region_name="us-east-1")  # IAM is global
    rows = []

    users, err = aws_paginate(iam, "list_users", "Users")
    if err:
        rows.append(["IAMUser", "Global", "-", "-", "-", "-", "-", err])
        ctx.add_error(CATEGORY, "IAMUser", "Global", "iam.list_users", err)
        headers = [
            "ResourceType",
            "Region",
            "UserName",
            "UserARN",
            "Groups",
            "GroupPolicies",
            "UserPolicies",
            "Message",
        ]
        ctx.write_csv(CATEGORY, f"iam_users_{ctx.timestamp}.csv", headers, rows)
        return

    ctx.add_summary(CATEGORY, "IAMUser", len(users))

    for user in users:
        username = safe(user.get("UserName"))
        user_arn = safe(user.get("Arn"))
        groups = []
        group_policies = []
        user_policies = []
        messages = []

        group_items, group_err = aws_paginate(iam, "list_groups_for_user", "Groups", UserName=username)
        if group_err:
            messages.append(f"list_groups_for_user: {group_err}")
            ctx.add_error(CATEGORY, "IAMUser", "Global", "iam.list_groups_for_user", f"{username}: {group_err}")
            group_items = []

        for group in group_items:
            group_name = group.get("GroupName")
            if not group_name:
                continue
            groups.append(group_name)

            attached_group, attached_group_err = aws_paginate(
                iam,
                "list_attached_group_policies",
                "AttachedPolicies",
                GroupName=group_name,
            )
            if attached_group_err:
                messages.append(f"list_attached_group_policies({group_name}): {attached_group_err}")
                ctx.add_error(
                    CATEGORY,
                    "IAMUser",
                    "Global",
                    "iam.list_attached_group_policies",
                    f"{username}/{group_name}: {attached_group_err}",
                )
            else:
                group_policies.extend([p.get("PolicyName") for p in attached_group])

            inline_group, inline_group_err = aws_paginate(
                iam,
                "list_group_policies",
                "PolicyNames",
                GroupName=group_name,
            )
            if inline_group_err:
                messages.append(f"list_group_policies({group_name}): {inline_group_err}")
                ctx.add_error(
                    CATEGORY,
                    "IAMUser",
                    "Global",
                    "iam.list_group_policies",
                    f"{username}/{group_name}: {inline_group_err}",
                )
            else:
                group_policies.extend(inline_group)

        attached_user, attached_user_err = aws_paginate(
            iam,
            "list_attached_user_policies",
            "AttachedPolicies",
            UserName=username,
        )
        if attached_user_err:
            messages.append(f"list_attached_user_policies: {attached_user_err}")
            ctx.add_error(
                CATEGORY,
                "IAMUser",
                "Global",
                "iam.list_attached_user_policies",
                f"{username}: {attached_user_err}",
            )
        else:
            user_policies.extend([p.get("PolicyName") for p in attached_user])

        inline_user, inline_user_err = aws_paginate(
            iam,
            "list_user_policies",
            "PolicyNames",
            UserName=username,
        )
        if inline_user_err:
            messages.append(f"list_user_policies: {inline_user_err}")
            ctx.add_error(
                CATEGORY,
                "IAMUser",
                "Global",
                "iam.list_user_policies",
                f"{username}: {inline_user_err}",
            )
        else:
            user_policies.extend(inline_user)

        rows.append(
            [
                "IAMUser",
                "Global",
                username,
                user_arn,
                _format_joined(groups),
                _format_joined(group_policies),
                _format_joined(user_policies),
                _format_joined(messages),
            ]
        )

    headers = [
        "ResourceType",
        "Region",
        "UserName",
        "UserARN",
        "Groups",
        "GroupPolicies",
        "UserPolicies",
        "Message",
    ]
    ctx.write_csv(CATEGORY, f"iam_users_{ctx.timestamp}.csv", headers, rows)


def main():
    ctx = DiscoveryContext(default_region())
    print(f"Output directory created: {ctx.out_dir}/{CATEGORY}")
    discover_iam_users(ctx)
    ctx.write_summary_csv()
    ctx.write_errors_csv()
    ctx.print_summary()
    print(f"\nDiscovery complete. Results saved in ./{ctx.out_dir}/")


if __name__ == "__main__":
    main()
