"""The tests never talk to Gemini, so they run without a real key, and never use yours."""
import os

os.environ["GOOGLE_API_KEY"] = "not-a-real-key"
