
import webbrowser
from datetime import datetime


def speak(message):
    print(f"\nJARVIS: {message}")


def process_command(command):
    command = command.lower().strip()

    if command in ["hello", "hi", "hey"]:
        speak("Hello! I am JARVIS. How can I help you?")

    elif "time" in command:
        current_time = datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}")

    elif "open youtube" in command:
        speak("Opening YouTube.")
        webbrowser.open("https://www.youtube.com")

    elif "open google" in command:
        speak("Opening Google.")
        webbrowser.open("https://www.google.com")

    elif "open github" in command:
        speak("Opening GitHub.")
        webbrowser.open("https://github.com")

    elif command in ["exit", "quit", "shutdown jarvis"]:
        speak("Goodbye. JARVIS shutting down.")
        return False

    else:
        speak("I don't understand that command yet.")

    return True


def main():
    print("=" * 40)
    print("       JARVIS AI ASSISTANT")
    print("=" * 40)

    speak("Systems initialized.")
    speak("Welcome. I am ready.")

    running = True

    while running:
        command = input("\nYOU: ")
        running = process_command(command)


if __name__ == "__main__":
    main()
