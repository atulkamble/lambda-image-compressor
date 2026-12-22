import os
import io
import boto3
from PIL import Image, ImageOps
from urllib.parse import unquote_plus

s3 = boto3.client("s3")

def lambda_handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        if not key.lower().endswith((".jpg", ".jpeg")):
            continue
        original = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        with Image.open(io.BytesIO(original)) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            output = io.BytesIO()
            image.save(output, format="JPEG", quality=50, optimize=True)
        data = output.getvalue()
        if len(data) >= len(original):
            data = original
        s3.put_object(Bucket=os.environ["OUTPUT_BUCKET"], Key=key,
                      Body=data, ContentType="image/jpeg")
        print(f"{key}: {len(original)} -> {len(data)} bytes")
    return {"status": "completed"}
