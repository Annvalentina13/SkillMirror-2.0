"""Password security utilities."""

from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Generate a secure password hash."""

    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str,
) -> bool:
    """Verify a password against its stored hash."""

    return password_hasher.verify(
        password,
        password_hash,
    )
