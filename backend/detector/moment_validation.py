"""Parse and validate untrusted moment-analysis responses."""

import json
import math
import re
from typing import Any

from pydantic import TypeAdapter, ValidationError

from detector.moment_schema import VideoMoment


class MomentResponseValidationError(ValueError):
    """Raised when the model response cannot be used as clip moment data."""


_MOMENTS_ADAPTER = TypeAdapter(list[VideoMoment])
_JSON_FENCE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.IGNORECASE | re.DOTALL)


def parse_moments(response_text: str | None, duration_seconds: float) -> list[dict[str, Any]]:
    """Return validated moment dictionaries bounded by the source video duration.

    The complete response is rejected if any entry is malformed. Silently
    dropping invalid entries could hide model-output problems and produce
    unpredictable results for the user.
    """
    if not isinstance(response_text, str) or not response_text.strip():
        raise MomentResponseValidationError("Gemini returned an empty response.")

    if isinstance(duration_seconds, bool) or not isinstance(duration_seconds, (int, float)):
        raise MomentResponseValidationError("The source video duration is invalid.")
    if not math.isfinite(duration_seconds) or duration_seconds <= 0:
        raise MomentResponseValidationError("The source video duration is invalid.")

    raw_json = response_text.strip()
    fenced_match = _JSON_FENCE.fullmatch(raw_json)
    if fenced_match:
        raw_json = fenced_match.group(1).strip()

    try:
        decoded = json.loads(raw_json)
    except (json.JSONDecodeError, TypeError) as exc:
        raise MomentResponseValidationError("Gemini returned invalid JSON.") from exc

    if not isinstance(decoded, list) or not decoded:
        raise MomentResponseValidationError("Gemini must return a non-empty JSON array of moments.")

    try:
        moments = _MOMENTS_ADAPTER.validate_python(decoded)
    except ValidationError as exc:
        raise MomentResponseValidationError(
            "Gemini returned moments with an invalid structure or field values."
        ) from exc

    for index, moment in enumerate(moments, start=1):
        if moment.end > duration_seconds:
            excess_seconds = moment.end - duration_seconds
            raise MomentResponseValidationError(
                f"Moment {index} ends at {moment.end:.6f}s, beyond the measured "
                f"source duration of {duration_seconds:.6f}s "
                f"(exceeds it by {excess_seconds:.6f}s)."
            )

    return [moment.model_dump() for moment in moments]
