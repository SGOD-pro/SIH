"""
app/api/v1/voice.py

Voice endpoints (STT and TTS) powered by Sarvam AI (Step 16).
"""
from __future__ import annotations

import base64
import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from app.api.deps import get_language_service
from app.core.errors import error_response
from app.ports.language import LanguagePort
from app.schemas.voice import SynthesizeRequest, SynthesizeResponse, TranscribeResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post("/transcribe")
async def transcribe_speech(
    file: UploadFile = File(...),
    language_code: str = Form(default="hi-IN"),
    service: LanguagePort = Depends(get_language_service),
):
    """
    Speech-to-Text endpoint using Sarvam saaras:v3.
    Accepts an audio file upload and returns the transcribed text.
    """
    try:
        audio_bytes = await file.read()
        if not audio_bytes:
            return error_response(400, "INVALID_AUDIO", "Empty audio file received.")

        result = service.transcribe(audio_bytes, language_code=language_code)
        return {"data": {"text": result.text, "language_code": result.language_code}}
    except ValueError as exc:
        return error_response(503, "VOICE_SERVICE_UNAVAILABLE", str(exc))
    except RuntimeError as exc:
        return error_response(502, "VOICE_PROCESSING_FAILED", str(exc))
    except Exception as exc:
        logger.exception("Unexpected error during voice transcription")
        return error_response(500, "INTERNAL_ERROR", "Failed to transcribe audio.")


@router.post("/synthesize")
async def synthesize_speech(
    req: SynthesizeRequest,
    service: LanguagePort = Depends(get_language_service),
):
    """
    Text-to-Speech endpoint using Sarvam bulbul:v3 with native Indian script translation.
    Accepts text and returns base64-encoded audio.
    """
    try:
        result = service.synthesize(
            text=req.text,
            target_language_code=req.target_language_code,
            speaker=req.speaker,
            pace=req.pace,
            speech_sample_rate=req.speech_sample_rate,
        )
        audio_b64 = base64.b64encode(result.audio_bytes).decode("utf-8")
        return {
            "data": {
                "audio_base64": audio_b64,
                "content_type": result.content_type,
                "translated_text": result.translated_text,
            }
        }
    except ValueError as exc:
        return error_response(503, "VOICE_SERVICE_UNAVAILABLE", str(exc))
    except RuntimeError as exc:
        return error_response(502, "VOICE_PROCESSING_FAILED", str(exc))
    except Exception as exc:
        logger.exception("Unexpected error during voice synthesis")
        return error_response(500, "INTERNAL_ERROR", "Failed to synthesize speech.")
