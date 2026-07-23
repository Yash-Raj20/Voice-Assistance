"""
Voice Service

Handles Speech-to-Text (STT) and Text-to-Speech (TTS) using OpenAI's APIs.
"""

from io import BytesIO
from typing import BinaryIO

import openai
from fastapi import HTTPException

from app.config.settings import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class VoiceService:
    """Service class for handling voice and audio operations."""

    @staticmethod
    async def transcribe_audio(audio_file: BinaryIO, filename: str) -> str:
        """
        Transcribes audio using OpenAI's Whisper model.
        """
        settings = get_settings()
        if not settings.openai_api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")

        client = openai.AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())

        try:
            logger.info("Transcribing audio file", filename=filename)
            # The openai client requires a tuple of (filename, file_object) or just a file object with a .name attribute
            audio_tuple = (filename, audio_file)
            
            response = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_tuple
            )
            return response.text
        except Exception as e:
            logger.error("Error during transcription", error=str(e))
            raise HTTPException(status_code=500, detail="Failed to transcribe audio")

    @staticmethod
    async def generate_speech(text: str) -> BytesIO:
        """
        Generates speech from text using OpenAI's TTS model.
        """
        settings = get_settings()
        if not settings.openai_api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")

        client = openai.AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())

        try:
            logger.info("Generating speech for text length", length=len(text))
            
            response = await client.audio.speech.create(
                model="tts-1",
                voice="alloy", # or nova, shimmer, echo, onyx, fable
                input=text
            )
            
            audio_buffer = BytesIO(response.read())
            audio_buffer.seek(0)
            return audio_buffer
            
        except Exception as e:
            logger.error("Error during speech synthesis", error=str(e))
            raise HTTPException(status_code=500, detail="Failed to generate speech")
