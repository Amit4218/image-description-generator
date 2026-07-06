from dotenv import load_dotenv
from fastapi import UploadFile
from fastapi.concurrency import run_in_threadpool
import boto3

from src.config.settings import settings

load_dotenv()


class AwsS3Uploader:
    def __init__(self) -> None:
        self.s3_client = boto3.client("s3")

    async def upload_image_to_bucket(self, images: list[UploadFile]) -> list[str]:
        image_urls = []

        for image in images:
            
                await run_in_threadpool(
                    self.s3_client.upload_fileobj,
                    image.file,
                    settings.AWS_BUCKET_NAME,
                    image.filename,
                )
                image_urls.append(f"https://{settings.AWS_BUCKET_NAME}.s3.amazonaws.com/{image.filename}")
                
        return image_urls