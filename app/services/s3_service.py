from typing import IO

import structlog
from botocore.exceptions import ClientError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.aws.clients import get_s3_client
from app.config import settings
from app.exceptions.errors import AWSServiceError

log = structlog.get_logger()


class S3Service:
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=0.5, max=4),
        retry=retry_if_exception_type(ClientError),
        reraise=True,
    )
    def upload_avatar(self, file_obj: IO[bytes], key: str) -> str:
        client = get_s3_client()
        try:
            client.upload_fileobj(file_obj, settings.s3_bucket, key)
        except ClientError as exc:
            raise AWSServiceError("s3", "upload_fileobj", exc) from exc
        url = f"https://{settings.s3_bucket}.s3.{settings.aws_region}.amazonaws.com/{key}"
        log.info("avatar_uploaded", bucket=settings.s3_bucket, key=key, url=url)
        return url

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=0.5, max=4),
        retry=retry_if_exception_type(ClientError),
        reraise=True,
    )
    def delete_avatar(self, key: str) -> None:
        client = get_s3_client()
        try:
            client.delete_object(Bucket=settings.s3_bucket, Key=key)
        except ClientError as exc:
            raise AWSServiceError("s3", "delete_object", exc) from exc
