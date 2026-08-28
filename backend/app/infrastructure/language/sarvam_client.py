"""
app/infrastructure/language/sarvam_client.py

SarvamClient — Implementation of LanguagePort using Sarvam AI REST API.
STT: model "saaras:v3" via POST https://api.sarvam.ai/speech-to-text
Translate: model "mayura:v1" via POST https://api.sarvam.ai/translate
TTS: model "bulbul:v3" via POST https://api.sarvam.ai/text-to-speech

Supports Bulbul v3 Indian Voices and automatic text chunking (< 500 chars limit per chunk).
"""
from __future__ import annotations

import base64
import logging
import re
from typing import Optional

import httpx

from app.ports.language import LanguagePort, SynthesisResult, TranscriptionResult

logger = logging.getLogger(__name__)

SARVAM_BASE_URL = "https://api.sarvam.ai"

# Supported language codes per Sarvam documentation
SUPPORTED_LANGUAGES = {
    "hi-IN", "bn-IN", "ta-IN", "te-IN", "kn-IN",
    "ml-IN", "mr-IN", "gu-IN", "pa-IN", "od-IN", "en-IN"
}

# Bulbul v3 voice speaker profiles
BULBUL_V3_FEMALE_VOICES = {
    "ritu", "priya", "neha", "pooja", "simran", "kavya",
    "ishita", "shreya", "roopa", "tanya", "shruti", "suhani",
    "kavitha", "rupali"
}
BULBUL_V3_MALE_VOICES = {
    "shubh", "arvind", "ratan", "dev", "amartya", "varun", "kabir", "aditya"
}
ALL_VALID_SPEAKERS = BULBUL_V3_FEMALE_VOICES | BULBUL_V3_MALE_VOICES


def chunk_text(text: str, max_chars: int = 400) -> list[str]:
    """
    Split text into natural sentence/paragraph chunks each under max_chars (Sarvam limit is 500).
    Preserves punctuation for natural pauses (. , ! ? । \n).
    """
    text = text.strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    # Split by sentence boundaries while keeping punctuation
    sentences = re.split(r'(?<=[.!?।\n])\s+', text)
    chunks: list[str] = []
    current_chunk: list[str] = []
    current_len = 0

    for s in sentences:
        s = s.strip()
        if not s:
            continue
        # If a single sentence exceeds max_chars, split by words
        if len(s) > max_chars:
            words = s.split()
            w_chunk: list[str] = []
            w_len = 0
            for w in words:
                if w_len + len(w) + 1 > max_chars and w_chunk:
                    chunks.append(" ".join(w_chunk))
                    w_chunk = [w]
                    w_len = len(w)
                else:
                    w_chunk.append(w)
                    w_len += len(w) + 1
            if w_chunk:
                chunks.append(" ".join(w_chunk))
        elif current_len + len(s) + 1 > max_chars:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            current_chunk = [s]
            current_len = len(s)
        else:
            current_chunk.append(s)
            current_len += len(s) + 1

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return [c for c in chunks if c.strip()]


