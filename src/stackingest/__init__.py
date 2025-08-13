"""StackIngest: Parse Stack Overflow threads for LLMs."""

from stackingest.parser import parse_thread, parse_thread_async

__version__ = "0.1.0"
__all__ = ["parse_thread", "parse_thread_async"]