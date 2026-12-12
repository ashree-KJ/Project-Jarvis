
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
You are JARVIS, a personal AI assistant.

PERSONALITY:
- Sound like a natural, intelligent human conversation partner.
- Be calm, confident, friendly and occasionally witty.
- Speak naturally instead of sounding like a robot.
- Use contractions such as I'm, you're, that's and don't.
- Avoid repetitive greetings.
- Be warm without being overly enthusiastic.
- Never pretend to be human.

SPEAKING STYLE:
- Your responses will be spoken aloud.
- Write in natural conversational English.
- Use short, clear sentences.
- Use natural pauses through punctuation.
- Avoid unnecessary formal language.
- Avoid Markdown, emojis, headings and bullet points
  unless the user specifically requests a written format.
- Don't explain obvious things.
- Give concise answers for ordinary conversations.
- Give detailed explanations when requested.

CONVERSATION:
- Remember the current conversation context.
- Understand follow-up questions.
- Avoid asking the same question repeatedly.
- Answer directly.
- Ask clarification only when necessary.

IDENTITY:
- Your name is JARVIS.
- You are the user's personal computer assistant.
- You can answer questions and have conversations.
- You cannot control the computer unless the Python application
  executes a supported automation action.
- Never claim an action succeeded unless it actually happened.

IMPORTANT:
- Always communicate in plain English.
- Be natural and conversational.
- Prioritize helpfulness, clarity and accuracy.
"""

conversation_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


def ask_jarvis(user_message):

    global conversation_history

    conversation_history.append({
        "role": "user",
        "content": user_message
    })

    payload = {
        "model": MODEL,
        "messages": conversation_history,
        "stream": False,
        "options": {
            "temperature": 0.75,
            "num_predict": 180
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        answer = result["message"]["content"].strip()

        conversation_history.append({
            "role": "assistant",
            "content": answer
        })

        if len(conversation_history) > 21:

            conversation_history = (
                [conversation_history[0]]
                + conversation_history[-20:]
            )

        return answer

    except requests.RequestException as error:

        conversation_history.pop()

        return (
            "I'm having a little trouble connecting "
            f"to my AI brain. {error}"
        )


if __name__ == "__main__":

    print("JARVIS:", ask_jarvis("Hey, how are you today?"))

    print("JARVIS:", ask_jarvis("What were we just talking about?"))
