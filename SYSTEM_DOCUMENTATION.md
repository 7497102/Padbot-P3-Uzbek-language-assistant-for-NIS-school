# PADBOT TTS System Documentation

## Overview

PADBOT is an AI-powered assistant for NIS school that combines OpenAI's GPT models for text generation and OpenAI's Text-to-Speech (TTS) API for audio generation. The system provides responses in Uzbek language about NIS school information and automatically converts them to speech.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Application                      │
│              (Web Browser / Mobile App / API)                │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Django REST Framework                     │
│                         (Views Layer)                        │
├─────────────────────────────────────────────────────────────┤
│  ┌────────────────────┐        ┌──────────────────────┐    │
│  │ GenerateTextView   │        │ ProcessGeneratedView │    │
│  └──────────┬─────────┘        └──────────┬───────────┘    │
│             │                               │                │
│             ▼                               ▼                │
│  ┌────────────────────┐        ┌──────────────────────┐    │
│  │  OpenAI Client     │        │   TTS Service        │    │
│  │  (Text Generation) │        │   (Audio Generation) │    │
│  └──────────┬─────────┘        └──────────┬───────────┘    │
└─────────────┼────────────────────────────┼─────────────────┘
              │                             │
              ▼                             ▼
    ┌──────────────────┐        ┌──────────────────┐
    │   OpenAI API     │        │  OpenAI TTS API  │
    │   (GPT-4o-mini)  │        │   (tts-1 model)  │
    └──────────────────┘        └──────────────────┘
```

## Core Components

### 1. OpenAI Client (`padbot/services/openai_client.py`)

**Purpose:** Handles communication with OpenAI's GPT API for text generation.

**Key Features:**
- Uses GPT-4o-mini model for cost-effective responses
- Implements system instructions specific to NIS school
- Configured to respond only in Uzbek language
- Error handling with custom exceptions

**How it works:**

```python
# 1. Initialize client with API key and system instructions
client = OpenAIClient()

# 2. System instruction is automatically included
system_instruction = """
You are a helpful PADBOT AI assistant of NIS school.
Your role is to provide clear, accurate responses in Uzbek language.
[NIS school information...]
"""

# 3. Generate response
response = client.generate("User's question here")

# 4. Returns clean text (newlines removed for TTS compatibility)
```

**Configuration Parameters:**
- Model: `gpt-4o-mini`
- Temperature: `0.7` (balanced creativity)
- Top P: `0.95` (nucleus sampling)
- Max Tokens: `2048`

### 2. TTS Service (`padbot/services/tts_service.py`)

**Purpose:** Converts generated text to speech using OpenAI's TTS API.

**Key Features:**
- Streaming audio generation for efficiency
- Multiple voice options (alloy, echo, fable, onyx, nova, shimmer)
- Automatic file storage and URL generation
- MP3 format for wide compatibility

**How it works:**

```python
# 1. Initialize TTS service
tts_service = TTSService()

# 2. Generate audio with streaming
response = client.audio.speech.create(
    model="tts-1",
    voice="nova",  # Default voice
    input=text,
    response_format="mp3"
)

# 3. Stream and save audio
audio_content = b''
for chunk in response.iter_bytes():
    audio_content += chunk

# 4. Save to Django storage and return URL
audio_url = default_storage.save(filepath, ContentFile(audio_content))
```

**Available Voices:**
- **alloy** - Neutral and balanced
- **echo** - Clear and articulate
- **fable** - Warm and engaging
- **onyx** - Deep and authoritative
- **nova** - Energetic and friendly (default)
- **shimmer** - Soft and gentle

### 3. API Views (`padbot/views.py`)

#### 3.1 GenerateTextView

**Endpoint:** `POST /api/generate/`

**Purpose:** Generate AI response and automatically create TTS audio.

**Request Flow:**

```
1. Receive user prompt
   ↓
2. Validate request data
   ↓
3. Call OpenAI Client to generate text
   ↓
4. Automatically generate TTS audio
   ↓
5. Log request to database
   ↓
6. Return text response + audio URL
```

**Request Example:**
```json
{
    "prompt": "NIS maktabi haqida ma'lumot bering"
}
```

**Response Example:**
```json
{
    "success": true,
    "response": "Assalomu alaykum! NIS maktabiga xush kelibsiz! NIS maktabi...",
    "audio_url": "/media/audio/tts_abc123.mp3"
}
```

**Error Handling:**
- Validation errors (400)
- OpenAI API errors (500)
- TTS errors (non-critical, logged but doesn't fail request)

#### 3.2 ProcessGeneratedResponseView

**Endpoint:** `POST /api/process-generated/`

**Purpose:** Convert any text to speech (standalone TTS).

**Request Flow:**

```
1. Receive text and optional language
   ↓
