from rest_framework import serializers
from django.conf import settings


class GenerateRequestSerializer(serializers.Serializer):
    prompt = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        min_length=1,
        max_length=2000,
        error_messages={
            'required': 'Prompt is required',
            'blank': 'Prompt cannot be empty',
            'min_length': f'Prompt must be at least 1 character',
            'max_length': f'Prompt must not exceed 2000 characters',
        }
    )

    def validate_prompt(self, value):
        value = ' '.join(value.split())

        if not value:
            raise serializers.ValidationError("Prompt cannot be empty after cleaning")

        return value


class GenerateResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField(default=True)
    response = serializers.CharField()


class ErrorResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField(default=False)
    error = serializers.CharField()


class TTSRequestSerializer(serializers.Serializer):
    text = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        min_length=1,
        max_length=5000,
        error_messages={
            'required': 'Text is required',
            'blank': 'Text cannot be empty',
            'min_length': 'Text must be at least 1 character',
            'max_length': 'Text must not exceed 5000 characters',
        }
    )
    language = serializers.CharField(
        required=False,
        default='uz',
        max_length=10,
        error_messages={
            'max_length': 'Language code must not exceed 10 characters',
        }
    )

    def validate_text(self, value):
        value = ' '.join(value.split())
        if not value:
            raise serializers.ValidationError("Text cannot be empty after cleaning")
        return value


class TTSResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField(default=True)
    audio_url = serializers.CharField()
    text = serializers.CharField()
    language = serializers.CharField()


class STTRequestSerializer(serializers.Serializer):
    audio_file = serializers.FileField(
        required=True,
        error_messages={
            'required': 'Audio file is required',
            'invalid': 'Invalid audio file',
        }
    )

    def validate_audio_file(self, value):
        # Check file size (max 25MB as per OpenAI limit)
        max_size = 25 * 1024 * 1024  # 25MB in bytes
        if value.size > max_size:
            raise serializers.ValidationError(
                f"Audio file size must not exceed 25MB. Current size: {value.size / (1024 * 1024):.2f}MB"
            )

        # Validate file extension
        allowed_extensions = ['mp3', 'mp4', 'mpeg', 'mpga', 'm4a', 'wav', 'webm']
        file_extension = value.name.lower().split('.')[-1]

        if file_extension not in allowed_extensions:
            raise serializers.ValidationError(
                f"Unsupported audio format '{file_extension}'. Supported formats: {', '.join(allowed_extensions)}"
            )

        return value


class STTResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField(default=True)
    text = serializers.CharField()