"""Validated schema for moments returned by the video analysis model."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class VideoMoment(BaseModel):
    """One candidate clip range and its editorial explanation."""

    model_config = ConfigDict(extra="forbid", strict=True)

    start: float = Field(ge=0, allow_inf_nan=False)
    end: float = Field(gt=0, allow_inf_nan=False)
    reason: str = Field(min_length=1, max_length=1000)

    @field_validator("reason")
    @classmethod
    def normalize_reason(cls, value: str) -> str:
        reason = value.strip()
        if not reason:
            raise ValueError("reason must not be blank")
        return reason

    @model_validator(mode="after")
    def validate_range(self):
        if self.start >= self.end:
            raise ValueError("start must be less than end")
        return self