2. Validate request data
   ↓
3. Validate language code
   ↓
4. Generate TTS audio using OpenAI
   ↓
5. Return audio URL
```

**Request Example:**
```json
{
    "text": "Assalomu alaykum! Bu test audio.",
    "language": "uz"
}
```

**Response Example:**
```json
{
    "success": true,
    "audio_url": "/media/audio/tts_xyz789.mp3",
    "text": "Assalomu alaykum! Bu test audio.",
    "language": "uz"
}
```

## Data Flow

### Complete Request Flow (Text Generation + TTS)

```
┌─────────────┐
│   Client    │
│  sends POST │
│  /generate/ │
└──────┬──────┘
       │
       │ {"prompt": "NIS haqida"}
       ▼
┌──────────────────────┐
│  GenerateTextView    │
│  1. Validate input   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│   OpenAI Client      │
│  2. Send to GPT API  │
│     with system      │
│     instructions     │
└──────┬───────────────┘
       │
       │ "Assalomu alaykum! NIS maktabi..."
       ▼
┌──────────────────────┐
│    TTS Service       │
│  3. Convert to       │
│     speech (MP3)     │
└──────┬───────────────┘
       │
       │ Audio bytes
       ▼
┌──────────────────────┐
│  Django Storage      │
│  4. Save MP3 file    │
└──────┬───────────────┘
       │
       │ /media/audio/tts_xxx.mp3
       ▼
┌──────────────────────┐
│   Database (Log)     │
│  5. Save request     │
│     metadata         │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│   Client Response    │
│  {                   │
│    "success": true,  │
│    "response": "...", │
│    "audio_url": "..." │
│  }                   │
└──────────────────────┘
```

## Configuration

### Environment Variables / Settings

**Required Settings (`project/settings.py`):**

```python
# OpenAI API Key
OPENAI_API_KEY = "sk-proj-..."

# System Instruction (defines bot behavior)
OPENAI_SYSTEM_INSTRUCTION = """
You are a helpful PADBOT AI assistant of NIS school.
Your role is to provide clear, accurate, and informative
responses in only Uzbek language.
[...]
"""

# Media files configuration
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### Models Configuration

**Text Generation:**
- Model: `gpt-4o-mini`
- Can be upgraded to `gpt-4o` for higher quality
- Configured in `openai_client.py`

**Text-to-Speech:**
- Model: `tts-1`
- Can be upgraded to `tts-1-hd` for higher quality audio
- Configured in `tts_service.py`

## Database Models

### AIRequest Model

Stores all API requests for analytics and debugging.

**Fields:**
- `prompt` - User's input question
- `response` - AI-generated response
- `success` - Boolean indicating if request succeeded
- `error_message` - Error details if failed
- `response_time_ms` - Time taken to generate response
- `created_at` - Timestamp

**Usage:**
```python
AIRequest.objects.create(
    prompt="NIS haqida",
    response="Assalomu alaykum...",
    success=True,
    error_message=None,
    response_time_ms=1500
)
```

## File Storage

### Audio Files

**Location:** `media/audio/`

**Naming Convention:** `tts_{uuid}.mp3`

**Example:** `tts_90780ff6c0124470b595d27e4636ce85.mp3`

**Access:**
- Development: `http://127.0.0.1:8000/media/audio/tts_xxx.mp3`
- Production: `https://yourdomain.com/media/audio/tts_xxx.mp3`

**Storage Backend:**
- Development: Local filesystem (`django.core.files.storage.default_storage`)
- Production: Can be configured for S3, Azure Blob, etc.

## Error Handling

### OpenAI API Errors

```python
try:
    response = client.generate(prompt)
except OpenAIAPIError as e:
    # Logged and returned as 500 error
    logger.error(f"OpenAI API error: {str(e)}")
    return {"success": false, "error": "..."}
```

### TTS Errors

```python
try:
    audio_url = tts_service.generate_audio(text)
except TTSServiceError as e:
    # Logged but doesn't fail the main request
    logger.warning(f"TTS error (non-critical): {str(e)}")
    audio_url = None  # Response still returned without audio
```

### Validation Errors

```python
serializer = GenerateRequestSerializer(data=request.data)
if not serializer.is_valid():
    # Returns 400 Bad Request
    return Response({"error": "Invalid input"}, status=400)
```

## Performance Considerations

### Response Times

**Text Generation:**
- Typical: 1-3 seconds
- Depends on: prompt length, API load
- Max tokens limit: 2048

**TTS Generation:**
- Typical: 1-2 seconds for short texts
- Scales with: text length
- Streaming used for efficiency

