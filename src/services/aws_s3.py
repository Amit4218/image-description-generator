from dotenv import load_dotenv
from fastapi import UploadFile
from fastapi.concurrency import run_in_threadpool
import boto3
import uuid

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
                    f"{uuid.uuid4()}-{image.filename}",
                )
                image_urls.append(f"https://{settings.AWS_BUCKET_NAME}.s3.amazonaws.com/{image.filename}")
                
        return image_urls
    
    async def delete_image_from_bucket(self, images: list[str]) -> None:
        
        for image in images:
            
            file_name = image.split("/")[-1]
            
            await run_in_threadpool(
                self.s3_client.delete_object(
                Bucket=settings.AWS_BUCKET_NAME,    
                Key=file_name,
                )
            )