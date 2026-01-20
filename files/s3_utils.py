import boto3
from django.conf import settings

if not settings.AWS_STORAGE_BUCKET_NAME:
    raise RuntimeError("AWS_STORAGE_BUCKET_NAME is not set")

s3_client = boto3.client(
    "s3",
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_S3_REGION_NAME,
)

def upload_to_s3(file_bytes: bytes, s3_key: str):
    s3_client.put_object(
        Bucket=settings.AWS_STORAGE_BUCKET_NAME,
        Key=s3_key,
        Body=file_bytes,
    )

def download_from_s3(s3_key: str) -> bytes:
    response = s3_client.get_object(
        Bucket=settings.AWS_STORAGE_BUCKET_NAME,
        Key=s3_key
    )
    return response["Body"].read()
