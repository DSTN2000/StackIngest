"""Format Stack Overflow content for LLM consumption."""

from typing import List
from stackingest.models import Question, Answer, Comment
from stackingest.utils.html_cleaner import HTMLCleaner


class ThreadFormatter:
    """Format Stack Overflow threads into different output formats."""
    
    def __init__(self, output_format: str = "markdown"):
        self.output_format = output_format
        self.html_cleaner = HTMLCleaner()
    
    def format_summary(self, question: Question) -> str:
        """Generate a summary of the thread."""
        lines = [
            "# Stack Overflow Thread Summary",
            "",
            f"**Question:** {question.title}",
            f"**URL:** {question.url}",
            f"**Asked:** {question.creation_date.strftime('%Y-%m-%d')}",
            f"**Score:** {question.score}",
            f"**Views:** {question.view_count:,}",
            f"**Tags:** {', '.join(question.tags)}",
            f"**Answers:** {len(question.answers)}",
        ]
        
        if question.answers:
            accepted = [a for a in question.answers if a.is_accepted]
            if accepted:
                lines.append(f"**Accepted Answer Score:** {accepted[0].score}")
            
            top_score = max(a.score for a in question.answers)
            lines.append(f"**Highest Answer Score:** {top_score}")
        
        lines.append("")
        lines.append("---")
        
        return "\n".join(lines)
    
    def format_content(self, question: Question, include_comments: bool = False) -> str:
        """Format the full thread content."""
        sections = []
        
        # Format question
        sections.append(self._format_question(question, include_comments))
        
        # Format answers
        for i, answer in enumerate(question.answers, 1):
            sections.append(self._format_answer(answer, i, include_comments))
        
        return "\n\n".join(sections)
    
    def _format_question(self, question: Question, include_comments: bool) -> str:
        """Format the question section."""
        lines = [
            "## Question",
            "",
            f"**Title:** {question.title}",
            "",
        ]
        
        if question.user:
            lines.append(f"**Asked by:** {question.user.display_name} (reputation: {question.user.reputation:,})")
        
        lines.extend([
            f"**Score:** {question.score}",
            "",
            "### Content",
            "",
            self.html_cleaner.clean_html(question.content),
        ])
        
        if include_comments and question.comments:
            lines.extend([
                "",
                "### Comments",
                "",
            ])
            for comment in question.comments:
                lines.append(self._format_comment(comment))
        
        return "\n".join(lines)
    
    def _format_answer(self, answer: Answer, index: int, include_comments: bool) -> str:
        """Format an answer section."""
        header = f"## Answer {index}"
        if answer.is_accepted:
            header += " ✓ (Accepted)"
        
        lines = [
            header,
            "",
        ]
        
        if answer.user:
            lines.append(f"**Answered by:** {answer.user.display_name} (reputation: {answer.user.reputation:,})")
        
        lines.extend([
            f"**Score:** {answer.score}",
            f"**Date:** {answer.creation_date.strftime('%Y-%m-%d')}",
        ])
        
        if answer.last_edit_date:
            lines.append(f"**Last edited:** {answer.last_edit_date.strftime('%Y-%m-%d')}")
        
        lines.extend([
            "",
            "### Content",
            "",
            self.html_cleaner.clean_html(answer.content),
        ])
        
        if include_comments and answer.comments:
            lines.extend([
                "",
                "### Comments",
                "",
            ])
            for comment in answer.comments:
                lines.append(self._format_comment(comment))
        
        return "\n".join(lines)
    
    def _format_comment(self, comment: Comment) -> str:
        """Format a single comment."""
        user_str = f"{comment.user.display_name}" if comment.user else "Anonymous"
        content = self.html_cleaner.clean_html(comment.content)
        return f"- **{user_str}** ({comment.score} votes): {content}"