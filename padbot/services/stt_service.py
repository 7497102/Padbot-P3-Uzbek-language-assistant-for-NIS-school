import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)


class STTServiceError(Exception):
    """Custom exception for STT service errors"""
    pass


class STTService:
    """
    Service for converting speech to text using OpenAI Speech-to-Text API.
    Supports multiple languages and audio formats.
    """

    def __init__(self):
        """Initialize STT service"""
        self.api_key = getattr(settings, 'OPENAI_API_KEY', None)
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not configured in settings")

        self.client = OpenAI(api_key=self.api_key)
        self.model = 'gpt-4o-transcribe'

        # Supported audio formats
        self.supported_formats = [
            'mp3', 'mp4', 'mpeg', 'mpga',
            'm4a', 'wav', 'webm'
        ]

    def transcribe_audio(self, audio_file):
        """
        Convert speech to text using OpenAI STT.

        Args:
            audio_file: Django UploadedFile object containing the audio to transcribe

        Returns:
            str: Transcribed text from the audio

        Raises:
            STTServiceError: If STT transcription fails
        """
        if not audio_file:
            raise STTServiceError("Audio file cannot be empty")

        try:
            logger.info(f"Transcribing audio file: {audio_file.name}")

            # Read the file content
            audio_file.seek(0)  # Reset file pointer to beginning
            file_content = audio_file.read()

            # Create a tuple format that OpenAI expects: (filename, file_content, content_type)
            file_tuple = (audio_file.name, file_content, audio_file.content_type)

            # Transcribe audio using OpenAI STT
            transcription = self.client.audio.transcriptions.create(
                model=self.model,
                file=file_tuple
            )

            transcribed_text = transcription.text.strip()

            if not transcribed_text:
                raise STTServiceError("Empty transcription result")

            logger.info(f"Audio transcribed successfully. Text length: {len(transcribed_text)} chars")
            return transcribed_text

        except Exception as e:
            error_msg = f"Failed to transcribe audio: {str(e)}"
            logger.error(error_msg, exc_info=True)
            raise STTServiceError(error_msg)

    def get_supported_formats(self):
        """
        Get list of supported audio formats.

        Returns:
            list: List of supported audio format extensions
        """
        return self.supported_formats

    def validate_audio_format(self, filename):
        """
        Validate if audio file format is supported.

        Args:
            filename (str): Name of the audio file

        Returns:
            bool: True if format is supported
        """
        if not filename:
            return False

        extension = filename.lower().split('.')[-1]
        return extension in self.supported_formats
