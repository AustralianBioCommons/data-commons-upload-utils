#!/usr/bin/env python3
"""Issue a presigned S3 POST as a curl config. By convention, files are uploaded to <bucket>/data/<upload-label>/<data-type>"""
import argparse
import json

import boto3
from botocore.config import Config

REGION = "ap-southeast-2"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", required=True, help="S3 bucket name in ap-southeast-2")
    parser.add_argument("--profile", required=True, help="AWS profile used to sign the upload")
    parser.add_argument("--expires-in", type=int, default=604800, metavar="SECONDS", help="POST validity in seconds (default: %(default)s)")
    parser.add_argument("--upload-label", required=True, help="Transfer folder under data/. Example convention: <YYYY-MM-DD>_<Study>_ACDC_Data_Transfer")
    parser.add_argument("--data-type", required=True, help="Data type folder under the transfer. Example: lipidomic")
    args = parser.parse_args()
    if not args.profile.strip():
        parser.error("--profile requires a non-empty AWS profile name")
    if args.expires_in <= 0:
        parser.error("--expires-in must be positive")

    for component in (args.upload_label, args.data_type):
        if not component.strip() or "/" in component or component in {".", ".."}:
            parser.error("--upload-label and --data-type must each be a single folder name")

    prefix = f"data/{args.upload_label}/{args.data_type}/"
    session = boto3.Session(profile_name=args.profile, region_name=REGION)
    s3 = session.client("s3", config=Config(signature_version="s3v4"))
    # With this suffix boto3 signs a starts-with condition on the upload prefix.
    # This allows uploading e.g. multiple files in a directory.
    post = s3.generate_presigned_post(
        Bucket=args.bucket, Key=prefix + "${filename}", ExpiresIn=args.expires_in
    )

    # curl reads these literal values from its config, without shell expansion.
    # The caller appends the file field last, once per request.
    print("url =", json.dumps(post["url"]))
    for name, value in post["fields"].items():
        if name == "key":
            print("expand-form-string =", json.dumps("key=" + prefix + "{{relative}}", ensure_ascii=False))
        else:
            print("form-string =", json.dumps(f"{name}={value}", ensure_ascii=False))


if __name__ == "__main__":
    main()
