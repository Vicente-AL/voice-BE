from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import io
from typing import Optional

from app.config import get_settings
from app.services import VoiceTranslationService
from app.models import ErrorResponse

# Initialize FastAPI app
app = FastAPI(
    title="Voice-to-Voice Translation API",
    description="High-performance voice translation service using OpenAI APIs",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize settings and services
settings = get_settings()
voice_service = VoiceTranslationService()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Voice-to-Voice Translation API",
        "version": "1.0.0"
    }


@app.post(
    "/api/translate-voice",
    response_class=StreamingResponse,
    responses={
        200: {
            "description": "Translated audio file",
            "content": {"audio/mpeg": {}}
        },
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Translate voice to another language",
    description="""
    Upload an audio file and receive the translation in the target language as audio.
    
    **Process:**
    1. Audio is transcribed using Whisper
    2. Text is translated using GPT-4
    3. Translated text is converted to speech using TTS
    
    **Supported audio formats:** mp3, mp4, mpeg, mpga, m4a, wav, webm
    
    **Max file size:** 25MB
    """
)
async def translate_voice(
    audio: UploadFile = File(
        ...,
        description="Audio file to translate (mp3, wav, m4a, etc.)"
    ),
    target_language: str = Form(
        ...,
        description="Target language (e.g., 'Spanish', 'French', 'Japanese', 'Korean')"
    ),
    source_language: Optional[str] = Form(
        None,
        description="Source language code ISO-639-1 format (e.g., 'en', 'es', 'fr'). Leave empty for auto-detection."
    ),
    voice: Optional[str] = Form(
        "alloy",
        description="Output voice: alloy, echo, fable, onyx, nova, shimmer"
    )
):
    """
    Main endpoint for voice-to-voice translation
    
    Returns audio file in MP3 format with the translated speech
    """
    try:
        # Validate voice option
        valid_voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        if voice not in valid_voices:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid voice. Must be one of: {', '.join(valid_voices)}"
            )
        
        # Process the voice translation
        output_audio = await voice_service.process_voice_translation(
            audio_file=audio,
            target_language=target_language,
            source_language=source_language,
            voice=voice
        )
        
        # Return audio as streaming response
        audio_stream = io.BytesIO(output_audio)
        
        return StreamingResponse(
            audio_stream,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"attachment; filename=translated_audio.mp3",
                "Cache-Control": "no-cache"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
