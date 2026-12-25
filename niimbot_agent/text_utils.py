"""Türkçe karakter uyumlu metin normalizasyon yardımcıları."""

from __future__ import annotations


def turkish_lower(text: str) -> str:
    """Türkçe İ/I harflerini Python'un combining-dot (\\u0307) sorunu olmadan küçültür."""
    return text.replace("İ", "i").replace("I", "ı").lower().replace("\u0307", "")
