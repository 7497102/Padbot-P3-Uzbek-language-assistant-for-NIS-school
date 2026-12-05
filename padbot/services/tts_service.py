import os
import logging
import uuid
from openai import OpenAI
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

logger = logging.getLogger(__name__)


class TTSServiceError(Exception):
    """Custom exception for TTS service errors"""
    pass


class TTSService:
    """
    Service for converting text to speech using OpenAI Text-to-Speech API.
    Supports multiple languages with high-quality voices.
    """

    def __init__(self):
        """Initialize TTS service"""
        self.api_key = getattr(settings, 'OPENAI_API_KEY', None)
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not configured in settings")

        self.client = OpenAI(api_key=self.api_key)
        self.default_voice = 'nova'  # OpenAI TTS voice (alloy, echo, fable, onyx, nova, shimmer)
        self.model = 'tts-1-hd'  # or 'tts-1-hd' for higher quality
        self.audio_format = 'mp3'

    def generate_audio(self, text, language=None, voice=None):
        """
        Convert text to speech and save as audio file using OpenAI TTS.

        Args:
            text (str): The text to convert to speech
            language (str, optional): Language code (maintained for compatibility, not used by OpenAI)
            voice (str, optional): Voice to use (alloy, echo, fable, onyx, nova, shimmer)

        Returns:
            str: URL path to the generated audio file

        Raises:
            TTSServiceError: If TTS generation fails
        """
        if not text:
            raise TTSServiceError("Text cannot be empty")

        voice = voice or self.default_voice

        try:
            logger.info(f"Generating OpenAI TTS audio for text length: {len(text)} chars, voice: {voice}")

            # Generate audio using OpenAI TTS with streaming
            response = self.client.audio.speech.create(
                model=self.model,
                voice=voice,
                input=text,
                response_format="mp3"
            )

            # Generate unique filename
            filename = f"tts_{uuid.uuid4().hex}.{self.audio_format}"
            filepath = os.path.join('audio', filename)

            # Stream the audio content and save it
            audio_content = b''
            for chunk in response.iter_bytes():
                audio_content += chunk

            # Save using Django's storage
            saved_path = default_storage.save(filepath, ContentFile(audio_content))

            # Generate URL for the audio file
            audio_url = default_storage.url(saved_path)

            logger.info(f"OpenAI TTS audio generated successfully: {audio_url}")
            return audio_url

        except Exception as e:
            error_msg = f"Failed to generate OpenAI TTS audio: {str(e)}"
            logger.error(error_msg, exc_info=True)
            raise TTSServiceError(error_msg)

    def get_supported_voices(self):
        """
        Get list of available OpenAI TTS voices.

        Returns:
            dict: Dictionary of voice names and descriptions
        """
        return {
            'alloy': 'Alloy - Neutral and balanced',
            'echo': 'Echo - Clear and articulate',
            'fable': 'Fable - Warm and engaging',
            'onyx': 'Onyx - Deep and authoritative',
            'nova': 'Nova - Energetic and friendly',
            'shimmer': 'Shimmer - Soft and gentle',
        }

    def get_supported_languages(self):
        """
        Get list of supported languages (for backward compatibility).
        Note: OpenAI TTS supports multiple languages automatically.

        Returns:
            dict: Dictionary of supported language codes and names
        """
        return {
            'uz': 'Uzbek',
            'ru': 'Russian',
            'en': 'English',
            'tr': 'Turkish',
            'kk': 'Kazakh',
        }

    def validate_language(self, language_code):
        """
        Validate if language code is supported (for backward compatibility).
        Note: OpenAI TTS is multilingual and doesn't require language codes.

        Args:
            language_code (str): Language code to validate

        Returns:
            bool: True if language is supported
        """
        supported = self.get_supported_languages()
        return language_code in supported

    def validate_voice(self, voice_name):
        """
        Validate if voice name is supported.

        Args:
            voice_name (str): Voice name to validate

        Returns:
            bool: True if voice is supported
        """
        supported = self.get_supported_voices()
        return voice_name in supported
