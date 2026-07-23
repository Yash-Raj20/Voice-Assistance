"""
Voice API Endpoints
"""

from fastapi import APIRouter, File, Form, Query, Response, UploadFile, status
from fastapi.responses import StreamingResponse

from app.dependencies.auth import CurrentUser
from app.schemas.common import APIResponse
from app.services.voice_service import VoiceService

router = APIRouter(prefix="/voice", tags=["Voice"])


@router.post("/transcribe", response_model=APIResponse[str])
async def transcribe_audio(
    current_user: CurrentUser,
    audio: UploadFile = File(...)
) -> APIResponse[str]:
    """Upload an audio file to be transcribed to text (STT)."""
    
    # We read the file fully into memory. For very large files, streaming is better.
    # Voice assistant queries are typically small.
    file_content = await audio.read()
    
    from io import BytesIO
    buffer = BytesIO(file_content)
    buffer.name = audio.filename or "audio.m4a"

    transcription = await VoiceService.transcribe_audio(buffer, buffer.name)

    return APIResponse(
        success=True,
        message="Transcription successful",
        data=transcription
    )

@router.get("/synthesize", response_class=StreamingResponse)
async def synthesize_speech(
    current_user: CurrentUser,
    text: str = Query(..., description="Text to synthesize into speech")
):
    """Synthesize text into speech (TTS) and return the audio stream."""
    
    audio_buffer = await VoiceService.generate_speech(text)

    return StreamingResponse(
        audio_buffer, 
        media_type="audio/mpeg",
        headers={
            "Content-Disposition": f"attachment; filename=response.mp3"
        }
    )
