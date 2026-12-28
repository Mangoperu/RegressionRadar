import json
import os
import time
from pathlib import Path

from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain_core.rate_limiters import InMemoryRateLimiter

load_dotenv()

limit = InMemoryRateLimiter(requests_per_second=0.2)
model = init_chat_model(model="gemini-3.5-flash-lite" , model_provider="google_genai", rate_limiter=limit , max_retries= 3)

cache_file = Path("data/llm_cache.json")
cache_file.parent.mkdir(exist_ok=True)


def read_cache():
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))
    return {}


cache = read_cache()


def save_cache():
    """Write a new file first and then swap it in, so nobody ever reads a half-written file."""
    new_file = cache_file.with_suffix(f".{os.getpid()}.tmp")
    new_file.write_text(json.dumps(cache), encoding="utf-8")
    for _ in range(20):
        try:
            return new_file.replace(cache_file)
        except PermissionError:  # Windows: another program is reading it right now
            time.sleep(0.2)
    raise RuntimeError("Could not save the cache")


def call_gemini(prompt, tries=6):
    """Call Gemini. If we were too fast or its servers are busy, wait a minute and try again."""
    for attempt in range(tries):
        try:
            return str(model.invoke(prompt).text)
        except Exception as error:
            text = str(error)
            too_fast = "RESOURCE_EXHAUSTED" in text and "PerDay" not in text  # the daily limit won't pass in a minute
            busy = "UNAVAILABLE" in text
            if not (too_fast or busy) or attempt == tries - 1:
                raise
            print("Too many questions or Gemini is busy, waiting...", flush=True)
            time.sleep(60)


def ask(prompt):
    if prompt not in cache:
        print("Calling Gemini...", flush=True)
        response = call_gemini(prompt)
        cache.update(read_cache())  # keep answers that another program saved meanwhile
        cache[prompt] = response
        save_cache()
    return cache[prompt]
