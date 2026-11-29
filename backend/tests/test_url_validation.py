import unittest
from unittest.mock import patch

from downloader.sources import VideoSource
from downloader.url_validation import validate_video_url


class ValidateVideoUrlTests(unittest.TestCase):
    def test_accepts_registered_youtube_hosts(self):
        urls = (
            "https://www.youtube.com/watch?v=video-id",
            "https://youtube.com/watch?v=video-id",
            "https://m.youtube.com/watch?v=video-id",
            "https://youtu.be/video-id",
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(validate_video_url(url), url)

    def test_accepts_a_new_provider_without_changing_the_validator(self):
        future_provider = VideoSource(
            key="example_video",
            hosts=frozenset({"video.example"}),
        )
        with patch(
            "downloader.url_validation.find_video_source",
            return_value=future_provider,
        ):
            url = "https://video.example/watch/123"
            self.assertEqual(validate_video_url(url), url)

    def test_rejects_non_http_protocols(self):
        for url in ("file:///etc/passwd", "ftp://youtube.com/video", "javascript:alert(1)"):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    validate_video_url(url)

    def test_rejects_unregistered_hosts_and_lookalikes(self):
        urls = (
            "https://example.com/video",
            "https://youtube.com.evil.example/video",
            "https://notyoutube.com/video",
            "https://127.0.0.1/video",
            "https://localhost/video",
        )
        for url in urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    validate_video_url(url)

    def test_rejects_embedded_credentials_and_custom_ports(self):
        urls = (
            "https://user:password@youtube.com/watch?v=video-id",
            "https://youtube.com:8443/watch?v=video-id",
            "http://youtube.com:8080/watch?v=video-id",
        )
        for url in urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    validate_video_url(url)

    def test_rejects_empty_or_non_video_links(self):
        for url in ("", "https://youtube.com", "https://youtu.be/"):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    validate_video_url(url)


if __name__ == "__main__":
    unittest.main()
