"""Tests for the parser module."""

import pytest
from stackingest.parser import extract_question_id


def test_extract_question_id():
    """Test question ID extraction from various URL formats."""
    
    # Standard question URL
    url1 = "https://stackoverflow.com/questions/11227809/why-is-processing-a-sorted-array-faster"
    assert extract_question_id(url1) == 11227809
    
    # Short question URL
    url2 = "https://stackoverflow.com/q/11227809"
    assert extract_question_id(url2) == 11227809
    
    # URL with trailing slash
    url3 = "https://stackoverflow.com/questions/11227809/"
    assert extract_question_id(url3) == 11227809
    
    # Invalid URL should raise ValueError
    with pytest.raises(ValueError):
        extract_question_id("https://example.com/not-a-stackoverflow-url")