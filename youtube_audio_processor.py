import yt_dlp
import whisper
from deep_translator import GoogleTranslator
from elevenlabs import ElevenLabs, save

# Function to download audio from YouTube
def download_audio(youtube_url, output_file="audio.mp3"):
    options = {
        "format": "bestaudio/best",
        "outtmpl": "output.%(ext)s",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([youtube_url])
    print(f"Audio downloaded and saved as {output_file}")

# Function to transcribe audio using Whisper
def transcribe_audio(audio_file, model_type="base"):
    model = whisper.load_model(model_type)
    result = model.transcribe(audio_file)
    print("Transcription completed.")
    return result["text"]

# Function to split text into smaller chunks
def split_text(text, max_length=5000):
    """Split text into chunks to handle length limits."""
    return [text[i:i + max_length] for i in range(0, len(text), max_length)]

# Function to translate text
def translate_text(text, target_language="es"):
    try:
        parts = split_text(text, max_length=5000)  # Split into smaller chunks
        translated = ""
        for part in parts:
            translated += GoogleTranslator(source="auto", target=target_language).translate(part) + " "
        print("Translation completed.")
        return translated.strip()
    except Exception as e:
        print(f"Translation failed: {e}")
        return "Translation not available."

# Function to convert text to audio using ElevenLabs
def text_to_audio(text, output_file="translated_audio.mp3", voice="Rachel", api_key=""):
    try:
        # Initialize ElevenLabs client
        client = ElevenLabs(api_key=api_key)
        
        # Split text into chunks for audio generation
        chunks = split_text(text, max_length=1000)  # Split into smaller chunks for audio
        for i, chunk in enumerate(chunks, start=1):
            chunk_file = f"{output_file.split('.')[0]}_part{i}.mp3"
            audio = client.generate(
                text=chunk,
                voice=voice,
                model="eleven_multilingual_v2"
            )
            save(audio, chunk_file)
            print(f"Chunk {i} audio generated and saved as {chunk_file}")
    except Exception as e:
        print(f"Failed to generate audio: {e}")

# Main function
def main():
    youtube_url = input("Enter the YouTube URL: ")
    print("\nStep 1: Downloading audio from YouTube...")
    audio_file = "output.mp3"
    download_audio(youtube_url, audio_file)

    print("\nStep 2: Transcribing audio...")
    transcription = transcribe_audio(audio_file)
    print("Transcription:\n", transcription)

    target_language = input("Enter the target language code (e.g., 'es' for Spanish, 'hi' for Hindi): ")
    print("\nStep 3: Translating transcription...")
    translation = translate_text(transcription, target_language)
    print("Translation:\n", translation)

    print("\nStep 4: Converting translation to audio...")
    api_key = input("Enter your ElevenLabs API key: ")
    text_to_audio(translation, "translated_audio.mp3", voice="Rachel", api_key=api_key)

    print("\nProcess completed successfully!")

if __name__ == "__main__":
    main()
