"""Teacher account loading and password hashing."""

import base64
import binascii
import hashlib
import json
import secrets
from pathlib import Path

TEACHERS_FILE = Path(__file__).with_name("teachers.json")
PASSWORD_ITERATIONS = 600_000


class TeacherConfigError(Exception):
    """Raised when teacher accounts are missing or invalid."""


def hash_password(password: str) -> tuple[str, str]:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    return (
        base64.urlsafe_b64encode(salt).decode("ascii"),
        base64.urlsafe_b64encode(password_hash).decode("ascii")
    )


def verify_password(password: str, salt: str, expected_hash: str) -> bool:
    salt_bytes, expected_bytes = decode_password_hash(salt, expected_hash)
    actual_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt_bytes, PASSWORD_ITERATIONS
    )
    return secrets.compare_digest(actual_hash, expected_bytes)


def decode_password_hash(salt: str, expected_hash: str) -> tuple[bytes, bytes]:
    try:
        salt_bytes = base64.b64decode(salt, altchars=b"-_", validate=True)
        expected_bytes = base64.b64decode(
            expected_hash, altchars=b"-_", validate=True
        )
    except (binascii.Error, ValueError) as error:
        raise ValueError("Invalid password hash encoding") from error

    if len(salt_bytes) != 16 or len(expected_bytes) != 32:
        raise ValueError("Invalid password hash length")

    return salt_bytes, expected_bytes


def load_teachers() -> dict[str, dict[str, str]]:
    try:
        data = json.loads(TEACHERS_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise TeacherConfigError(
            "Teacher accounts are not configured. Run `python src/manage_teachers.py`."
        ) from error
    except json.JSONDecodeError as error:
        raise TeacherConfigError("Teacher account JSON is invalid.") from error

    if not isinstance(data, dict) or not isinstance(data.get("teachers"), list):
        raise TeacherConfigError("Teacher account JSON must contain a teachers list.")

    teachers: dict[str, dict[str, str]] = {}
    for teacher in data["teachers"]:
        if (
            not isinstance(teacher, dict)
            or not isinstance(teacher.get("username"), str)
            or not teacher["username"]
            or not isinstance(teacher.get("salt"), str)
            or not isinstance(teacher.get("password_hash"), str)
        ):
            raise TeacherConfigError("A teacher account entry is invalid.")

        if teacher["username"] in teachers:
            raise TeacherConfigError("Teacher usernames must be unique.")

        try:
            decode_password_hash(teacher["salt"], teacher["password_hash"])
        except ValueError as error:
            raise TeacherConfigError(
                "A teacher account password hash is invalid."
            ) from error

        teachers[teacher["username"]] = teacher

    return teachers
