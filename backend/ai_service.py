"""AI helper - talks to the Groq API (free tier, OpenAI-compatible endpoint)."""
import requests

from backend.config import Config

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
SYSTEM_PROMPT = "You are TravelBuddy AI, a friendly and knowledgeable travel assistant."


def ask_ai(prompt, system=SYSTEM_PROMPT, max_tokens=500):
    """Return the model's reply text, or None if every model failed."""
    if not Config.GROQ_API_KEY:
        print("AI error: GROQ_API_KEY is not set in .env")
        return None

    headers = {
        "Authorization": f"Bearer {Config.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    for model in (Config.GROQ_MODEL, Config.GROQ_FALLBACK_MODEL):
        try:
            resp = requests.post(
                GROQ_URL,
                headers=headers,
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": max_tokens,
                    "temperature": 0.7,
                },
                timeout=30,
            )
            if resp.status_code in (404, 429):
                print(f"AI: {model} returned {resp.status_code}, trying fallback...")
                continue
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"].get("content")
            if text:
                return text.strip()
        except requests.exceptions.RequestException as e:
            print(f"AI request error ({model}): {e}")
        except (KeyError, IndexError, ValueError) as e:
            print(f"AI parse error ({model}): {e}")
    return None
