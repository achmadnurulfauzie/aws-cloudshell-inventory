import argparse

from discovery_core import DEFAULT_REGION, DiscoveryContext, default_region

CATEGORIES = ["compute", "network", "database", "iam", "iam_users", "supporting"]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Discover AWS resources and export CSV files for CloudShell testing."
    )
    parser.add_argument(
        "--region",
        default=default_region(),
        help=(
            "AWS region(s) for regional services. "
            f"Accepts comma-separated list. Default: AWS_REGION/AWS_DEFAULT_REGION or {DEFAULT_REGION}."
        ),
    )
    parser.add_argument("--compute", action="store_true", help="Run compute discovery only/with selected categories.")
    parser.add_argument("--network", action="store_true", help="Run network discovery only/with selected categories.")
    parser.add_argument("--database", action="store_true", help="Run database discovery only/with selected categories.")
    parser.add_argument("--iam", action="store_true", help="Run IAM discovery only/with selected categories.")
    parser.add_argument("--iam-users", dest="iam_users", action="store_true", help="Run IAM users discovery only/with selected categories.")
    parser.add_argument("--supporting", action="store_true", help="Run supporting discovery only/with selected categories.")
    parser.add_argument("--no-zip", action="store_true", help="Skip creating the final zip file.")
    return parser.parse_args()


def selected_categories(args):
    selected = []
    for category in CATEGORIES:
        if getattr(args, category):
            selected.append(category)
    return selected or CATEGORIES


def run_category(category, ctx):
    if category == "compute":
        from aws_discovery_compute import discover_compute

        discover_compute(ctx)
    elif category == "network":
        from aws_discovery_network import discover_network

        discover_network(ctx)
    elif category == "database":
        from aws_discovery_database import discover_database

        discover_database(ctx)
    elif category == "iam":
        from aws_discovery_iam import discover_iam

        discover_iam(ctx)
    elif category == "iam_users":
        from aws_discovery_iam_users import discover_iam_users

        discover_iam_users(ctx)
    elif category == "supporting":
        from aws_discovery_supporting import discover_supporting

        discover_supporting(ctx)


def main():
    args = parse_args()
    ctx = DiscoveryContext(args.region)
    categories = selected_categories(args)

    print(f"Starting AWS discovery in regions: {', '.join(ctx.regions)}")
    print(f"Output directory: {ctx.out_dir}")
    print("Selected categories: " + ", ".join(categories))
    print("")

    for category in categories:
        run_category(category, ctx)

    summary_path = ctx.write_summary_csv()
    errors_path = ctx.write_errors_csv()
    ctx.print_summary()

    print(f"\nSummary CSV: ./{summary_path}")
    print(f"Errors CSV: ./{errors_path}")
    print(f"Results saved in: ./{ctx.out_dir}/")

    if args.no_zip:
        print("ZIP skipped because --no-zip was set.")
    else:
        zip_path = ctx.create_zip()
        print(f"ZIP created: {zip_path}")


if __name__ == "__main__":
    main()
