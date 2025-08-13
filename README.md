# StackIngest

Effortlessly turn Stack Overflow threads into prompt-friendly text digests for LLMs.

## Features

- 🚀 **Fast & Efficient**: Parse Stack Overflow threads quickly with caching
- 📊 **Token Estimation**: Know how many tokens your digest will consume
- 🎯 **Smart Filtering**: Filter answers by score, limit count, include/exclude comments
- 🔄 **Multiple Formats**: Output in Markdown, plain text, or structured JSON
- 💾 **Caching**: Avoid repeated API calls with intelligent caching
- 🎨 **Rich CLI**: Beautiful command-line interface with progress indicators

## Installation

```bash
pip install stackingest
```

Or install with server support:

```bash
pip install stackingest[server]
```

For development:

```bash
git clone https://github.com/yourusername/stackingest
cd stackingest
pip install -e .
```

## Quick Start

### Command Line

```bash
# Basic usage
stackingest https://stackoverflow.com/questions/11227809/why-is-processing-a-sorted-array-faster

# Save to specific file
stackingest https://stackoverflow.com/q/11227809 -o my_digest.md

# Limit to top 5 answers with score >= 10
stackingest https://stackoverflow.com/q/11227809 -a 5 -s 10

# Include comments
stackingest https://stackoverflow.com/q/11227809 --include-comments

# Output to stdout
stackingest https://stackoverflow.com/q/11227809 -o -
```

### Python Package

```python
from stackingest import parse_thread

# Basic usage
summary, content, metadata = parse_thread(
    "https://stackoverflow.com/questions/11227809/why-is-processing-a-sorted-array-faster"
)

print(f"Token count: {metadata['token_count']}")
print(f"Answer count: {metadata['answer_count']}")

# With options
summary, content, metadata = parse_thread(
    url="https://stackoverflow.com/q/11227809",
    max_answers=5,
    min_score=10,
    include_comments=True
)

# Async usage
import asyncio
from stackingest import parse_thread_async

async def main():
    summary, content, metadata = await parse_thread_async(
        "https://stackoverflow.com/q/11227809"
    )
    print(summary)

asyncio.run(main())
```

## Output Format

The tool generates a structured markdown output optimized for LLM consumption:

```markdown
# Stack Overflow Thread Summary

**Question:** Why is processing a sorted array faster than an unsorted array?
**URL:** https://stackoverflow.com/questions/11227809/...
**Asked:** 2012-06-27
**Score:** 26192
**Views:** 1,902,459
**Tags:** java, c++, performance, optimization, branch-prediction
**Answers:** 25
**Accepted Answer Score:** 33449
**Highest Answer Score:** 33449

---

## Question

**Title:** Why is processing a sorted array faster than an unsorted array?

**Asked by:** GManNickG (reputation: 456,789)
**Score:** 26192

### Content

Here is the question content...

## Answer 1 ✓ (Accepted)

**Answered by:** Mysticial (reputation: 350,123)
**Score:** 33449
**Date:** 2012-06-27

### Content

You are a victim of branch prediction fail...
```

## Configuration

### API Key

Set your Stack Exchange API key for higher rate limits:

```bash
export STACKOVERFLOW_API_KEY=your_key_here
```

Or pass it directly:

```bash
stackingest https://stackoverflow.com/q/11227809 --api-key your_key_here
```

### Environment Variables

- `STACKOVERFLOW_API_KEY`: Stack Exchange API key

## Command Line Options

```
Usage: stackingest [OPTIONS] URL

  Parse a Stack Overflow thread into LLM-friendly format.

  URL should be a Stack Overflow question URL like:
  https://stackoverflow.com/questions/12345678/question-title

Options:
  -o, --output TEXT         Output file path (default: stackoverflow_digest.md). Use '-' for stdout.
  -a, --max-answers INTEGER Maximum number of answers to include (default: 10)
  --include-comments        Include comments in the output
  -s, --min-score INTEGER   Minimum answer score to include (default: 0)
  --format [markdown|plain|structured]
                           Output format
  --api-key TEXT           Stack Exchange API key for higher rate limits
  --help                   Show this message and exit.
```

## Why StackIngest?

- **Context for LLMs**: Feed Stack Overflow solutions directly to your AI assistant
- **Clean Formatting**: No HTML artifacts, just clean markdown
- **Smart Selection**: Automatically prioritize high-quality answers
- **Token Aware**: Know exactly how much context you're adding
- **Efficient Caching**: Avoid rate limits with intelligent result caching

## Project Structure

```
stackingest/
├── README.md
├── pyproject.toml
├── requirements.txt
├── src/
│   ├── stackingest/
│   │   ├── __init__.py
│   │   ├── __main__.py           # CLI interface
│   │   ├── parser.py             # Core parsing logic
│   │   ├── formatter.py          # Output formatting
│   │   ├── api_client.py         # Stack Exchange API client
│   │   ├── config.py             # Configuration settings
│   │   ├── models.py             # Data models
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── html_cleaner.py   # HTML to markdown conversion
│   │       ├── token_estimator.py # Token counting
│   │       └── cache.py          # Response caching
│   └── server/
│       ├── __init__.py
│       ├── main.py               # Optional web interface
│       └── templates/
│           └── index.html
└── tests/
    ├── __init__.py
    ├── test_parser.py
    └── test_formatter.py
```

## Development

### Setup

```bash
git clone https://github.com/yourusername/stackingest
cd stackingest
pip install -e ".[server]"
```

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
ruff check src/
ruff format src/
```

## API Rate Limits

The Stack Exchange API has the following rate limits:

- **Without API key**: 300 requests per day per IP
- **With API key**: 10,000 requests per day per key

Register for a free API key at [stackapps.com](https://stackapps.com/apps/oauth/register) to increase your rate limit.

## Supported URLs

StackIngest supports various Stack Overflow URL formats:

- `https://stackoverflow.com/questions/12345678/question-title`
- `https://stackoverflow.com/q/12345678`
- `https://stackoverflow.com/questions/12345678/`

## Caching

StackIngest automatically caches API responses for 24 hours to:

- Reduce API calls and avoid rate limits
- Speed up repeated requests
- Work offline with previously cached threads

Cache is stored in `~/.stackingest_cache/` and can be safely deleted to clear it.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file for details.

## Key Differences from GitIngest

1. **API-based instead of Git cloning**: Uses Stack Exchange API instead of cloning repositories
2. **Different content structure**: Questions, answers, and comments instead of files and directories
3. **Score-based filtering**: Filter content by community votes
4. **Token optimization**: Focus on including the most valuable answers within token limits
5. **Caching strategy**: Cache API responses instead of file content