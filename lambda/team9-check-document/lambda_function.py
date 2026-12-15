
    
  
import csv
import hashlib
import io
import json
from urllib.parse import unquote_plus

MAX_BYTES = 1024 * 1024
REQUIRED = {"external_ref", "khmer_name", "latin_name"}


def check_document(data):
    result = {"status": "valid", "rows": 0, "invalid_rows": 0}
    if len(data) > MAX_BYTES:
        result["status"] = "too_large"
        return result
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")), strict=True)
        headers = reader.fieldnames or []
        if not REQUIRED.issubset(headers) or len(headers) != len(set(headers)):
            result["status"] = "invalid_header"
            return result
        for row in reader:
            result["rows"] += 1
            if None in row or any(not (row.get(field) or "").strip() for field in REQUIRED):
                result["invalid_rows"] += 1
        if result["invalid_rows"]:
            result["status"] = "invalid_rows"
        elif not result["rows"]:
            result["status"] = "empty"
    except (UnicodeDecodeError, csv.Error):
        result["status"] = "invalid_csv"
    return result


def process_event(event, s3):
    for record in event.get("Records", []):
        if record.get("eventName") != "ObjectCreated:Put":
            continue
        bucket = record["s3"]["bucket"]["name"]
        obj = record["s3"]["object"]
        key = unquote_plus(obj["key"])
        if not key.startswith("incoming/") or not key.endswith(".csv"):
            continue

        args = {"Bucket": bucket, "Key": key}
        version = obj.get("versionId")
        etag = obj.get("eTag")
        if version:
            args["VersionId"] = version
        elif etag:
            args["IfMatch"] = '"' + etag.strip('"') + '"'

        response = s3.get_object(**args)
        body = response["Body"]
        try:
            if response["ContentLength"] > MAX_BYTES:
                result = {"status": "too_large", "rows": 0, "invalid_rows": 0}
            else:
                result = check_document(body.read(MAX_BYTES + 1))
        finally:
            body.close()

        # Repeated events for the same object write to the same report key.
        identity = json.dumps([key, version or etag], ensure_ascii=False)
        report_key = "reports/" + hashlib.sha256(identity.encode()).hexdigest() + ".json"
        s3.put_object(Bucket=bucket, Key=report_key,
                      Body=json.dumps(result).encode(), ContentType="application/json")
        print(json.dumps({"event": "document_checked", **result}))


def lambda_handler(event, context):
    import boto3
    process_event(event, boto3.client("s3"))

