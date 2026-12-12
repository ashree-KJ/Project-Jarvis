
from voice.listen import listen_once
from voice.speak import speak
from core.brain import ask_jarvis
from core.memory import remember, recall, forget
from automation.windows import handle_command
from automation.windows import activate_routine
from core.memory import load_memory


def handle_memory_command(command):
    text = command.lower().strip()

    if text.startswith("remember that "):
        information = command[len("remember that "):]
        return remember(information)

    if text.startswith("remember "):
        information = command[len("remember "):]
        return remember(information)

    if "what do you remember" in text or "show my memory" in text:
        return recall()

    if text.startswith("forget that "):
        information = command[len("forget that "):]
        return forget(information)

    if text.startswith("forget "):
        information = command[len("forget "):]
        return forget(information)

    return None


def start_jarvis():
    print("\n================================")
    print("       JARVIS AI ASSISTANT")
    print("================================")

    memories = load_memory()

    if memories:
         print(f"JARVIS loaded {len(memories)} saved memories.")
    else:
          print("JARVIS has no saved memories yet.")

    speak("JARVIS is online. How can I help you?")

    while True:
        try:
            command = listen_once()

            if not command:
                continue

            command = command.strip()

            if command.lower() in [
                "exit", "quit", "goodbye", "shut down jarvis"
            ]:
                speak("Goodbye. JARVIS shutting down.")
                break

            memory_result = handle_memory_command(command)

            if memory_result is not None:
                speak(memory_result)
                continue

            routine_result = activate_routine(command)

            if routine_result is not None:
                speak(routine_result)
                continue

            action_result = handle_command(command)

            if action_result is not None:
                speak(action_result)
                continue

            print("JARVIS: Thinking...")
            answer = ask_jarvis(command)
            speak(answer)

        except KeyboardInterrupt:
            print("\nJARVIS: Emergency stop activated.")
            break

        except Exception as error:
            print("JARVIS ERROR:", error)
            speak("Sorry, something went wrong.")


if __name__ == "__main__":
    start_jarvis()
