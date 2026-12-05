import requests
import sys
import os

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# API base URL
BASE_URL = "http://127.0.0.1:8000"

def transcribe_audio(audio_file_path):
    """
    Upload and transcribe an audio file using the STT API.

    Args:
        audio_file_path: Path to your audio file (mp3, wav, etc.)
    """
    print("\n" + "="*60)
    print("Testing OpenAI STT (Speech-to-Text)")
    print("="*60)

    # Check if file exists
    if not os.path.exists(audio_file_path):
        print(f"\n✗ Error: File not found at {audio_file_path}")
        return

    # Check file size
    file_size = os.path.getsize(audio_file_path)
    file_size_mb = file_size / (1024 * 1024)

    print(f"\nAudio file: {audio_file_path}")
    print(f"File size: {file_size_mb:.2f} MB")

    if file_size_mb > 25:
        print("\n✗ Error: File size exceeds 25MB limit")
        return

    url = f"{BASE_URL}/api/transcribe/"

    print(f"\nSending request to: {url}")
    print("Please wait, transcribing...")

    try:
        # Open and send the file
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
            error_data = response.json()
            print(f"\n✗ Error: {error_data.get('error', 'Unknown error')}")

    except FileNotFoundError:
        print(f"\n✗ Error: Audio file not found at {audio_file_path}")
    except requests.exceptions.ConnectionError:
        print(f"\n✗ Error: Could not connect to server at {BASE_URL}")
        print("Make sure the Django server is running (python manage.py runserver)")
    except Exception as e:
        print(f"\n✗ Request failed: {str(e)}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("PADBOT STT Testing Script")
    print("="*60)

    # Check if audio file path is provided as argument
    if len(sys.argv) > 1:
        audio_path = sys.argv[1]
    else:
        # Prompt user for file path
        print("\nPlease enter the path to your audio file:")
        print("Example: C:\\Users\\user\\Downloads\\audio.mp3")
        audio_path = input("\nAudio file path: ").strip().strip('"')

    if audio_path:
        transcribe_audio(audio_path)
    else:
        print("\n✗ No audio file path provided")

    print("\n" + "="*60)
    print("Testing Complete!")
    print("="*60 + "\n")
