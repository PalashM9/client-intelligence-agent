import json
import re
import time
import requests
from .config import GROQ_API_KEY, GROQ_MODEL, GROQ_URL

FALLBACK_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]
MAX_WAIT = 65


class LLMError(RuntimeError):
    pass


def _models():
    seen, out = set(), []
    for m in [GROQ_MODEL] + FALLBACK_MODELS:
        if m and m not in seen:
            seen.add(m)
            out.append(m)
    return out


def _retry_wait(r, attempt):
    """Seconds to wait after a 429: Retry-After header, else 'try again in 5.3s' from the message, else backoff."""
    try:
        if r.headers.get("retry-after"):
            return min(float(r.headers["retry-after"]) + 1, MAX_WAIT)
    except ValueError:
        pass
    m = re.search(r"try again in\s+([\d.]+)\s*(ms|s|m)", r.text)
    if m:
        v = float(m.group(1)) * {"ms": 0.001, "s": 1, "m": 60}[m.group(2)]
        return min(v + 1, MAX_WAIT)
    return min(10 * (attempt + 1), MAX_WAIT)


def chat(messages, json_mode=False, temperature=0.1, max_tokens=6000, retries=4):
    """Call Groq (OpenAI-compatible). Returns (text, usage_dict).
    429 responses wait for the time Groq asks for, then retry; other models are tried only if a model is unavailable or keeps failing."""
    if not GROQ_API_KEY:
        raise LLMError("GROQ_API_KEY is not set")
    errors = []
    for model in _models():
        body = {"model": model, "messages": messages, "temperature": temperature, "max_completion_tokens": max_tokens}
        if model.startswith("openai/gpt-oss"):
            body["reasoning_effort"] = "low"
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        for attempt in range(retries):
            try:
                r = requests.post(GROQ_URL, headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, json=body, timeout=120)
            except requests.RequestException as e:
                errors.append(f"{model}: {e}")
                time.sleep(3 * (attempt + 1))
                continue
            if r.status_code == 429:
                wait = _retry_wait(r, attempt)
                errors.append(f"{model}: HTTP 429 (waited {wait:.0f}s) {r.text[:160]}")
                time.sleep(wait)
                continue
            if r.status_code in (500, 502, 503):
                errors.append(f"{model}: HTTP {r.status_code} {r.text[:200]}")
                time.sleep(3 * (attempt + 1))
                continue
            if r.status_code in (400, 404):
                errors.append(f"{model}: HTTP {r.status_code} {r.text[:300]}")
                break
            if r.status_code in (401, 403):
                raise LLMError(f"Groq rejected the API key (HTTP {r.status_code}): {r.text[:200]}")
            j = r.json()
            text = (j["choices"][0]["message"].get("content") or "").strip()
            if not text:
                errors.append(f"{model}: empty answer (reasoning used all tokens?)")
                break
            usage = j.get("usage", {})
            usage["model"] = model
            return text, usage
    raise LLMError("Groq call failed. " + " | ".join(errors[-4:]))


def chat_json(messages):
    text, usage = chat(messages, json_mode=True)
    return json.loads(text), usage
