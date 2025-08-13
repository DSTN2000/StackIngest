"""Stack Exchange API client."""

import asyncio
import aiohttp
from typing import Optional, Dict, Any
from datetime import datetime

from stackingest.models import Question, Answer, Comment, User


class StackOverflowClient:
    """Client for Stack Exchange API."""
    
    BASE_URL = "https://api.stackexchange.com/2.3"
    SITE = "stackoverflow"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_question(
        self, 
        question_id: int,
        include_answers: bool = True,
        include_comments: bool = False
    ) -> Question:
        """Fetch a question with its answers from the API."""
        
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        # Build API parameters
        params = {
            "site": self.SITE,
            "filter": "withbody",  # Include body content
        }
        
        if self.api_key:
            params["key"] = self.api_key
        
        # Fetch question
        question_url = f"{self.BASE_URL}/questions/{question_id}"
        async with self.session.get(question_url, params=params) as resp:
            data = await resp.json()
            
        if "items" not in data or not data["items"]:
            raise ValueError(f"Question {question_id} not found")
        
        question_data = data["items"][0]
        
        # Parse question
        question = self._parse_question(question_data)
        
        # Fetch answers if requested
        if include_answers:
            answers_url = f"{self.BASE_URL}/questions/{question_id}/answers"
            params["sort"] = "votes"
            params["order"] = "desc"
            
            async with self.session.get(answers_url, params=params) as resp:
                answers_data = await resp.json()
            
            for answer_data in answers_data.get("items", []):
                answer = self._parse_answer(answer_data)
                question.answers.append(answer)
        
        # Fetch comments if requested
        if include_comments:
            # Fetch question comments
            question.comments = await self._fetch_comments(f"questions/{question_id}")
            
            # Fetch answer comments
            for answer in question.answers:
                answer.comments = await self._fetch_comments(f"answers/{answer.answer_id}")
        
        return question
    
    async def _fetch_comments(self, endpoint: str) -> list[Comment]:
        """Fetch comments for a given endpoint."""
        params = {
            "site": self.SITE,
            "filter": "withbody",
            "sort": "votes",
            "order": "desc"
        }
        
        if self.api_key:
            params["key"] = self.api_key
        
        url = f"{self.BASE_URL}/{endpoint}/comments"
        async with self.session.get(url, params=params) as resp:
            data = await resp.json()
        
        comments = []
        for comment_data in data.get("items", []):
            comments.append(self._parse_comment(comment_data))
        
        return comments
    
    def _parse_question(self, data: Dict[str, Any]) -> Question:
        """Parse question data from API response."""
        return Question(
            question_id=data["question_id"],
            title=data["title"],
            content=data.get("body", ""),
            tags=data.get("tags", []),
            score=data.get("score", 0),
            view_count=data.get("view_count", 0),
            creation_date=datetime.fromtimestamp(data["creation_date"]),
            last_activity_date=datetime.fromtimestamp(data["last_activity_date"]) if "last_activity_date" in data else None,
            user=self._parse_user(data.get("owner")),
            url=data.get("link", "")
        )
    
    def _parse_answer(self, data: Dict[str, Any]) -> Answer:
        """Parse answer data from API response."""
        return Answer(
            answer_id=data["answer_id"],
            content=data.get("body", ""),
            score=data.get("score", 0),
            is_accepted=data.get("is_accepted", False),
            creation_date=datetime.fromtimestamp(data["creation_date"]),
            last_edit_date=datetime.fromtimestamp(data["last_edit_date"]) if "last_edit_date" in data else None,
            user=self._parse_user(data.get("owner"))
        )
    
    def _parse_comment(self, data: Dict[str, Any]) -> Comment:
        """Parse comment data from API response."""
        return Comment(
            comment_id=data["comment_id"],
            content=data.get("body", ""),
            score=data.get("score", 0),
            creation_date=datetime.fromtimestamp(data["creation_date"]),
            user=self._parse_user(data.get("owner"))
        )
    
    def _parse_user(self, data: Optional[Dict[str, Any]]) -> Optional[User]:
        """Parse user data from API response."""
        if not data:
            return None
        
        return User(
            user_id=data.get("user_id", 0),
            display_name=data.get("display_name", "Anonymous"),
            reputation=data.get("reputation", 0),
            profile_url=data.get("link")
        )