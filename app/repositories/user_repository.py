import structlog
from botocore.exceptions import ClientError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.aws.clients import get_dynamodb_resource
from app.config import settings
from app.exceptions.errors import AWSServiceError, UserNotFoundError

log = structlog.get_logger()


class UserRepository:
    def _table(self):
        return get_dynamodb_resource().Table(settings.dynamodb_table)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=0.5, max=4),
        retry=retry_if_exception_type(ClientError),
        reraise=True,
    )
    def get_all(self) -> list[dict]:
        try:
            response = self._table().scan()
            return response.get("Items", [])
        except ClientError as exc:
            raise AWSServiceError("dynamodb", "scan", exc) from exc

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=0.5, max=4),
        retry=retry_if_exception_type(ClientError),
        reraise=True,
    )
    def get_by_email(self, email: str) -> dict:
        try:
            response = self._table().get_item(Key={"email": email})
        except ClientError as exc:
            raise AWSServiceError("dynamodb", "get_item", exc) from exc
        item = response.get("Item")
        if not item:
            raise UserNotFoundError(email)
        return item

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=0.5, max=4),
        retry=retry_if_exception_type(ClientError),
        reraise=True,
    )
    def create(self, data: dict) -> dict:
        try:
            self._table().put_item(Item=data)
        except ClientError as exc:
            raise AWSServiceError("dynamodb", "put_item", exc) from exc
        log.info("user_created", email=data.get("email"))
        return data
