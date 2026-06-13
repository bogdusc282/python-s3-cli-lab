#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path
from typing import Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError


def get_s3_client():
    """
    Create an S3 client using the default AWS credential chain.
    This will pick up:
    - Environment variables (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_DEFAULT_REGION, etc.)
    - AWS CLI profiles configured with `aws configure`
    - Other standard AWS SDK locations
    """
    return boto3.client("s3")


def create_bucket(bucket_name: str, region: Optional[str] = None) -> None:
    s3 = get_s3_client()

    create_bucket_configuration = {}
    if region:
        # Some regions (like us-east-1) do not require/create this block
        if region != "us-east-1":
            create_bucket_configuration = {"LocationConstraint": region}

    try:
        if create_bucket_configuration:
            s3.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration=create_bucket_configuration,
            )
        else:
            s3.create_bucket(Bucket=bucket_name)

        print(f"Bucket '{bucket_name}' created successfully.")
    except ClientError as e:
        print(f"Error creating bucket: {e}")
        sys.exit(1)


def upload_file(bucket_name: str, file_path: str, key: Optional[str] = None) -> None:
    s3 = get_s3_client()
    path = Path(file_path)

    if not path.is_file():
        print(f"File not found: {file_path}")
        sys.exit(1)

    object_key = key or path.name

    try:
        s3.upload_file(str(path), bucket_name, object_key)
        print(f"Uploaded '{file_path}' to bucket '{bucket_name}' as key '{object_key}'.")
    except (BotoCoreError, ClientError) as e:
        print(f"Error uploading file: {e}")
        sys.exit(1)


def list_files(bucket_name: str) -> None:
    s3 = get_s3_client()

    try:
        response = s3.list_objects_v2(Bucket=bucket_name)
    except (BotoCoreError, ClientError) as e:
        print(f"Error listing objects: {e}")
        sys.exit(1)

    contents = response.get("Contents")
    if not contents:
        print(f"No objects found in bucket '{bucket_name}'.")
        return

    print(f"Objects in bucket '{bucket_name}':")
    for obj in contents:
        print(f"- {obj['Key']} (size: {obj['Size']} bytes)")


def download_file(bucket_name: str, key: str, destination: str) -> None:
    s3 = get_s3_client()
    dest_path = Path(destination)

    # If destination is a directory, save using the key's basename
    if dest_path.is_dir():
        dest_path = dest_path / Path(key).name

    try:
        s3.download_file(bucket_name, key, str(dest_path))
        print(f"Downloaded key '{key}' from bucket '{bucket_name}' to '{dest_path}'.")
    except (BotoCoreError, ClientError) as e:
        print(f"Error downloading file: {e}")
        sys.exit(1)


def delete_file(bucket_name: str, key: str) -> None:
    s3 = get_s3_client()

    try:
        s3.delete_object(Bucket=bucket_name, Key=key)
        print(f"Deleted key '{key}' from bucket '{bucket_name}'.")
    except (BotoCoreError, ClientError) as e:
        print(f"Error deleting file: {e}")
        sys.exit(1)


def delete_bucket(bucket_name: str, force: bool = False) -> None:
    s3 = get_s3_client()

    try: 
        if force:
            # Delete all objects in the bucket first
            response = s3.list_objects_v2(Bucket=bucket_name)
            contents = response.get("Contents", [])
            if contents:
                print(f"Deleting all objects in bucket '{bucket_name}'...")
                delete_requests = [{"Key": obj["Key"]} for obj in contents]
                s3.delete_objects(Bucket=bucket_name, Delete={"Objects": delete_requests})

        s3.delete_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' deleted successfully.")
    except (BotoCoreError, ClientError) as e:
        print(f"Error deleting bucket: {e}")
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Python S3 CLI Lab — basic AWS S3 operations for students."
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # create-bucket
    create_parser = subparsers.add_parser(
        "create-bucket", help="Create a new S3 bucket."
    )
    create_parser.add_argument("bucket_name", help="Name of the S3 bucket to create.")
    create_parser.add_argument(
        "--region",
        help=(
            "AWS region for the bucket (e.g. us-east-1, eu-central-1). "
            "If omitted, the default region from your AWS configuration is used."
        ),
    )

    # upload-file
    upload_parser = subparsers.add_parser(
        "upload-file", help="Upload a local file to an S3 bucket."
    )
    upload_parser.add_argument("bucket_name", help="Name of the target S3 bucket.")
    upload_parser.add_argument("file_path", help="Path to the local file to upload.")
    upload_parser.add_argument(
        "--key",
        help=(
            "Object key (file name) to use in S3. "
            "If omitted, the local file name is used."
        ),
    )

    # list-files
    list_parser = subparsers.add_parser(
        "list-files", help="List objects in an S3 bucket."
    )
    list_parser.add_argument("bucket_name", help="Name of the S3 bucket.")

    # download-file
    download_parser = subparsers.add_parser(
        "download-file", help="Download an object from an S3 bucket."
    )
    download_parser.add_argument("bucket_name", help="Name of the S3 bucket.")
    download_parser.add_argument("key", help="Key (file name) of the object in S3.")
    download_parser.add_argument(
        "destination",
        help=(
            "Destination path. Can be a directory or a full file path. "
            "If a directory, the file name from the key is used."
        ),
    )

    # delete-file
    delete_file_parser = subparsers.add_parser(
        "delete-file", help="Delete an object from an S3 bucket."
    )
    delete_file_parser.add_argument("bucket_name", help="Name of the S3 bucket.")
    delete_file_parser.add_argument("key", help="Key (file name) of the object in S3.")

    # delete-bucket
    delete_bucket_parser = subparsers.add_parser(
        "delete-bucket", help="Delete an S3 bucket."
    )
    delete_bucket_parser.add_argument("bucket_name", help="Name of the S3 bucket.")
    delete_bucket_parser.add_argument(
        "--force",
        action="store_true",
        help="If set, delete all objects in the bucket before deleting the bucket itself.",
    )

    return parser


def main(argv=None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "create-bucket":
        create_bucket(args.bucket_name, region=args.region)
    elif args.command == "upload-file":
        upload_file(args.bucket_name, args.file_path, key=getattr(args, "key", None))
    elif args.command == "list-files":
        list_files(args.bucket_name)
    elif args.command == "download-file":
        download_file(args.bucket_name, args.key, args.destination)
    elif args.command == "delete-file":
        delete_file(args.bucket_name, args.key)
    elif args.command == "delete-bucket":
        delete_bucket(args.bucket_name, force=getattr(args, "force", False))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()

