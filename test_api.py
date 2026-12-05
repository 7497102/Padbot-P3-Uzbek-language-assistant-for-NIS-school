import requests
import json
import sys

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# API base URL
BASE_URL = "http://127.0.0.1:8000"

def test_text_generation():
    """Test the text generation endpoint with OpenAI"""
    print("\n" + "="*60)
    print("Testing Text Generation with OpenAI")
    print("="*60)

    url = f"{BASE_URL}/api/generate/"

    # Test prompt in Uzbek
    payload = {
        "prompt": "NIS maktabi haqida ma'lumot bering"
    }

    print(f"\nSending request to: {url}")
    print(f"Prompt: {payload['prompt']}")

    try:
        response = requests.post(url, json=payload)
        print(f"\nStatus Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("\n✓ Success!")
            print(f"\nGenerated Response:")
            print("-" * 60)
            print(data.get('response', ''))
            print("-" * 60)

            if data.get('audio_url'):
                print(f"\n✓ Audio URL: {data['audio_url']}")
                print("You can access this audio file in your browser!")
            else:
                print("\n✗ No audio URL generated (TTS might have failed)")
        else:
            print(f"\n✗ Error: {response.text}")

    except Exception as e:
        print(f"\n✗ Request failed: {str(e)}")


def test_tts_only():
    """Test the TTS endpoint with OpenAI TTS"""
    print("\n" + "="*60)
    print("Testing OpenAI TTS (Text-to-Speech)")
    print("="*60)

    url = f"{BASE_URL}/api/process-generated/"

    # Test text in Uzbek
    payload = {
        "text": "Assalomu alaykum! Bu OpenAI TTS orqali yaratilgan audio.",
        "language": "uz"
    }

    print(f"\nSending request to: {url}")
    print(f"Text: {payload['text']}")
    print(f"Language: {payload['language']}")

    try:
        response = requests.post(url, json=payload)
        print(f"\nStatus Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("\n✓ Success!")
            print(f"\n✓ Audio URL: {data['audio_url']}")
            print(f"✓ Language: {data['language']}")
            print(f"✓ Text processed: {data['text'][:50]}...")
            print("\nYou can access this audio file in your browser!")
        else:
            print(f"\n✗ Error: {response.text}")

    except Exception as e:
        print(f"\n✗ Request failed: {str(e)}")


def test_different_voice():
    """Test OpenAI TTS with a different voice"""
    print("\n" + "="*60)
    print("Testing OpenAI TTS with Different Voice")
    print("="*60)

    # Note: The current endpoint doesn't support voice parameter yet
    # This is just to show how it could work
    print("\nNote: To test different voices, you would need to:")
    print("1. Update the serializer to accept 'voice' parameter")
    print("2. Pass the voice parameter to tts_service.generate_audio()")
    print("\nAvailable voices: alloy, echo, fable, onyx, nova, shimmer")


def test_stt():
    """Test the STT (Speech-to-Text) endpoint with OpenAI"""
    print("\n" + "="*60)
    print("Testing OpenAI STT (Speech-to-Text)")
    print("="*60)

    url = f"{BASE_URL}/api/transcribe/"

    # Note: You need to provide a valid audio file path
    audio_file_path = "path/to/your/audio.mp3"

    print(f"\nSending request to: {url}")
    print(f"Audio file: {audio_file_path}")
    print("\nNote: Please provide a valid audio file path to test this endpoint")
    print("Supported formats: mp3, mp4, mpeg, mpga, m4a, wav, webm")
    print("Max file size: 25MB")

    # Uncomment the following code when you have a valid audio file:
    """
    try:
        with open(audio_file_path, 'rb') as audio_file:
            files = {'audio_file': audio_file}
            response = requests.post(url, files=files)

            print(f"\nStatus Code: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                print("\n✓ Success!")
                print(f"\nTranscribed Text:")
                print("-" * 60)
                print(data.get('text', ''))
                print("-" * 60)
            else:
                print(f"\n✗ Error: {response.text}")

    except FileNotFoundError:
        print(f"\n✗ Error: Audio file not found at {audio_file_path}")
    except Exception as e:
        print(f"\n✗ Request failed: {str(e)}")
    """


if __name__ == "__main__":
    print("\n" + "="*60)
    print("PADBOT OpenAI API Testing")
    print("="*60)
    print("\nMake sure the Django server is running on http://127.0.0.1:8000")

    # Test 1: Text Generation with Auto TTS
    test_text_generation()

    # Test 2: TTS Only
    test_tts_only()

    # Test 3: Different Voices Info
    test_different_voice()

    # Test 4: STT (Speech-to-Text)
    test_stt()

    print("\n" + "="*60)
    print("Testing Complete!")
    print("="*60 + "\n")
