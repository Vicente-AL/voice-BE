from pydantic import BaseModel, Field
from typing import Optional


class VoiceTranslationRequest(BaseModel):
    """Request model for voice translation"""
    target_language: str = Field(
        ..., 
        description="Target language for translation (e.g., 'Spanish', 'French', 'Japanese')",
        min_length=2
    )
    source_language: Optional[str] = Field(
        None,
        description="Source language code in ISO-639-1 format (e.g., 'en', 'es', 'fr'). Leave empty for auto-detection."
    )
    voice: Optional[str] = Field(
        "alloy",
        description="Voice for TTS output: alloy, echo, fable, onyx, nova, shimmer"
    )


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
