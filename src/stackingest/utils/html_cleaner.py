"""HTML cleaning utilities."""

import re
from bs4 import BeautifulSoup
import html2text


class HTMLCleaner:
    """Clean and convert HTML content to markdown."""
    
    def __init__(self):
        self.h2t = html2text.HTML2Text()
        self.h2t.ignore_links = False
        self.h2t.ignore_images = False
        self.h2t.body_width = 0  # No line wrapping
        self.h2t.unicode_snob = True
    
    def clean_html(self, html_content: str) -> str:
        """Convert HTML content to clean markdown."""
        if not html_content:
            return ""
        
        # First, clean up the HTML with BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Convert to markdown
        markdown = self.h2t.handle(str(soup))
        
        # Clean up extra whitespace
        lines = markdown.split('\n')
        cleaned_lines = []
        prev_empty = False
        
        for line in lines:
            is_empty = not line.strip()
            if is_empty and prev_empty:
                continue
            cleaned_lines.append(line)
            prev_empty = is_empty
        
        # Remove leading/trailing whitespace
        result = '\n'.join(cleaned_lines).strip()
        
        # Clean up multiple consecutive newlines (more than 2)
        result = re.sub(r'\n{3,}', '\n\n', result)
        
        return result