"""Bağımlılıksız LLM istemcisi: Gemini REST API, OpenAI REST API veya Mock mod.

API anahtarı tanımlıysa canlı LLM yanıtı üretir; tanımlı değilse veya
`LLM_PROVIDER=mock` iseNone döndürerek ajanın deterministik kurallı
Türkçe yanıt motoruna düşmesini sağlar.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from niimbot_agent.config import Settings


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.active_provider = self._resolve_provider()

    def _resolve_provider(self) -> str:
        pref = self.settings.llm_provider
        if pref == "mock":
            return "mock"
        if pref == "gemini" and self.settings.gemini_api_key:
            return "gemini"
        if pref == "openai" and self.settings.openai_api_key:
            return "openai"
        if pref == "auto":
            if self.settings.gemini_api_key:
                return "gemini"
            if self.settings.openai_api_key:
                return "openai"
        return "mock"

    @property
    def is_live(self) -> bool:
        return self.active_provider in ("gemini", "openai")

    def generate_text(self, system_prompt: str, user_prompt: str, temperature: float = 0.4) -> str | None:
        """Canlı sağlayıcı aktifse metin üretir; mock modda veya ağ hatasında None döner."""
        if self.active_provider == "gemini":
            return self._call_gemini(system_prompt, user_prompt, temperature=temperature)
        if self.active_provider == "openai":
            return self._call_openai(system_prompt, user_prompt, temperature=temperature)
        return None

    def _call_gemini(self, system_prompt: str, user_prompt: str, temperature: float) -> str | None:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent?key={self.settings.gemini_api_key}"
        )
        payload: dict[str, Any] = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": 900},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates") or []
            parts = candidates[0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts).strip()
        except (urllib.error.URLError, KeyError, IndexError, ValueError):
            return None

    def _call_openai(self, system_prompt: str, user_prompt: str, temperature: float) -> str | None:
        url = "https://api.openai.com/v1/chat/completions"
        payload = {
            "model": self.settings.openai_model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.settings.openai_api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"].strip()
        except (urllib.error.URLError, KeyError, IndexError, ValueError):
            return None
