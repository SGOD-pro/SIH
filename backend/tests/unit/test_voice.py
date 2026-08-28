"""
tests/unit/test_voice.py

Unit tests for SarvamClient (STT saaras:v3, TTS bulbul:v3).
"""
from __future__ import annotations

import base64
from unittest.mock import MagicMock, patch

import httpx
import pytest

from app.infrastructure.language.sarvam_client import SarvamClient


def test_sarvam_transcribe_success():
    client = SarvamClient(api_key="test_api_key")
    fake_audio = b"fake_wav_audio_bytes"

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "transcript": "टमाटर का क्या भाव है",
        "language_code": "hi-IN",
    }

    with patch("httpx.Client.post", return_value=mock_resp) as mock_post:
        result = client.transcribe(fake_audio, language_code="hi-IN")
        assert result.text == "टमाटर का क्या भाव है"
        assert result.language_code == "hi-IN"
        assert mock_post.called


def test_sarvam_synthesize_success():
    client = SarvamClient(api_key="test_api_key")
    sample_wav_b64 = base64.b64encode(b"RIFF....WAVEfmt").decode("utf-8")

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "audios": [sample_wav_b64],
    }

    with patch("httpx.Client.post", return_value=mock_resp) as mock_post:
        result = client.synthesize("आज भुवनेश्वर मंडी में बेचना सबसे अच्छा है", target_language_code="hi-IN")
        assert result.audio_bytes == b"RIFF....WAVEfmt"
        assert result.content_type == "audio/wav"
        assert mock_post.called


def test_sarvam_missing_api_key_raises():
    client = SarvamClient(api_key="")
    with pytest.raises(ValueError, match="SARVAM_API_KEY is not configured"):
        client.transcribe(b"some_audio")
