
import edge_tts
import pygame
import threading
import tempfile
import os
import time

# ---------------- VOICE SETTINGS ----------------

VOICE = "en-IN-PrabhatNeural"

RATE = "+0%"
VOLUME = "+0%"
PITCH = "+0Hz"

POLL_INTERVAL = 0.05

# ---------------- SYSTEM ----------------

speech_lock = threading.Lock()
stop_event = threading.Event()

pygame.mixer.init()


# ---------------- SPEAK ----------------

def speak(text):

    if not text or not text.strip():
        return

    with speech_lock:

        stop_event.clear()

        audio_path = None

        try:

            print("JARVIS:", text)

            # Create a temporary MP3 file
            with tempfile.NamedTemporaryFile(
                suffix=".mp3",
                delete=False
            ) as temp_file:

                audio_path = temp_file.name

            # Generate Microsoft neural speech
            communicate = edge_tts.Communicate(
                text=text,
                voice=VOICE,
                rate=RATE,
                volume=VOLUME,
                pitch=PITCH
            )

            communicate.save_sync(audio_path)

            # If interrupted during generation, don't start playback
            if stop_event.is_set():
                return

            # Stop any previous playback
            pygame.mixer.music.stop()

            # Load and play generated speech
            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.play()

            # Wait until speech finishes or is interrupted
            while pygame.mixer.music.get_busy():

                if stop_event.is_set():
                    pygame.mixer.music.stop()
                    break

                time.sleep(POLL_INTERVAL)

        except Exception as error:

            print("JARVIS VOICE ERROR:", error)

        finally:

            try:
                pygame.mixer.music.stop()
            except Exception:
                pass

            if audio_path and os.path.exists(audio_path):

                try:
                    os.remove(audio_path)
                except OSError:
                    pass


# ---------------- STOP SPEAKING ----------------

def stop_speaking():

    stop_event.set()

    try:

        pygame.mixer.music.stop()

        print("JARVIS: Speech interrupted.")

    except Exception as error:

        print("JARVIS STOP ERROR:", error)


# ---------------- TEST ----------------

if __name__ == "__main__":

    speak(
        "Hello. It's good to hear from you. "
        "I'm JARVIS, your personal AI assistant. "
        "I'm ready to help you with whatever you need."
    )
