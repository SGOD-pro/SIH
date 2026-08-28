"""
tests/integration/test_voice.py

Integration tests for /api/v1/voice/transcribe and /api/v1/voice/synthesize.
"""
from __future__ import annotations

import io
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.ports.language import SynthesisResult, TranscriptionResult

client = TestClient(app)


def test_voice_synthesize_endpoint():
    mock_service = MagicMock()
    mock_service.synthesize.return_value = SynthesisResult(
        audio_bytes=b"sample_audio_data",
        content_type="audio/wav",
    )

    from app.api.deps import get_language_service

    app.dependency_overrides[get_language_service] = lambda: mock_service

    try:
        response = client.post(
            "/api/v1/voice/synthesize",
            json={
                "text": "Bhubaneswar mandi offers the highest return.",
                "target_language_code": "hi-IN",
                "speaker": "meera",
            },
        )
        assert response.status_code == 200
        payload = response.json()
        assert "data" in payload
        assert "audio_base64" in payload["data"]
        assert payload["data"]["content_type"] == "audio/wav"
    finally:
        app.dependency_overrides.clear()


def test_voice_transcribe_endpoint():
    mock_service = MagicMock()
    mock_service.transcribe.return_value = TranscriptionResult(
        text="Tomato 500 kg Bhubaneswar",
        language_code="hi-IN",
    )

    from app.api.deps import get_language_service

    app.dependency_overrides[get_language_service] = lambda: mock_service

    try:
        audio_file = io.BytesIO(b"fake_wav_data")
        response = client.post(
            "/api/v1/voice/transcribe",
            files={"file": ("audio.wav", audio_file, "audio/wav")},
            data={"language_code": "hi-IN"},
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["data"]["text"] == "Tomato 500 kg Bhubaneswar"
        assert payload["data"]["language_code"] == "hi-IN"
    finally:
        app.dependency_overrides.clear()
