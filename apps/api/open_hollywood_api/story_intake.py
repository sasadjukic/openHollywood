"""Text references supplied with a new story request."""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from open_hollywood_api.persistence.models import Message

STORY_REFERENCE = "story_reference"
MAX_REFERENCE_BYTES = 24 * 1024


class StoryAttachment(BaseModel):
    """A single UTF-8 text file carried inline by the local intake command."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    filename: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=MAX_REFERENCE_BYTES)

    @field_validator("filename")
    @classmethod
    def validate_filename(cls, value: str) -> str:
        stem, _, extension = value.rpartition(".")
        if (
            not stem.strip()
            or extension.lower() not in {"md", "markdown", "txt"}
            or "/" in value
            or "\\" in value
            or not value.isprintable()
        ):
            raise ValueError("choose a Markdown or plain-text filename")
        return value

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip() or any(ord(c) < 32 and c not in "\r\n\t" for c in value):
            raise ValueError("the attachment must contain readable text")
        if len(value.encode("utf-8")) > MAX_REFERENCE_BYTES:
            raise ValueError("the attachment exceeds 24 KiB")
        return value


def message_premise(message: Message) -> str:
    """Keep file-only chat messages empty while supplying the planning assignment."""
    if not message.content and message.attributes.get("attachment_name"):
        return "Develop a short story from the attached story reference."
    return message.content
