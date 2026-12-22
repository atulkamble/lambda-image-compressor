import os, json, uuid
import boto3
from botocore.exceptions import ClientError
s3 = boto3.client("s3")
def lambda_handler(event, context):
    body = json.loads(event.get("body") or "{}")
    if body.get("action") == "upload":
        key = str(uuid.uuid4()) + ".jpg"
        url = s3.generate_presigned_url("put_object", Params={"Bucket":os.environ["INPUT_BUCKET"],"Key":key,"ContentType":"image/jpeg"}, ExpiresIn=120)
        result = {"key":key,"url":url}
    elif body.get("action") == "status":
        key = body.get("key","")
        try:
            if str(uuid.UUID(key.removesuffix(".jpg"))) + ".jpg" != key:
                raise ValueError()
        except ValueError:
            return {"statusCode":400,"body":"Invalid key"}
        try:
            obj = s3.head_object(Bucket=os.environ["OUTPUT_BUCKET"],Key=key)
            result = {"ready":True,"size":obj["ContentLength"],"url":s3.generate_presigned_url("get_object",Params={"Bucket":os.environ["OUTPUT_BUCKET"],"Key":key},ExpiresIn=120)}
        except ClientError as e:
            if e.response["Error"]["Code"] not in ("404","NoSuchKey","NotFound"):
                raise
            result = {"ready":False}
    else:
        return {"statusCode":400,"body":"Invalid action"}
    return {"statusCode":200,"headers":{"Content-Type":"application/json"},"body":json.dumps(result)}
