"""Tests for teacher password handling."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request

from src import auth
from src import app as app_module


class TeacherPasswordTests(unittest.TestCase):
    def test_password_hash_verifies_only_the_original_password(self):
        salt, password_hash = auth.hash_password("correct horse battery staple")

        self.assertTrue(
            auth.verify_password(
                "correct horse battery staple", salt, password_hash
            )
        )
        self.assertFalse(auth.verify_password("wrong password", salt, password_hash))

    def test_load_teachers_reads_hashes_from_json(self):
        salt, password_hash = auth.hash_password("teacher password")
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "teachers.json"
            file_path.write_text(
                json.dumps({
                    "teachers": [{
                        "username": "teacher",
                        "salt": salt,
                        "password_hash": password_hash
                    }]
                }),
                encoding="utf-8"
            )

            with patch.object(auth, "TEACHERS_FILE", file_path):
                teachers = auth.load_teachers()

        self.assertEqual(list(teachers), ["teacher"])

    def test_registration_routes_require_teacher_authentication(self):
        protected_paths = {
            ("/activities/{activity_name}/signup", "POST"),
            ("/activities/{activity_name}/unregister", "DELETE")
        }
        protected_routes = {
            (route.path, method): route
            for route in app_module.app.routes
            for method in getattr(route, "methods", set())
            if (route.path, method) in protected_paths
        }

        self.assertEqual(set(protected_routes), protected_paths)
        for route in protected_routes.values():
            self.assertTrue(
                any(
                    dependency.call is app_module.require_teacher
                    for dependency in route.dependant.dependencies
                )
            )

    def test_missing_teacher_session_is_rejected(self):
        request = Request({
            "type": "http",
            "method": "POST",
            "path": "/activities/Chess%20Club/signup",
            "headers": []
        })

        with self.assertRaises(HTTPException) as error:
            app_module.require_teacher(request)

        self.assertEqual(error.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
