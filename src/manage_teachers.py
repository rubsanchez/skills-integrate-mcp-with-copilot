"""Add a teacher account to the local, untracked teacher account file."""

import getpass
import json
import os
from pathlib import Path

from auth import hash_password

TEACHERS_FILE = Path(__file__).with_name("teachers.json")


def main() -> None:
    username = input("Teacher username: ").strip()
    if not username:
        raise SystemExit("Username cannot be empty.")

    if TEACHERS_FILE.exists():
        try:
            data = json.loads(TEACHERS_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise SystemExit("Teacher account JSON is invalid.") from error
        if not isinstance(data, dict) or not isinstance(data.get("teachers"), list):
            raise SystemExit("Teacher account JSON must contain a teachers list.")
    else:
        data = {"teachers": []}

    if any(
        isinstance(teacher, dict) and teacher.get("username") == username
        for teacher in data["teachers"]
    ):
        raise SystemExit("That teacher username already exists.")

    password = getpass.getpass("Teacher password: ")
    if not password:
        raise SystemExit("Password cannot be empty.")
    if password != getpass.getpass("Confirm password: "):
        raise SystemExit("Passwords do not match.")

    salt, password_hash = hash_password(password)
    data["teachers"].append(
        {"username": username, "salt": salt, "password_hash": password_hash}
    )
    TEACHERS_FILE.write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8"
    )
    os.chmod(TEACHERS_FILE, 0o600)
    print(f"Added teacher account {username!r}.")


if __name__ == "__main__":
    main()
