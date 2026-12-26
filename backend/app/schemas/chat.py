from pydantic import BaseModel, ConfigDict, Field, field_validator


MAX_MESSAGE_LENGTH = 2000


class MessageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH)

    @field_validator("content", mode="before")
    @classmethod
    def trim_content(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("Message content cannot be empty")
        return value


class LegacyMessageCreate(MessageCreate):
    match_id: str


class MessageResponse(BaseModel):
    id: str
    match_id: str
    sender_id: str
    receiver_id: str
    content: str
    created_at: str
    updated_at: str
    is_read: bool
    read_at: str | None = None