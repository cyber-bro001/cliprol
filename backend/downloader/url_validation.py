"""Provider-agnostic validation for remote video source URLs."""

from urllib.parse import urlsplit

from downloader.sources import VideoSource, find_video_source


def validate_video_url(value: str) -> str:
    """Validate URL safety and require a host registered to a video provider.

    Provider hostnames live in downloader.sources. Adding another supported
    provider therefore does not require changing this validation function.
    """
    if not isinstance(value, str) or not value:
        raise ValueError("A video URL is required.")

    if any(ord(character) <= 32 or ord(character) == 127 for character in value):
        raise ValueError("The video URL contains invalid whitespace or control characters.")

    try:
        parsed = urlsplit(value)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Please provide a valid video URL.") from exc

    if parsed.scheme.lower() not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS video URLs are supported.")

    if not hostname or find_video_source(hostname) is None:
        raise ValueError("Unsupported video source.")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Video URLs must not contain embedded credentials.")

    expected_port = 443 if parsed.scheme.lower() == "https" else 80
    if port is not None and port != expected_port:
        raise ValueError("Custom ports are not supported for video URLs.")

    if not parsed.path or parsed.path == "/":
        raise ValueError("Please provide a link to a specific video.")

    return value
