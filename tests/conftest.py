import os

# Force test environment BEFORE any app module is imported.
# Use explicit assignment (not setdefault) so shell env vars don't bleed in.
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
os.environ["AWS_ACCESS_KEY_ID"] = "test"
os.environ["AWS_SECRET_ACCESS_KEY"] = "test"
os.environ["AWS_ENDPOINT_URL"] = ""  # disable localstack; let moto intercept
os.environ["DYNAMODB_TABLE"] = "users-test"
os.environ["S3_BUCKET"] = "user-avatars-test"

import boto3
import pytest
from moto import mock_aws


@pytest.fixture(autouse=True)
def aws_mock():
    from app.api.deps import get_user_service

    get_user_service.cache_clear()
    with mock_aws():
        _create_dynamodb_table()
        _create_s3_bucket()
        yield


def _create_dynamodb_table() -> None:
    ddb = boto3.resource("dynamodb", region_name="us-east-1")
    ddb.create_table(
        TableName=os.environ["DYNAMODB_TABLE"],
        KeySchema=[{"AttributeName": "email", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "email", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )


def _create_s3_bucket() -> None:
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket=os.environ["S3_BUCKET"])
