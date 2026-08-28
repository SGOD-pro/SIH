"""
app/ports/language.py

LanguagePort — abstract interface for STT/TTS/NMT providers.
Phase 0: implemented by SarvamClient.
Future: BhashiniClient implements the same interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class TranscriptionResult:
    text: str          # transcribed text (English or source language)
    language_code: str


@dataclass
class SynthesisResult:
    audio_bytes: bytes
    content_type: str = "audio/wav"
    translated_text: Optional[str] = None


class LanguagePort(ABC):
    """Abstract port for speech-to-text, translation, and text-to-speech."""

    @abstractmethod
    def transcribe(self, audio_bytes: bytes, language_code: str) -> TranscriptionResult:
        """Convert speech audio → text."""

    @abstractmethod
    def synthesize(
        self,
        text: str,
        target_language_code: str,
        speaker: str = "shubh",
        pace: float = 1.15,
        speech_sample_rate: int = 22050,
    ) -> SynthesisResult:
        """Convert text → translated speech audio."""

    @abstractmethod
    def translate(
        self,
        text: str,
        target_language_code: str,
        source_language_code: str = "en-IN",
    ) -> str:
        """Translate text from source to target language."""
