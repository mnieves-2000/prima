import pytest

from app.exceptions.errors import UserNotFoundError
from app.repositories.user_repository import UserRepository


@pytest.fixture
def repo():
    return UserRepository()


def test_create_and_retrieve(repo: UserRepository):
    item = repo.create(
        {
            "name": "Bob",
            "email": "bob@example.com",
            "avatar_url": "https://bucket.s3.amazonaws.com/bob.png",
        }
    )
    assert item["email"] == "bob@example.com"

    fetched = repo.get_by_email(item["email"])
    assert fetched["email"] == "bob@example.com"


def test_get_all_returns_list(repo: UserRepository):
    repo.create(
        {
            "name": "Carol",
            "email": "carol@example.com",
            "avatar_url": "https://bucket.s3.amazonaws.com/carol.png",
        }
    )
    items = repo.get_all()
    assert isinstance(items, list)
    assert len(items) >= 1


def test_get_nonexistent_raises(repo: UserRepository):
    with pytest.raises(UserNotFoundError):
        repo.get_by_email("nobody@example.com")
