import logging
import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings

from .serializers import (
    GenerateRequestSerializer,
    GenerateResponseSerializer,
    ErrorResponseSerializer,
    TTSRequestSerializer,
    TTSResponseSerializer,
    STTRequestSerializer,
    STTResponseSerializer
)
from .services.openai_client import OpenAIClient, OpenAIAPIError
from .services.tts_service import TTSService, TTSServiceError
from .services.stt_service import STTService, STTServiceError
from .models import AIRequest

logger = logging.getLogger(__name__)


class GenerateTextView(APIView):
    """
    POST /api/v1/generate/

    Accepts a text prompt and returns AI-generated content.

    Request:
        {
            "prompt": "Explain black holes simply"
        }

    Success Response (200):
        {
            "success": true,
            "response": "Black holes are regions of space..."
        }

    Error Response (400/500):
        {
            "success": false,
            "error": "Error message"
        }
    """

    def post(self, request):
        """
        Handle POST request for text generation.
        """
        start_time = time.time()

        # Step 1: Validate request data
        serializer = GenerateRequestSerializer(data=request.data)
        if not serializer.is_valid():
            error_message = self._format_validation_errors(serializer.errors)
            logger.warning(f"Validation failed: {error_message}")

            # Log failed request
            self._log_request(
                prompt=request.data.get('prompt', ''),
                response='',
                success=False,
                error_message=error_message,
                response_time_ms=0
            )

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_400_BAD_REQUEST
            )

        prompt = serializer.validated_data['prompt']

        # Step 2: Call OpenAI API
        try:
            openai_client = OpenAIClient()
            generated_text = openai_client.generate(prompt)

            # Calculate response time
            response_time_ms = int((time.time() - start_time) * 1000)

            # Log successful request
            self._log_request(
                prompt=prompt,
                response=generated_text,
                success=True,
                error_message=None,
                response_time_ms=response_time_ms
            )

            # Step 3: Automatically generate TTS audio
            audio_url = None
            tts_error = None
            try:
                tts_service = TTSService()
                audio_url = tts_service.generate_audio(generated_text, language='uz')
                logger.info(f"TTS audio generated automatically: {audio_url}")
            except Exception as e:
                # Log TTS error but don't fail the entire request
                tts_error = str(e)
                logger.warning(f"TTS generation failed (non-critical): {tts_error}")

            # Return success response with audio URL
            response_data = {
                'success': True,
                'response': generated_text,
                'audio_url': audio_url
            }

            logger.info(f"Request completed successfully in {response_time_ms}ms")
            return Response(response_data, status=status.HTTP_200_OK)

        except OpenAIAPIError as e:
            # Handle OpenAI API specific errors
            error_message = str(e)
            logger.error(f"OpenAI API error: {error_message}")

            response_time_ms = int((time.time() - start_time) * 1000)

            # Log failed request
            self._log_request(
                prompt=prompt,
                response='',
                success=False,
                error_message=error_message,
                response_time_ms=response_time_ms
            )

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        except Exception as e:
            # Handle unexpected errors
            error_message = "An unexpected error occurred. Please try again later."
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)

            response_time_ms = int((time.time() - start_time) * 1000)

            self._log_request(
                prompt=prompt,
                response='',
                success=False,
                error_message=str(e),
                response_time_ms=response_time_ms
            )

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _format_validation_errors(self, errors):
        if isinstance(errors, dict):
            for field, messages in errors.items():
                if isinstance(messages, list) and messages:
                    return messages[0]
                return str(messages)
        return "Invalid request data"

    def _log_request(self, prompt, response, success, error_message, response_time_ms):
        try:
            AIRequest.objects.create(
                prompt=prompt,
                response=response,
                success=success,
                error_message=error_message,
                response_time_ms=response_time_ms
            )
        except Exception as e:
            logger.error(f"Failed to log request: {e}")


