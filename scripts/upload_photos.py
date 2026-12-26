# /// script
# requires-python = ">=3.11"
# dependencies = ["boto3>=1.36"]
# ///
"""Copy a folder to a Cloudflare R2 bucket: uv run scripts/upload_photos.py <folder> <bucket>

Keeps the folder's own layout, skips files the bucket already has, and never deletes.
Add --preview to list what would be sent and send nothing. Needs R2_ACCOUNT_ID,
R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY in the environment.
"""

import argparse
import hashlib
import mimetypes
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import boto3
from botocore.config import Config

# One day, so that a photo taken down to protect someone does not linger in browsers.
CACHE = "public, max-age=86400"
mimetypes.add_type("image/webp", ".webp")


def connect():
    names = ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")
    if missing := [name for name in names if not os.environ.get(name)]:
        sys.exit(f"Not set: {', '.join(missing)}")
    account, key, secret = (os.environ[name] for name in names)
    return boto3.client(
        "s3",
        # The other address is for testing against a stand-in.
        endpoint_url=os.environ.get("R2_ENDPOINT") or f"https://{account}.r2.cloudflarestorage.com",
        aws_access_key_id=key,
        aws_secret_access_key=secret,
        region_name="auto",
        # R2 does not take every checksum that newer versions of boto3 add by default.
        config=Config(
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


def main(folder: Path, bucket: str, preview: bool) -> None:
    files = {
        path.relative_to(folder).as_posix(): path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not any(p.startswith(".") for p in path.relative_to(folder).parts)
    }
    if not files:
        sys.exit(f"No files in {folder}")
    r2 = connect()
    # A file sent in one piece, as here, has its MD5 as its ETag.
    there = {}
    for page in r2.get_paginator("list_objects_v2").paginate(Bucket=bucket):
        there |= {item["Key"]: item["ETag"].strip('"') for item in page.get("Contents", [])}
    new = {
        key: path
        for key, path in files.items()
        if there.get(key) != hashlib.md5(path.read_bytes()).hexdigest()
    }

    def send(key: str) -> None:
        r2.put_object(
            Bucket=bucket,
            Key=key,
            Body=new[key].read_bytes(),
            ContentType=mimetypes.guess_type(key)[0] or "application/octet-stream",
            CacheControl=CACHE,
        )

    if preview:
        print("\n".join(new))
    else:
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(send, new))
    size = sum(path.stat().st_size for path in new.values()) / 1e6
    print(
        f"{'Would send' if preview else 'Sent'} {len(new)} files ({size:.1f} MB); "
        f"{len(files) - len(new)} already in {bucket}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("bucket")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    main(args.folder, args.bucket, args.preview)
