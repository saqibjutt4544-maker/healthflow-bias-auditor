"""
Minimal OpenRouter/Grok/Groq-compatible API client using only the Python
standard library. No extra pip installs required.

Switches provider based on the LLM_PROVIDER environment variable:
    LLM_PROVIDER not set, or "nvidia" -> uses config.py (OpenRouter/NVIDIA)
    LLM_PROVIDER="grok"               -> uses config_grok.py (xAI)
    LLM_PROVIDER="groq"               -> uses config_groq.py (Groq)
"""

import json
import os
import socket
import time
import urllib.request
import urllib.error

_PROVIDER = os.environ.get("LLM_PROVIDER", "nvidia").strip().lower()

if _PROVIDER == "grok":
    from config_grok import OPENROUTER_API_KEY, MODEL_NAME, API_URL
elif _PROVIDER == "groq":
    from config_groq import OPENROUTER_API_KEY, MODEL_NAME, API_URL
else:
    from config import OPENROUTER_API_KEY, MODEL_NAME, API_URL

CHECK_INTERVAL_SECONDS = 5      # how often to check if internet is back
MAX_WAIT_SECONDS = 300          # give up waiting after this long (5 minutes)


def _internet_is_up() -> bool:
    """Quick check: can we reach a reliable public DNS server?"""
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return True
    except OSError:
        return False


def _wait_for_internet():
    """Blocks until internet is back, checking every few seconds, up to MAX_WAIT_SECONDS."""
    waited = 0
    print("   (no internet - waiting for connection to come back...)")
    while waited < MAX_WAIT_SECONDS:
        if _internet_is_up():
            print("   (internet is back - retrying now)")
            return
        time.sleep(CHECK_INTERVAL_SECONDS)
        waited += CHECK_INTERVAL_SECONDS
    print("   (still no internet after 5 minutes - trying anyway)")


def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.2, max_retries: int = 3) -> str:
    """
    Sends one chat-completion request to the configured provider and returns
    the raw text response from the model. On failure (including dropped
    connections), it waits for the internet to come back (checking every
    few seconds) instead of a fixed blind delay, then retries.
    """
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
    }
    data = json.dumps(payload).encode("utf-8")

    last_error = None
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            API_URL,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "HTTP-Referer": "https://localhost",
                "X-Title": "Custom-Agentic-Bias-Pipeline",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Python-Client/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                body = json.loads(response.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            last_error = RuntimeError(f"API request failed ({e.code}): {error_body}")
            if e.code == 429:
                print(f"   (attempt {attempt} failed: rate limit hit, waiting 20s...)")
                if attempt < max_retries:
                    time.sleep(20)
                continue
        except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError,
                 TimeoutError, ConnectionError, ConnectionResetError, ConnectionAbortedError) as e:
            last_error = RuntimeError(f"API call failed: {e}")

        if attempt < max_retries:
            print(f"   (attempt {attempt} failed)")
            _wait_for_internet()

    raise last_error