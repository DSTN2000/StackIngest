"""Estimate token count for LLM consumption."""

import tiktoken


def estimate_tokens(text: str, model: str = "gpt-4") -> int:
    """Estimate the number of tokens in the text."""
    try:
        if "gpt-4" in model or "gpt-3.5" in model:
            encoding = tiktoken.get_encoding("cl100k_base")
        else:
            encoding = tiktoken.get_encoding("o200k_base")
        
        return len(encoding.encode(text))
    except Exception:
        # Fallback to simple word-based estimation
        # Roughly 0.75 words per token
        word_count = len(text.split())
        return int(word_count / 0.75)