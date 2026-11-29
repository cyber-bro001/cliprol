"""Server-side validation for supported remote video source URLs."""

from urllib.parse import urlsplit


ALLOWED_VIDEO_HOSTS = frozenset({
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
})


def validate_video_url(value: str) -> str:
    """Accept only HTTP(S) URLs on explicitly supported YouTube hostnames.

    The frontend performs the same product-level platform check, but the
    backend repeats it because API requests can bypass browser validation.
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

    if not hostname or hostname.lower() not in ALLOWED_VIDEO_HOSTS:
        raise ValueError("Unsupported video platform.")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Video URLs must not contain embedded credentials.")

    expected_port = 443 if parsed.scheme.lower() == "https" else 80
    if port is not None and port != expected_port:
        raise ValueError("Custom ports are not supported for video URLs.")

    if not parsed.path or parsed.path == "/":
        raise ValueError("Please provide a link to a specific YouTube video.")

    return value
