"""Validated application settings loaded from environment variables."""

import base64
import json
import os
from dataclasses import dataclass
from urllib.parse import urlsplit

from dotenv import load_dotenv

load_dotenv()


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Missing required backend environment variable: {name}")
    return value.strip()


def _validate_supabase_url(value: str) -> str:
    try:
        parsed = urlsplit(value)
        hostname = parsed.hostname
        parsed.port  # Trigger validation of malformed ports.
    except ValueError as exc:
        raise RuntimeError("SUPABASE_URL must be a valid absolute URL.") from exc

    if parsed.scheme not in {"https", "http"} or not hostname:
        raise RuntimeError("SUPABASE_URL must be an absolute HTTP(S) URL.")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise RuntimeError("SUPABASE_URL must not contain credentials, query, or fragment.")
    if parsed.path not in {"", "/"}:
        raise RuntimeError("SUPABASE_URL must not contain a path.")
    if parsed.scheme == "http" and hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise RuntimeError("SUPABASE_URL must use HTTPS outside local development.")
    return value.rstrip("/")


def _legacy_jwt_role(key: str) -> str | None:
    """Read an unverified JWT role claim for configuration sanity checks only."""
    parts = key.split(".")
    if len(parts) != 3:
        return None
    try:
        payload = parts[1] + "=" * (-len(parts[1]) % 4)
        claims = json.loads(base64.urlsafe_b64decode(payload))
    except (ValueError, json.JSONDecodeError, TypeError):
        return None
    return claims.get("role") if isinstance(claims, dict) else None


def _validate_supabase_keys(service_role_key: str, publishable_key: str) -> None:
    if service_role_key == publishable_key:
        raise RuntimeError(
            "SUPABASE_SERVICE_ROLE_KEY and SUPABASE_PUBLISHABLE_KEY must be different keys."
        )

    if service_role_key.startswith("sb_publishable_"):
        raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY must be a server-only secret key.")
    if publishable_key.startswith("sb_secret_"):
        raise RuntimeError("SUPABASE_PUBLISHABLE_KEY must be a public publishable/anon key.")

    service_role = _legacy_jwt_role(service_role_key)
    publishable_role = _legacy_jwt_role(publishable_key)
    if service_role_key.count(".") == 2 and service_role != "service_role":
        raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY is not a service_role JWT.")
    if publishable_key.count(".") == 2 and publishable_role != "anon":
        raise RuntimeError("SUPABASE_PUBLISHABLE_KEY is not an anon JWT.")


def _parse_cors_origins() -> tuple[str, ...]:
    configured = os.getenv("CORS_ORIGINS")
    if configured is None or not configured.strip():
        # Safe local-development default. Production deployments should set
        # CORS_ORIGINS explicitly to their frontend origins.
        return ("http://localhost:5173",)

    origins = []
    for raw_origin in configured.split(","):
        origin = raw_origin.strip()
        if not origin:
            continue
        try:
            parsed = urlsplit(origin)
            hostname = parsed.hostname
            parsed.port
        except ValueError as exc:
            raise RuntimeError(f"Invalid CORS origin: {origin}") from exc

        if (
            parsed.scheme not in {"http", "https"}
            or not hostname
            or parsed.username
            or parsed.password
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            raise RuntimeError(f"CORS_ORIGINS entries must be plain HTTP(S) origins: {origin}")
        origins.append(f"{parsed.scheme}://{parsed.netloc}")

    if not origins:
        raise RuntimeError("CORS_ORIGINS must contain at least one valid origin.")
    return tuple(dict.fromkeys(origins))


def _parse_ytdlp_cookies_browser() -> str | None:
    """Return an explicitly configured local browser for yt-dlp cookies."""
    browser = os.getenv("YTDLP_COOKIES_FROM_BROWSER", "").strip().lower()
    if not browser:
        return None

    supported = {"brave", "chrome", "chromium", "edge", "firefox", "opera", "safari", "vivaldi", "whale"}
    if browser not in supported:
        choices = ", ".join(sorted(supported))
        raise RuntimeError(
            f"YTDLP_COOKIES_FROM_BROWSER must be one of: {choices}."
        )
    return browser


def _parse_upload_limit() -> int:
    raw_value = os.getenv("MAX_UPLOAD_BYTES", str(3 * 1024 * 1024 * 1024))
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise RuntimeError("MAX_UPLOAD_BYTES must be a positive integer.") from exc
    if value <= 0:
        raise RuntimeError("MAX_UPLOAD_BYTES must be a positive integer.")
    return value


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_service_role_key: str
    supabase_publishable_key: str
    cors_origins: tuple[str, ...]
    max_upload_bytes: int
    ytdlp_cookies_from_browser: str | None


def load_settings() -> Settings:
    """Load and validate all backend configuration in one place."""
    supabase_url = _validate_supabase_url(_required_env("SUPABASE_URL"))
    service_role_key = _required_env("SUPABASE_SERVICE_ROLE_KEY")
    publishable_key = _required_env("SUPABASE_PUBLISHABLE_KEY")
    _validate_supabase_keys(service_role_key, publishable_key)

    return Settings(
        supabase_url=supabase_url,
        supabase_service_role_key=service_role_key,
        supabase_publishable_key=publishable_key,
        cors_origins=_parse_cors_origins(),
        max_upload_bytes=_parse_upload_limit(),
        ytdlp_cookies_from_browser=_parse_ytdlp_cookies_browser(),
    )


settings = load_settings()