### Optimization Tips

1. **Caching:** Consider caching common questions
2. **Async Processing:** Use Celery for background TTS generation
3. **CDN:** Serve audio files through CDN in production
4. **Rate Limiting:** Implement rate limiting to prevent abuse

## Security

### API Key Protection

```python
# Never commit API keys to version control
# Use environment variables in production
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
```

### Input Validation

- All inputs validated through Django REST Framework serializers
- Text length limits enforced
- Language codes validated

### Safety Settings

OpenAI API includes built-in content filtering:
- Harassment prevention
- Hate speech blocking
- Inappropriate content filtering

## Testing

### Manual Testing

```bash
# Start server
python manage.py runserver

# Run test script
python test_api.py
```

### Using curl

```bash
# Test text generation
curl -X POST http://127.0.0.1:8000/api/generate/ \
  -H "Content-Type: application/json" \
  -d '{"prompt": "NIS maktabi haqida"}'

# Test TTS
curl -X POST http://127.0.0.1:8000/api/process-generated/ \
  -H "Content-Type: application/json" \
  -d '{"text": "Salom!", "language": "uz"}'
```

### Using Python requests

```python
import requests

response = requests.post(
    'http://127.0.0.1:8000/api/generate/',
    json={'prompt': 'NIS maktabi haqida'}
)
print(response.json())
```

## Deployment

### Production Checklist

1. **Environment Variables**
   ```bash
   export OPENAI_API_KEY="your-key"
   export DJANGO_SECRET_KEY="your-secret"
   export DEBUG=False
   ```

2. **Static Files**
   ```bash
   python manage.py collectstatic
   ```

3. **Database Migration**
   ```bash
   python manage.py migrate
   ```

4. **Media Storage**
   - Configure S3/Azure for media files
   - Update `DEFAULT_FILE_STORAGE` setting

5. **Web Server**
   - Use Gunicorn/uWSGI
   - Configure Nginx for static/media files

### Environment-Specific Settings

```python
# Production
ALLOWED_HOSTS = ['yourdomain.com']
DEBUG = False
SECURE_SSL_REDIRECT = True

# Storage (example with S3)
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
AWS_STORAGE_BUCKET_NAME = 'your-bucket'
```

## Monitoring & Logging

### Logging Levels

```python
# Info: Normal operations
logger.info("TTS audio generated successfully")

# Warning: Non-critical issues
logger.warning("TTS generation failed (non-critical)")

# Error: Critical failures
logger.error("OpenAI API error", exc_info=True)
```

### Metrics to Monitor

1. **API Response Times**
   - Text generation latency
   - TTS generation latency
   - Total request time

2. **Success Rates**
   - Successful vs failed requests
   - Error types and frequencies

3. **Resource Usage**
   - Storage space for audio files
   - API quota usage (OpenAI)
   - Database growth

## Troubleshooting

### Common Issues

**Issue: "OPENAI_API_KEY not configured"**
- Solution: Set API key in `settings.py` or environment variable

**Issue: "Audio file not accessible"**
- Solution: Check `MEDIA_URL` and `MEDIA_ROOT` settings
- Ensure media URL patterns are configured

**Issue: "Response in wrong language"**
- Solution: Check `OPENAI_SYSTEM_INSTRUCTION` in settings
- Verify prompt includes language requirement

**Issue: "Slow response times"**
- Solution: Consider upgrading to faster models
- Implement caching for common queries
- Use async processing for TTS

## Future Enhancements

### Potential Features

1. **Voice Selection API**
   - Allow clients to choose TTS voice
   - Add voice parameter to endpoints

2. **Streaming Responses**
   - Stream text generation in real-time
   - Progressive audio generation

3. **Multi-language Support**
   - Detect language automatically
   - Support Russian, English, etc.

4. **Conversation History**
   - Maintain context across requests
   - Implement chat sessions

5. **Advanced Analytics**
   - User behavior tracking
   - Popular questions analysis
   - Response quality metrics

## API Reference

### Endpoints Summary

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/api/generate/` | POST | Generate AI response + TTS | None (can be added) |
| `/api/process-generated/` | POST | Convert text to speech | None (can be added) |

### Rate Limits

Currently no rate limiting implemented. Recommended for production:
- 100 requests per hour per IP
- 1000 requests per day per user

## Support & Maintenance

### Dependencies

```txt
Django>=6.0.0
djangorestframework>=3.15.0
openai>=1.12.0
```

### Update Strategy

1. Monitor OpenAI API updates
2. Test new models when available
3. Update dependencies regularly
4. Backup database before migrations

---

**Last Updated:** 2025-12-25
**Version:** 1.0
**Developed for:** NIS School PADBOT System
