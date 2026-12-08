"""Password security tests."""

from app.core.security import (
    hash_password,
    verify_password,
)


def test_password_is_hashed():
    password = "ExampleTestPassword123!"

    hashed = hash_password(password)

    assert hashed != password


def test_correct_password_verification():
    password = "ExampleTestPassword123!"

    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_incorrect_password_rejected():
    hashed = hash_password("CorrectPassword123!")

    assert not verify_password(
        "WrongPassword123!",
        hashed,
    )


def test_password_hashes_use_unique_salts():
    password = "ExampleTestPassword123!"

    assert hash_password(password) != hash_password(password)
