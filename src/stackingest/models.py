"""Data models for Stack Overflow content."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class User(BaseModel):
    """Stack Overflow user model."""
    user_id: int
    display_name: str
    reputation: int
    profile_url: Optional[str] = None


class Comment(BaseModel):
    """Comment on a question or answer."""
    comment_id: int
    content: str
    score: int
    creation_date: datetime
    user: Optional[User] = None


class Answer(BaseModel):
    """Stack Overflow answer model."""
    answer_id: int
    content: str
    score: int
    is_accepted: bool = False
    creation_date: datetime
    last_edit_date: Optional[datetime] = None
    user: Optional[User] = None
    comments: List[Comment] = Field(default_factory=list)


class Question(BaseModel):
    """Stack Overflow question model."""
    question_id: int
    title: str
    content: str
    tags: List[str]
    score: int
    view_count: int
    creation_date: datetime
    last_activity_date: Optional[datetime] = None
    user: Optional[User] = None
    answers: List[Answer] = Field(default_factory=list)
    comments: List[Comment] = Field(default_factory=list)
    url: str