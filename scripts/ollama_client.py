"""Ollama Cloud by default; local inference is an explicit opt-in."""
import os

import requests


def generate(prompt, schema=None):
    mode = os.getenv("OLLAMA_MODE", "cloud").strip().lower()
    if mode not in ("cloud", "local"):
        raise ValueError("OLLAMA_MODE doit valoir 'cloud' ou 'local'.")
    cloud = mode == "cloud"
    key = os.getenv("OLLAMA_API_KEY", "").strip()
    if cloud and not key:
        raise RuntimeError("Clé Ollama Cloud absente : définissez OLLAMA_API_KEY avant de lancer l'analyse.")
    model = os.getenv("OLLAMA_MODEL") or ("gpt-oss:120b" if cloud else "llama3.2:latest")
    url = "https://ollama.com/api/generate" if cloud else "http://127.0.0.1:11434/api/generate"
    payload = {"model": model, "prompt": prompt, "stream": False}
    # Ollama Cloud does not support structured output constraints.
    if schema and not cloud:
        payload["format"] = schema
    session = requests.Session()
    if not cloud:
        session.trust_env = False
    headers = {"Authorization": f"Bearer {key}"} if cloud else {}
    response = session.post(url, json=payload, headers=headers, timeout=(10, 180))
    response.raise_for_status()
    result = response.json().get("response")
    if not isinstance(result, str) or not result.strip():
        raise ValueError("Réponse Ollama vide ou invalide.")
    return result.strip()
