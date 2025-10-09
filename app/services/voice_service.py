import asyncio
from openai import AsyncOpenAI
from fastapi import UploadFile, HTTPException
from typing import BinaryIO
import io

from app.config import get_settings


class VoiceTranslationService:
    """Service for handling voice-to-voice translation using OpenAI APIs"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = AsyncOpenAI(api_key=self.settings.openai_api_key)
    
    async def transcribe_audio(self, audio_file: BinaryIO, source_language: str = None) -> str:
        """
        Transcribe audio to text using Whisper API
        
        Args:
            audio_file: Audio file binary data
            source_language: Optional source language code (ISO-639-1, e.g., 'en', 'es', 'fr')
        
        Returns:
            Transcribed text
        """
        try:
            # Prepare transcription parameters
            params = {
                "model": self.settings.whisper_model,
                "file": audio_file,
            }
            
            # Validate source_language is ISO-639-1 format (2 letters) if provided
            if source_language and len(source_language) == 2 and source_language.isalpha():
                params["language"] = source_language.lower()
            
            # Call Whisper API
            transcription = await self.client.audio.transcriptions.create(**params)
            return transcription.text
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Transcription failed: {str(e)}"
            )
    
    async def translate_text(
        self, 
        text: str, 
        target_language: str,
        source_language: str = None
    ) -> str:
        """
        Translate text to target language using GPT
        
        Args:
            text: Text to translate
            target_language: Target language name
            source_language: Optional source language name
        
        Returns:
            Translated text
        """
        try:
            # Create optimized translation prompt
            if source_language:
                prompt = f"Translate the following text from {source_language} to {target_language}. Only provide the translation, nothing else:\n\n{text}"
            else:
                prompt = f"Translate the following text to {target_language}. Only provide the translation, nothing else:\n\n{text}"
            
            # Call GPT API
            response = await self.client.chat.completions.create(
                model=self.settings.gpt_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional translator. Provide accurate, natural-sounding translations. Return only the translated text without any explanations or additional content."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for more consistent translations
                max_tokens=1000
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Translation failed: {str(e)}"
            )
    
    async def text_to_speech(self, text: str, voice: str = "alloy") -> bytes:
        """
        Convert text to speech using OpenAI TTS API
        
        Args:
            text: Text to convert to speech
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
        
        Returns:
            Audio data in MP3 format
        """
        try:
            # Call TTS API
            response = await self.client.audio.speech.create(
                model=self.settings.tts_model,
                voice=voice,
                input=text,
                response_format="mp3"
            )
            
            # Read the response content
            audio_data = response.content
            
            return audio_data
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Text-to-speech failed: {str(e)}"
            )
    
    async def process_voice_translation(
        self,
        audio_file: UploadFile,
        target_language: str,
        source_language: str = None,
        voice: str = "alloy"
    ) -> bytes:
        """
        Complete voice-to-voice translation pipeline
        
        Args:
            audio_file: Uploaded audio file
            target_language: Target language for translation
            source_language: Optional source language
            voice: Voice for TTS output
        
        Returns:
            Translated audio in MP3 format
        """
        # Read audio file
        audio_content = await audio_file.read()
        
        # Check file size
        file_size_mb = len(audio_content) / (1024 * 1024)
        if file_size_mb > self.settings.max_audio_size_mb:
            raise HTTPException(
                status_code=413,
                detail=f"Audio file too large. Maximum size: {self.settings.max_audio_size_mb}MB"
            )
        
        # Create a file-like object for the audio
        audio_buffer = io.BytesIO(audio_content)
        audio_buffer.name = audio_file.filename or "audio.mp3"
        
        # Step 1: Transcribe audio to text
        transcribed_text = await self.transcribe_audio(audio_buffer, source_language)
        
        # If transcription is empty, return error
        if not transcribed_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No speech detected in audio file"
            )
        
        # Step 2: Translate text to target language
        translated_text = await self.translate_text(
            transcribed_text,
            target_language,
            source_language
        )
        
        # Step 3: Convert translated text to speech
        output_audio = await self.text_to_speech(translated_text, voice)
        
        return output_audio
