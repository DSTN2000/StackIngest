"""Core parser for Stack Overflow threads."""

import re
import asyncio
from typing import Tuple, Optional
from urllib.parse import urlparse

from stackingest.api_client import StackOverflowClient
from stackingest.formatter import ThreadFormatter
from stackingest.models import Question
from stackingest.utils.cache import cache_result
from stackingest.utils.token_estimator import estimate_tokens


def extract_question_id(url: str) -> int:
    """Extract question ID from Stack Overflow URL."""
    # Match patterns like:
    # https://stackoverflow.com/questions/12345678/...
    # https://stackoverflow.com/q/12345678
    pattern = r'/questions?/(\d+)'
    match = re.search(pattern, url)
    if not match:
        raise ValueError(f"Invalid Stack Overflow URL: {url}")
    return int(match.group(1))


async def parse_thread_async(
    url: str,
    *,
    max_answers: int = 10,
    include_comments: bool = False,
    min_score: int = 0,
    output_format: str = "markdown",
    api_key: Optional[str] = None
) -> Tuple[str, str, dict]:
    """Parse a Stack Overflow thread asynchronously.
    
    Returns:
        Tuple of (summary, content, metadata)
    """
    # Extract question ID
    question_id = extract_question_id(url)
    
    # Check cache first
    cache_key = f"{question_id}_{max_answers}_{include_comments}_{min_score}"
    cached = cache_result.get(cache_key)
    if cached:
        return cached
    
    # Fetch data from API
    client = StackOverflowClient(api_key=api_key)
    
    try:
        async with client:
            question = await client.fetch_question(
                question_id,
                include_answers=True,
                include_comments=include_comments
            )
    except Exception as e:
        raise ValueError(f"Failed to fetch question data: {e}")
    
    # Filter answers by score and limit count
    filtered_answers = [
        a for a in question.answers 
        if a.score >= min_score
    ]
    
    # Sort by score (descending) and take top N
    filtered_answers.sort(key=lambda a: a.score, reverse=True)
    question.answers = filtered_answers[:max_answers]
    
    # Format the output
    formatter = ThreadFormatter(output_format=output_format)
    summary = formatter.format_summary(question)
    content = formatter.format_content(question, include_comments=include_comments)
    
    # Calculate metadata
    full_text = f"{summary}\n\n{content}"
    token_count = estimate_tokens(full_text)
    
    metadata = {
        "question_id": question_id,
        "title": question.title,
        "tags": question.tags,
        "answer_count": len(question.answers),
        "total_score": question.score + sum(a.score for a in question.answers),
        "token_count": token_count,
        "summary": f"Question: {question.title}\nAnswers: {len(question.answers)}\nEstimated tokens: {token_count}"
    }
    
    result = (summary, content, metadata)
    
    # Cache the result
    cache_result.set(cache_key, result)
    
    return result


def parse_thread(url: str, **kwargs) -> Tuple[str, str, dict]:
    """Synchronous wrapper for parse_thread_async."""
    return asyncio.run(parse_thread_async(url, **kwargs))