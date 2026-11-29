"""Registry of remote video providers accepted by Cliprol.

Add a provider here when its URL format and download path have been reviewed.
The validator consumes this registry; it does not contain provider-specific
hostnames or branching logic.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class VideoSource:
    """Public URL identity for one supported remote video provider."""

    key: str
    hosts: frozenset[str]


VIDEO_SOURCES: tuple[VideoSource, ...] = (
    VideoSource(
        key="youtube",
        hosts=frozenset({
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be",
        }),
    ),
)


def find_video_source(hostname: str) -> VideoSource | None:
    """Return the registered provider for a hostname, if one exists."""
    normalized_host = hostname.rstrip(".").lower()
    for source in VIDEO_SOURCES:
        if normalized_host in source.hosts:
            return source
    return None
