from dotenv import load_dotenv
import os
import requests

load_dotenv()

gemini_key = os.getenv("GOOGLE_API_KEY")
github_token = os.getenv("GITHUB_TOKEN")

if __name__ == "__main__":
    print("GitHub token found" if github_token else "GitHub token missing")
    if not gemini_key:
        print("Please add your key!")
    else:
        print("key found!")
    response = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                            headers={"x-goog-api-key": gemini_key})
    print(response.status_code)
