"""Simple caching for API responses."""

import diskcache
from pathlib import Path
from stackingest.config import CACHE_DIR, CACHE_TTL

# Initialize cache
cache_dir = Path.home() / CACHE_DIR
cache_dir.mkdir(exist_ok=True)
cache_result = diskcache.Cache(str(cache_dir), expire=CACHE_TTL)