import json
from pathlib import Path

from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain_core.rate_limiters import InMemoryRateLimiter

load_dotenv()

limit = InMemoryRateLimiter(requests_per_second=0.2)
model = init_chat_model(model="gemini-3.5-flash-lite" , model_provider="google_genai", rate_limiter=limit , max_retries= 3)

cache_file = Path("data/llm_cache.json")
cache_file.parent.mkdir(exist_ok=True)
if cache_file.exists():
    cache = json.loads(cache_file.read_text(encoding="utf-8"))
else:
    cache = {}

def ask(prompt):
    if prompt not in cache:
        print("Calling Gemini...")
        response = str(model.invoke(prompt).text)
        cache[prompt] = response
        cache_file.write_text(json.dumps(cache), encoding="utf-8")
        return response
    return cache[prompt]


#if __name__ == "__main__":
    
