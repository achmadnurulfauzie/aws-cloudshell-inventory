import csv
import datetime
import os
import shutil

from botocore.exceptions import ClientError

DEFAULT_REGION = "ap-southeast-3"
JAKARTA_TZ = datetime.timezone(datetime.timedelta(hours=7), "Asia/Jakarta")


def default_region():
    return os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or DEFAULT_REGION


def safe(val, default="-"):
    if val is None or val == "":
        return default
    return str(val)


def tag_name(tags, default="-"):
    if not tags:
        return default
    for tag in tags:
        if tag.get("Key") == "Name":
            return tag.get("Value", default)
    return default


def tags_to_string(tags):
    if not tags:
        return "-"
    return ";".join([f"{tag.get('Key')}={tag.get('Value')}" for tag in tags])


def aws_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs), None
    except ClientError as e:
        return None, f"ClientError: {e.response['Error']['Code']}"
    except Exception as e:
        return None, f"Error: {str(e)}"


def aws_paginate(client, operation_name, result_key, **kwargs):
    try:
        if client.can_paginate(operation_name):
            paginator = client.get_paginator(operation_name)
            items = []
            for page in paginator.paginate(**kwargs):
                items.extend(page.get(result_key, []))
            return items, None

        operation = getattr(client, operation_name)
        result, err = aws_call(operation, **kwargs)
        if err:
            return None, err
        return result.get(result_key, []) if result else [], None
    except ClientError as e:
        return None, f"ClientError: {e.response['Error']['Code']}"
    except Exception as e:
        return None, f"Error: {str(e)}"


class DiscoveryContext:
    def __init__(self, region=None):
        self.region = region or default_region()
        self.timestamp = datetime.datetime.now(JAKARTA_TZ).strftime("%Y%m%d_%H%M%S")
        self.out_dir = f"aws_discovery_{self.timestamp}"
        self.summary_counts = {}

    def add_summary(self, category, resource_type, count):
        key = (category, resource_type)
        self.summary_counts[key] = self.summary_counts.get(key, 0) + count

    def write_csv(self, category, filename, headers, rows):
        category_dir = os.path.join(self.out_dir, category)
        os.makedirs(category_dir, exist_ok=True)
        path = os.path.join(category_dir, filename)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            if not rows:
                empty_row = ["No resources found"] + ["-"] * (len(headers) - 2) + ["No resources found"]
                writer.writerow(empty_row)
            else:
                for row in rows:
                    writer.writerow([safe(col) for col in row])
        return path

    def write_summary_csv(self):
        os.makedirs(self.out_dir, exist_ok=True)
        path = os.path.join(self.out_dir, "summary.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Category", "ResourceType", "Count"])
            if not self.summary_counts:
                writer.writerow(["-", "No resources found", 0])
            else:
                for (category, resource_type), count in sorted(self.summary_counts.items()):
                    writer.writerow([category, resource_type, count])
        return path

    def create_zip(self):
        return shutil.make_archive(self.out_dir, "zip", root_dir=".", base_dir=self.out_dir)

    def print_summary(self):
        print("\n--- Summary ---")
        if not self.summary_counts:
            print("No resources found.")
            return
        for (category, resource_type), count in sorted(self.summary_counts.items()):
            print(f"{category}/{resource_type}: {count}")
