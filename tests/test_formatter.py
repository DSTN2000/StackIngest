"""Tests for the formatter module."""

from datetime import datetime
from stackingest.formatter import ThreadFormatter
from stackingest.models import Question, Answer, User


def test_format_summary():
    """Test summary formatting."""
    
    user = User(
        user_id=123,
        display_name="TestUser",
        reputation=5000
    )
    
    question = Question(
        question_id=11227809,
        title="Test Question",
        content="<p>Test content</p>",
        tags=["python", "performance"],
        score=100,
        view_count=50000,
        creation_date=datetime(2023, 1, 1),
        user=user,
        url="https://stackoverflow.com/q/11227809"
    )
    
    formatter = ThreadFormatter()
    summary = formatter.format_summary(question)
    
    assert "# Stack Overflow Thread Summary" in summary
    assert "**Question:** Test Question" in summary
    assert "**Score:** 100" in summary
    assert "**Views:** 50,000" in summary
    assert "**Tags:** python, performance" in summary