"""
app/schemas/voice.py

Pydantic schemas for voice STT, translation, and TTS endpoints.
"""
from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class TranscribeResponse(BaseModel):
    text: str
    language_code: str


class SynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text to convert to speech")
    target_language_code: str = Field(default="hi-IN", description="Language code e.g. hi-IN, od-IN, en-IN")
    speaker: str = Field(default="ritu", description="Bulbul v3 speaker profile e.g. ritu, priya, neha, pooja, simran, kavya, shubh, arvind")
    pace: float = Field(default=1.15, description="Speech rate pace multiplier")
    speech_sample_rate: int = Field(default=22050, description="Speech sampling rate in Hz")


class SynthesizeResponse(BaseModel):
    audio_base64: str
    content_type: str = "audio/wav"
    translated_text: Optional[str] = None
