
import sounddevice as sd
import numpy as np
import time

from openwakeword.model import Model
from voice.listen import listen_once
from voice.speak import speak
from core.brain import ask_jarvis
from core.memory import remember, recall, forget
from automation.windows import handle_command, activate_routine

SAMPLE_RATE = 16000
CHUNK_SIZE = 1280
THRESHOLD = 0.5

print("JARVIS: Loading wake-word model...")

model = Model(
    wakeword_models=["hey_jarvis"],
    inference_framework="onnx"
)

def process_command(command):
    command = command.strip()

    if not command:
        speak("I didn't catch that. Please try again.")
        return

    lower = command.lower()

    if lower in ["exit", "quit", "goodbye", "shut down jarvis"]:
        speak("Goodbye. JARVIS shutting down.")
        raise SystemExit

    if lower.startswith("remember that "):
        speak(remember(command[len("remember that "):]))
        return

    if lower.startswith("remember "):
        speak(remember(command[len("remember "):]))
        return

    if "what do you remember" in lower or "show my memory" in lower:
        speak(recall())
        return

    if lower.startswith("forget that "):
        speak(forget(command[len("forget that "):]))
        return

    if lower.startswith("forget "):
        speak(forget(command[len("forget "):]))
        return

    result = activate_routine(command)

    if result is None:
        result = handle_command(command)

    if result is None:
        result = ask_jarvis(command)

    speak(result)


def start_jarvis():
    print("JARVIS: Wake-word system ready.")
    speak("JARVIS is online. Say Hey JARVIS when you need me.")

    try:
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16",
            blocksize=CHUNK_SIZE
        ) as microphone:

            while True:
                audio, overflowed = microphone.read(CHUNK_SIZE)
                audio = np.squeeze(audio)

                predictions = model.predict(audio)

                if any(score >= THRESHOLD for score in predictions.values()):
                    print("JARVIS: Wake word detected!")
                    speak("Yes?")

                    time.sleep(0.3)

                    command = listen_once()
                    print("YOU:", command)

                    process_command(command)

                    model.reset()

                    print("JARVIS: Waiting for wake word...")

    except KeyboardInterrupt:
        print("\nJARVIS: Emergency stop activated.")
        speak("JARVIS shutting down.")

if __name__ == "__main__":
    start_jarvis()