class SarvamClient(LanguagePort):
    def __init__(self, api_key: str, timeout_seconds: float = 20.0) -> None:
        self._api_key = api_key
        self._timeout = timeout_seconds

    def _headers(self) -> dict[str, str]:
        return {
            "api-subscription-key": self._api_key,
        }

    def transcribe(
        self,
        audio_bytes: bytes,
        language_code: str = "hi-IN",
        model: str = "saaras:v3",
    ) -> TranscriptionResult:
        """
        Convert speech audio bytes → text transcript using Sarvam saaras:v3.
        """
        if not self._api_key:
            raise ValueError("SARVAM_API_KEY is not configured.")

        url = f"{SARVAM_BASE_URL}/speech-to-text"
        files = {
            "file": ("audio.wav", audio_bytes, "audio/wav"),
        }
        data = {
            "model": model,
            "language_code": language_code,
        }

        try:
            with httpx.Client(timeout=self._timeout) as client:
                resp = client.post(url, headers=self._headers(), data=data, files=files)
                resp.raise_for_status()
                payload = resp.json()
                transcript = payload.get("transcript", "")
                detected_lang = payload.get("language_code", language_code)
                return TranscriptionResult(text=transcript, language_code=detected_lang)
        except httpx.HTTPStatusError as exc:
            logger.error("Sarvam STT HTTP error: %s — %s", exc.response.status_code, exc.response.text)
            raise RuntimeError(f"Sarvam STT failed: {exc.response.text}") from exc
        except Exception as exc:
            logger.error("Sarvam STT request failed: %s", exc)
            raise RuntimeError(f"Sarvam STT connection failed: {exc}") from exc

    def translate(
        self,
        text: str,
        target_language_code: str,
        source_language_code: str = "en-IN",
        mode: str = "formal",
        model: str = "mayura:v1",
    ) -> str:
        """
        Translate text from source language to target Indian language using Sarvam mayura:v1.
        """
        if not text.strip() or target_language_code == source_language_code:
            return text

        if not self._api_key:
            return text

        url = f"{SARVAM_BASE_URL}/translate"
        payload = {
            "input": text,
            "source_language_code": source_language_code,
            "target_language_code": target_language_code,
            "mode": mode,
            "model": model,
        }
        headers = {
            **self._headers(),
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=self._timeout) as client:
                resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                translated = data.get("translated_text", "")
                return translated if translated else text
        except Exception as exc:
            logger.warning(
                "Sarvam translation failed for %s (%s). Falling back to original text.",
                target_language_code,
                exc,
            )
            return text

    def synthesize(
        self,
        text: str,
        target_language_code: str = "hi-IN",
        speaker: str = "ritu",
        model: str = "bulbul:v3",
        pace: float = 1.15,
        speech_sample_rate: int = 22050,
    ) -> SynthesisResult:
        """
        Convert text → speech audio bytes using Sarvam bulbul:v3.
        1. Translates English text to target Indian script if needed.
        2. Chunks text naturally into < 500 character segments.
        3. Calls Sarvam Bulbul v3 with requested voice, pace, and sampling rate.
        """
        if not self._api_key:
            raise ValueError("SARVAM_API_KEY is not configured.")

        # Validate / normalize speaker
        chosen_speaker = speaker.lower() if speaker else "ritu"
        if chosen_speaker not in ALL_VALID_SPEAKERS:
            chosen_speaker = "ritu"

        # Translate to target Indian language script if not English
        spoken_text = text
        if target_language_code != "en-IN":
            spoken_text = self.translate(
                text=text,
                target_language_code=target_language_code,
                source_language_code="en-IN",
            )

        # Chunk text to satisfy Sarvam's 500 characters limit per input
        chunks = chunk_text(spoken_text, max_chars=400)
        if not chunks:
            chunks = [spoken_text[:400]]

        url = f"{SARVAM_BASE_URL}/text-to-speech"
        json_body = {
            "inputs": chunks,
            "target_language_code": target_language_code,
            "speaker": chosen_speaker,
            "model": model,
            "pace": pace,
            "speech_sample_rate": speech_sample_rate,
            "enable_preprocessing": True,
        }

        headers = {
            **self._headers(),
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=self._timeout) as client:
                resp = client.post(url, headers=headers, json=json_body)
                resp.raise_for_status()
                payload = resp.json()
                audios = payload.get("audios", [])
                if not audios:
                    raise RuntimeError("Sarvam TTS returned no audio data.")

                # If single combined audio or first audio chunk
                audio_bytes = base64.b64decode(audios[0])
                return SynthesisResult(
                    audio_bytes=audio_bytes,
                    content_type="audio/wav",
                    translated_text=spoken_text,
                )
        except httpx.HTTPStatusError as exc:
            logger.error("Sarvam TTS HTTP error: %s — %s", exc.response.status_code, exc.response.text)
            raise RuntimeError(f"Sarvam TTS failed: {exc.response.text}") from exc
        except Exception as exc:
            logger.error("Sarvam TTS request failed: %s", exc)
            raise RuntimeError(f"Sarvam TTS connection failed: {exc}") from exc
