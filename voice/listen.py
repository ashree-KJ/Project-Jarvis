
import sounddevice as sd
import numpy as np
import time

from faster_whisper import WhisperModel


# ---------------- SETTINGS ----------------

SAMPLE_RATE = 16000
MODEL_SIZE = "small.en"

SILENCE_LIMIT = 1.2
MAX_RECORDING = 15
MIN_RECORDING = 0.5

START_THRESHOLD = 0.012
END_THRESHOLD = 0.008

CHUNK_DURATION = 0.1
CHUNK_SIZE = int(SAMPLE_RATE * CHUNK_DURATION)


print("JARVIS: Initializing microphone...")
print("JARVIS: Loading speech recognition model...")


model = WhisperModel(
    MODEL_SIZE,
    device="cpu",
    compute_type="int8"
)


print("JARVIS: Smart speech recognition ready.")


# ---------------- RECORD SPEECH ----------------

def record_speech():

    audio_chunks = []

    speaking = False
    silence_start = None
    recording_start = None

    print("JARVIS: Waiting for speech...")

    try:

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=CHUNK_SIZE
        ) as microphone:

            while True:

                audio, overflowed = microphone.read(CHUNK_SIZE)

                audio = np.squeeze(audio)

                volume = np.sqrt(
                    np.mean(audio ** 2)
                )

                current_time = time.monotonic()

                # Detect the beginning of speech

                if not speaking:

                    if volume >= START_THRESHOLD:

                        speaking = True
                        recording_start = current_time

                        audio_chunks.append(audio.copy())

                        print("JARVIS: Speech detected.")

                    continue

                # Store audio while speaking

                audio_chunks.append(audio.copy())

                elapsed = current_time - recording_start

                # Detect silence

                if volume < END_THRESHOLD:

                    if silence_start is None:
                        silence_start = current_time

                    silence_duration = (
                        current_time - silence_start
                    )

                    if (
                        silence_duration >= SILENCE_LIMIT
                        and elapsed >= MIN_RECORDING
                    ):
                        break

                else:

                    silence_start = None

                # Prevent endless recording

                if elapsed >= MAX_RECORDING:
                    break

    except Exception as error:

        print("JARVIS MICROPHONE ERROR:", error)
        return None

    if not audio_chunks:
        return None

    audio_data = np.concatenate(audio_chunks)

    if len(audio_data) / SAMPLE_RATE < MIN_RECORDING:
        return None

    return audio_data


# ---------------- SPEECH RECOGNITION ----------------

def listen_once():

    audio = record_speech()

    if audio is None:
        print("JARVIS: No speech detected.")
        return ""

    print("JARVIS: Processing speech...")

    try:

        segments, info = model.transcribe(
            audio,
            language="en",
            beam_size=5,
            temperature=0,
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters={
                "min_silence_duration_ms": 300,
                "speech_pad_ms": 400
            },
            initial_prompt=(
                "JARVIS, a personal computer assistant. "
                "Mobile Legends Bang Bang, MLBB, Valorant, "
                "YouTube, Google Chrome, Windows, laptop."
            )
        )

        recognized_text = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        if recognized_text:

            print("YOU:", recognized_text)

            return recognized_text

        print("JARVIS: I couldn't understand.")

        return ""

    except Exception as error:

        print("JARVIS SPEECH ERROR:", error)

        return ""


# ---------------- TEST ----------------

if __name__ == "__main__":

    print("\nJARVIS SMART VOICE TEST")
    print("Speak naturally. Pause when finished.")
    print("Press CTRL + C to stop.")

    try:

        while True:

            result = listen_once()

            if result:
                print("RECOGNIZED:", result)

    except KeyboardInterrupt:

        print("\nJARVIS: Voice test stopped.")
