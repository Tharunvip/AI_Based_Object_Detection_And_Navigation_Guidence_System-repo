import sys
import os
import tempfile

# Get text and language from arguments
# Example: python speak_once.py "text" "te"
text = sys.argv[1] if len(sys.argv) > 1 else "Test voice"
lang = sys.argv[2] if len(sys.argv) > 2 else "en"


def speak_english(message):
    try:
        import pyttsx3
        engine = pyttsx3.init('sapi5')
        engine.setProperty('rate', 200)
        engine.setProperty('volume', 0.9)
        engine.say(message)
        engine.runAndWait()
    except Exception as e:
        print(f"[TTS] pyttsx3 error: {e}", file=sys.stderr)


def speak_multilang(message, language):
    filename = None
    try:
        from gtts import gTTS

        # Create temporary audio file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            filename = fp.name

        tts = gTTS(text=message, lang=language)
        tts.save(filename)

        # Try multiple playback methods for reliability on Windows
        played = False

        # Method 1: playsound
        if not played:
            try:
                from playsound import playsound
                playsound(filename)
                played = True
            except Exception:
                pass

        # Method 2: pygame.mixer
        if not played:
            try:
                import pygame
                pygame.mixer.init()
                pygame.mixer.music.load(filename)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)
                pygame.mixer.quit()
                played = True
            except Exception:
                pass

        # Method 3: Windows Media Player via COM (always available on Windows)
        if not played:
            try:
                os.system(f'start /min /wait wmplayer "{filename}"')
                played = True
            except Exception:
                pass

        if not played:
            print(f"[TTS] Could not play audio file: {filename}", file=sys.stderr)

    except Exception as e:
        print(f"[TTS] gTTS error: {e}", file=sys.stderr)
    finally:
        # Clean up temp file
        if filename and os.path.exists(filename):
            try:
                os.remove(filename)
            except Exception:
                pass


# Use pyttsx3 for English, gTTS for other languages
if lang == "en":
    speak_english(text)
else:
    speak_multilang(text, lang)
