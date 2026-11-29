"""Tests for upload source validation and byte-limit enforcement."""

import tempfile
import unittest
from io import BytesIO
from pathlib import Path

from services.processing_service import save_uploaded_source


class UploadedSourceTests(unittest.TestCase):
    def test_saves_non_empty_upload_with_safe_extension(self):
        with tempfile.TemporaryDirectory() as folder:
            path = save_uploaded_source(BytesIO(b"video-data"), folder, "../../My Video.MP4", max_bytes=20)
            self.assertEqual(Path(path).name, "source.mp4")
            self.assertEqual(Path(path).read_bytes(), b"video-data")

    def test_rejects_empty_upload(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "empty"):
                save_uploaded_source(BytesIO(b""), folder, "empty.mp4", max_bytes=20)

    def test_enforces_limit_when_content_length_is_unavailable(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "size limit"):
                save_uploaded_source(BytesIO(b"123456"), folder, "large.mp4", max_bytes=5)

    def test_accepts_upload_exactly_at_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            path = save_uploaded_source(BytesIO(b"12345"), folder, "exact.mp4", max_bytes=5)
            self.assertEqual(Path(path).stat().st_size, 5)


if __name__ == "__main__":
    unittest.main()