class ProcessGeneratedResponseView(APIView):
    """
    POST /api/process-generated/

    Converts generated text to speech (TTS) and returns audio URL.

    Request:
        {
            "text": "Qora tuynuklar kosmosning juda qiziq...",
            "language": "uz"  // optional, defaults to 'uz'
        }

    Success Response (200):
        {
            "success": true,
            "audio_url": "/media/audio/tts_abc123.mp3",
            "text": "Qora tuynuklar...",
            "language": "uz"
        }

    Error Response (400/500):
        {
            "success": false,
            "error": "Error message"
        }
    """

    def post(self, request):
        """
        Handle POST request for text-to-speech conversion.
        """
        start_time = time.time()

        # Step 1: Validate request data
        serializer = TTSRequestSerializer(data=request.data)
        if not serializer.is_valid():
            error_message = self._format_validation_errors(serializer.errors)
            logger.warning(f"TTS validation failed: {error_message}")

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_400_BAD_REQUEST
            )

        text = serializer.validated_data['text']
        language = serializer.validated_data.get('language', 'uz')

        # Step 2: Generate TTS audio
        try:
            tts_service = TTSService()

            # Validate language
            if not tts_service.validate_language(language):
                supported = ', '.join(tts_service.get_supported_languages().keys())
                error_message = f"Unsupported language '{language}'. Supported: {supported}"
                logger.warning(error_message)

                return Response(
                    ErrorResponseSerializer({'error': error_message}).data,
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Generate audio
            audio_url = tts_service.generate_audio(text, language)

            # Calculate processing time
            processing_time_ms = int((time.time() - start_time) * 1000)

            # Return success response
            response_data = TTSResponseSerializer({
                'success': True,
                'audio_url': audio_url,
                'text': text,
                'language': language
            }).data

            logger.info(f"TTS processing completed successfully in {processing_time_ms}ms")
            return Response(response_data, status=status.HTTP_200_OK)

        except TTSServiceError as e:
            # Handle TTS service specific errors
            error_message = str(e)
            logger.error(f"TTS service error: {error_message}")

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        except Exception as e:
            # Handle unexpected errors
            error_message = "An unexpected error occurred during TTS processing."
            logger.error(f"Unexpected TTS error: {str(e)}", exc_info=True)

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _format_validation_errors(self, errors):
        if isinstance(errors, dict):
            for field, messages in errors.items():
                if isinstance(messages, list) and messages:
                    return messages[0]
                return str(messages)
        return "Invalid request data"


class TranscribeAudioView(APIView):
    """
    POST /api/transcribe/

    Accepts an audio file and returns transcribed text using OpenAI STT.

    Request:
        multipart/form-data
        {
            "audio_file": <audio file>
        }

    Success Response (200):
        {
            "success": true,
            "text": "Transcribed text from audio..."
        }

    Error Response (400/500):
        {
            "success": false,
            "error": "Error message"
        }
    """

    def post(self, request):
        """
        Handle POST request for speech-to-text transcription.
        """
        start_time = time.time()

        # Step 1: Validate request data
        serializer = STTRequestSerializer(data=request.data)
        if not serializer.is_valid():
            error_message = self._format_validation_errors(serializer.errors)
            logger.warning(f"STT validation failed: {error_message}")

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_400_BAD_REQUEST
            )

        audio_file = serializer.validated_data['audio_file']

        # Step 2: Transcribe audio
        try:
            stt_service = STTService()

            # Transcribe audio
            transcribed_text = stt_service.transcribe_audio(audio_file)

            # Calculate processing time
            processing_time_ms = int((time.time() - start_time) * 1000)

            # Return success response
            response_data = STTResponseSerializer({
                'success': True,
                'text': transcribed_text
            }).data

            logger.info(f"STT transcription completed successfully in {processing_time_ms}ms")
            return Response(response_data, status=status.HTTP_200_OK)

        except STTServiceError as e:
            # Handle STT service specific errors
            error_message = str(e)
            logger.error(f"STT service error: {error_message}")

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        except Exception as e:
            # Handle unexpected errors
            error_message = "An unexpected error occurred during transcription."
            logger.error(f"Unexpected STT error: {str(e)}", exc_info=True)

            return Response(
                ErrorResponseSerializer({'error': error_message}).data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def _format_validation_errors(self, errors):
        if isinstance(errors, dict):
            for field, messages in errors.items():
                if isinstance(messages, list) and messages:
                    return messages[0]
                return str(messages)
        return "Invalid request data"
