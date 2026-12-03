import base64
import json
import unittest
from unittest.mock import patch

from settings import (
    _parse_cors_origins,
    _parse_ytdlp_cookies_browser,
    _validate_supabase_keys,
    _validate_supabase_url,
)


def legacy_jwt(role: str) -> str:
    payload = base64.urlsafe_b64encode(json.dumps({"role": role}).encode()).decode().rstrip("=")
    return f"header.{payload}.signature"


class SettingsValidationTests(unittest.TestCase):
    def test_accepts_https_supabase_url(self):
        self.assertEqual(
            _validate_supabase_url("https://project.supabase.co"),
            "https://project.supabase.co",
        )

    def test_allows_http_only_for_local_supabase(self):
        self.assertEqual(_validate_supabase_url("http://127.0.0.1:54321"), "http://127.0.0.1:54321")
        with self.assertRaises(RuntimeError):
            _validate_supabase_url("http://project.supabase.co")

    def test_rejects_supabase_url_with_path_or_credentials(self):
        for value in ("https://user:pass@project.supabase.co", "https://project.supabase.co/rest/v1"):
            with self.subTest(value=value), self.assertRaises(RuntimeError):
                _validate_supabase_url(value)

    def test_validates_legacy_supabase_jwt_roles(self):
        _validate_supabase_keys(legacy_jwt("service_role"), legacy_jwt("anon"))
        with self.assertRaises(RuntimeError):
            _validate_supabase_keys(legacy_jwt("anon"), legacy_jwt("anon"))

    def test_rejects_modern_key_type_mismatch(self):
        with self.assertRaises(RuntimeError):
            _validate_supabase_keys("sb_publishable_public", "sb_publishable_public_2")
        with self.assertRaises(RuntimeError):
            _validate_supabase_keys("sb_secret_server", "sb_secret_wrong")

    def test_parses_explicit_cors_origins(self):
        with patch.dict("os.environ", {"CORS_ORIGINS": "https://cliprol.example, http://localhost:5173"}):
            self.assertEqual(
                _parse_cors_origins(),
                ("https://cliprol.example", "http://localhost:5173"),
            )

    def test_browser_cookie_source_is_optional(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertIsNone(_parse_ytdlp_cookies_browser())

    def test_accepts_supported_browser_cookie_source(self):
        with patch.dict("os.environ", {"YTDLP_COOKIES_FROM_BROWSER": "firefox"}):
            self.assertEqual(_parse_ytdlp_cookies_browser(), "firefox")

    def test_rejects_unknown_browser_cookie_source(self):
        with patch.dict("os.environ", {"YTDLP_COOKIES_FROM_BROWSER": "unknown"}):
            with self.assertRaises(RuntimeError):
                _parse_ytdlp_cookies_browser()

    def test_rejects_cors_paths_and_invalid_origins(self):
        with patch.dict("os.environ", {"CORS_ORIGINS": "https://cliprol.example/path"}):
            with self.assertRaises(RuntimeError):
                _parse_cors_origins()


if __name__ == "__main__":
    unittest.main()
