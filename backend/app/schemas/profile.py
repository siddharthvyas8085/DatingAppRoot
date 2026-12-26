from datetime import date

from pydantic import BaseModel, Field


class ProfilePrompt(BaseModel):
    question: str = Field(min_length=1, max_length=120)
    answer: str = Field(min_length=1, max_length=300)


class ProfileCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    date_of_birth: date | None = None
    gender: str | None = None
    bio: str | None = Field(default=None, max_length=500)
    occupation: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    profile_image_url: str | None = None
    education: str | None = Field(default=None, max_length=120)
    height: int | None = Field(default=None, ge=100, le=250)
    languages: list[str] | None = None
    interests: list[str] | None = None
    hobbies: list[str] | None = None
    dating_intention: str | None = Field(default=None, max_length=100)
    smoking: str | None = Field(default=None, max_length=60)
    drinking: str | None = Field(default=None, max_length=60)
    diet: str | None = Field(default=None, max_length=60)
    fitness: str | None = Field(default=None, max_length=60)
    pets: str | None = Field(default=None, max_length=60)
    relationship_preferences: list[str] | None = None
    profile_prompts: list[ProfilePrompt] | None = None


class ProfileResponse(BaseModel):
    id: str
    name: str
    date_of_birth: date | None = None
    gender: str | None = None
    bio: str | None = None
    occupation: str | None = None
    city: str | None = None
    profile_image_url: str | None = None
    education: str | None = None
    height: int | None = None
    languages: list[str] | None = None
    interests: list[str] | None = None
    hobbies: list[str] | None = None
    dating_intention: str | None = None
    smoking: str | None = None
    drinking: str | None = None
    diet: str | None = None
    fitness: str | None = None
    pets: str | None = None
    relationship_preferences: list[str] | None = None
    profile_prompts: list[ProfilePrompt] | None = None
    created_at: str
    updated_at: str


class ProfileUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    date_of_birth: date | None = None
    gender: str | None = None
    bio: str | None = Field(default=None, max_length=500)
    occupation: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    profile_image_url: str | None = None
    education: str | None = Field(default=None, max_length=120)
    height: int | None = Field(default=None, ge=100, le=250)
    languages: list[str] | None = None
    interests: list[str] | None = None
    hobbies: list[str] | None = None
    dating_intention: str | None = Field(default=None, max_length=100)
    smoking: str | None = Field(default=None, max_length=60)
    drinking: str | None = Field(default=None, max_length=60)
    diet: str | None = Field(default=None, max_length=60)
    fitness: str | None = Field(default=None, max_length=60)
    pets: str | None = Field(default=None, max_length=60)
    relationship_preferences: list[str] | None = None
    profile_prompts: list[ProfilePrompt] | None = None
