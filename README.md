# 🤖 Project JARVIS

**A Personal AI Voice Assistant for Windows**

Project JARVIS is a Python-based personal AI assistant designed to interact through voice, answer questions, remember information, and perform selected Windows automation tasks.

## ✨ Features

- 🎤 **Voice Recognition** – Recognizes spoken commands using Faster-Whisper.
- 🔊 **Voice Responses** – Responds using Microsoft Edge neural text-to-speech.
- 🧠 **AI Conversations** – Uses Ollama with the Qwen 2.5 3B model.
- 💾 **Memory System** – Remember, recall, and forget saved information.
- 🖥️ **Windows Automation** – Open applications such as Notepad, Calculator, Chrome, and VS Code.
- 🌐 **Web Access** – Open websites and search Google or YouTube.
- 🔉 **System Controls** – Adjust or mute system volume.
- ⚡ **Custom Routines** – Includes study, gaming, night, and focus modes.

## 🛠️ Technologies Used

- Python
- Ollama
- Qwen 2.5 3B
- Faster-Whisper
- NumPy
- SoundDevice
- Edge-TTS
- Pygame
- PyAutoGUI

## 📁 Project Structure

```text
Project-Jarvis/
│
├── automation/
│   └── windows.py
│
├── core/
│   ├── brain.py
│   └── memory.py
│
├── interface/
│
├── voice/
│   ├── listen.py
│   └── speak.py
│
├── main.py
├── config.py
├── .gitignore
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/ashree-KJ/Project-Jarvis.git
```

### 2. Enter the project folder

```bash
cd Project-Jarvis
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate
```

### 4. Install dependencies

```bash
pip install requests sounddevice numpy faster-whisper edge-tts pygame pyautogui
```

### 5. Set up Ollama

Install Ollama, then download the model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running locally.

### 6. Run JARVIS

```bash
python main.py
```

## 🎙️ Example Commands

Try speaking commands such as:

- "Open Notepad."
- "Open Chrome."
- "Search Google for Python tutorials."
- "Search YouTube for gaming videos."
- "Increase volume."
- "Remember that my favorite programming language is Python."
- "What do you remember?"
- "Forget that my favorite programming language is Python."
- "Activate study mode."
- "Goodbye."

## 🔒 Privacy & Security

- Keep API keys, passwords, and private credentials out of GitHub.
- Do not upload private `.env` files.
- The memory system stores saved information in `jarvis_memory.json`. Avoid publishing personal information in that file.
- Review permissions before allowing applications to perform computer actions.

## 🚀 Future Improvements

- Improved graphical user interface.
- More Windows automation features.
- Better conversation memory.
- Custom wake-word detection.
- Additional voice and language options.

## 👨‍💻 Author

**Project JARVIS**

Created as a personal AI assistant project.

## 📜 License

Choose a license before allowing others to reuse or distribute this project.
