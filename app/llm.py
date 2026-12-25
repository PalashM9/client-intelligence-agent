import json
import time
import requests
from .config import GROQ_API_KEY, GROQ_MODEL, GROQ_URL


class LLMError(RuntimeError):
    pass


def chat(messages, json_mode=False, temperature=0.1, max_tokens=2500, retries=3):
    """Call Groq (OpenAI-compatible). Returns (text, usage_dict)."""
    if not GROQ_API_KEY:
        raise LLMError("GROQ_API_KEY is not set")
    body = {"model": GROQ_MODEL, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    last = None
    for attempt in range(retries):
        try:
            r = requests.post(GROQ_URL, headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, json=body, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                last = f"HTTP {r.status_code}: {r.text[:200]}"
                time.sleep(2 * (attempt + 1))
                continue
            r.raise_for_status()
            j = r.json()
            return j["choices"][0]["message"]["content"], j.get("usage", {})
        except requests.RequestException as e:
            last = str(e)
            time.sleep(2 * (attempt + 1))
    raise LLMError(f"Groq call failed: {last}")


def chat_json(messages):
    text, usage = chat(messages, json_mode=True)
    return json.loads(text), usage
