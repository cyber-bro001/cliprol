"""Unit tests for Gemini moment response parsing and validation."""

import unittest

from detector.moment_validation import (
    MomentResponseValidationError,
    parse_moments,
)


class MomentValidationTests(unittest.TestCase):
    def test_accepts_valid_integer_and_float_timestamps(self):
        result = parse_moments(
            '[{"start": 10, "end": 42.5, "reason": "  Strong reaction  "}]',
            90,
        )
        self.assertEqual(result, [{
            "start": 10.0,
            "end": 42.5,
            "reason": "Strong reaction",
        }])

    def test_accepts_json_markdown_fence(self):
        result = parse_moments(
            '```json\n[{"start": 1, "end": 3, "reason": "Useful point"}]\n```',
            10,
        )
        self.assertEqual(len(result), 1)

    def assert_invalid(self, payload, duration=100):
        with self.assertRaises(MomentResponseValidationError):
            parse_moments(payload, duration)

    def test_rejects_empty_response(self):
        self.assert_invalid(None)
        self.assert_invalid("  ")

    def test_rejects_invalid_json(self):
        self.assert_invalid('[{"start": 1,]')

    def test_rejects_non_array_and_empty_array(self):
        self.assert_invalid('{"start": 1, "end": 2, "reason": "x"}')
        self.assert_invalid("[]")

    def test_rejects_missing_and_extra_fields(self):
        self.assert_invalid('[{"start": 1, "end": 2}]')
        self.assert_invalid(
            '[{"start": 1, "end": 2, "reason": "x", "confidence": 0.9}]'
        )

    def test_rejects_string_and_boolean_timestamps(self):
        self.assert_invalid('[{"start": "1", "end": 2, "reason": "x"}]')
        self.assert_invalid('[{"start": true, "end": 2, "reason": "x"}]')

    def test_rejects_negative_non_finite_and_reversed_ranges(self):
        self.assert_invalid('[{"start": -1, "end": 2, "reason": "x"}]')
        self.assert_invalid('[{"start": 1, "end": NaN, "reason": "x"}]')
        self.assert_invalid('[{"start": 2, "end": 2, "reason": "x"}]')
        self.assert_invalid('[{"start": 3, "end": 2, "reason": "x"}]')

    def test_rejects_end_after_source_duration_with_diagnostic_values(self):
        with self.assertRaisesRegex(
            MomentResponseValidationError,
            r"Moment 1 ends at 11\.000000s, beyond the measured "
            r"source duration of 10\.000000s \(exceeds it by 1\.000000s\)\.",
        ):
            parse_moments(
                '[{"start": 8, "end": 11, "reason": "x"}]',
                duration=10,
            )

    def test_prompt_precision_boundary_is_compared_to_measured_duration(self):
        with self.assertRaisesRegex(
            MomentResponseValidationError,
            r"ends at 100\.100000s, beyond the measured source duration "
            r"of 100\.060000s \(exceeds it by 0\.040000s\)",
        ):
            parse_moments(
                '[{"start": 90, "end": 100.1, "reason": "x"}]',
                duration=100.06,
            )

    def test_rejects_blank_or_non_string_reason(self):
        self.assert_invalid('[{"start": 1, "end": 2, "reason": "  "}]')
        self.assert_invalid('[{"start": 1, "end": 2, "reason": 42}]')

    def test_rejects_invalid_source_duration(self):
        for duration in (0, -1, float("inf"), float("nan"), True):
            with self.subTest(duration=duration):
                with self.assertRaises(MomentResponseValidationError):
                    parse_moments(
                        '[{"start": 1, "end": 2, "reason": "x"}]',
                        duration,
                    )

    def test_rejects_entire_response_if_one_moment_is_invalid(self):
        self.assert_invalid(
            '[{"start": 1, "end": 2, "reason": "valid"}, '
            '{"start": 5, "end": 4, "reason": "invalid"}]'
        )


if __name__ == "__main__":
    unittest.main()
