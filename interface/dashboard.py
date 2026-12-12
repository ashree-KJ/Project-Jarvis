
import sys
import queue
import threading
import tkinter as tk
from pathlib import Path
from datetime import datetime
import time

import customtkinter as ctk
import psutil
import sounddevice as sd
import numpy as np

from openwakeword.model import Model

# ---------------- PROJECT PATH ----------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from voice.listen import listen_once
from voice.speak import speak, stop_speaking
from core.brain import ask_jarvis
from core.memory import remember, recall, forget
from automation.windows import handle_command, activate_routine


# ---------------- SETTINGS ----------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

SAMPLE_RATE = 16000
CHUNK_SIZE = 1280
WAKE_THRESHOLD = 0.5


# ---------------- DASHBOARD ----------------

class JarvisDashboard:

    def __init__(self):

        self.root = ctk.CTk()
        self.root.title("JARVIS AI ASSISTANT")
        self.root.geometry("1200x750")
        self.root.minsize(900, 600)

        self.events = queue.Queue()

        self.voice_active = threading.Event()
        self.voice_thread = None

        self.command_lock = threading.Lock()

        self.build_ui()

        self.root.after(100, self.process_events)
        self.root.after(1000, self.start_voice)

        self.update_clock()
        self.update_system_stats()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_dashboard
        )

    # ---------------- USER INTERFACE ----------------

    def build_ui(self):

        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # SIDEBAR

        self.sidebar = ctk.CTkFrame(
            self.root,
            width=210,
            corner_radius=0
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="J.A.R.V.I.S",
            font=("Arial", 27, "bold"),
            text_color="#35A7FF"
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="PERSONAL AI SYSTEM",
            font=("Arial", 10),
            text_color="gray"
        ).pack(pady=(0, 40))

        ctk.CTkLabel(
            self.sidebar,
            text="● SYSTEM ONLINE",
            text_color="#00D68F",
            font=("Arial", 12, "bold")
        ).pack(pady=10)

        ctk.CTkLabel(
            self.sidebar,
            text="SYSTEM STATUS",
            text_color="gray",
            font=("Arial", 11, "bold")
        ).pack(pady=(40, 10))

        self.mic_label = ctk.CTkLabel(
            self.sidebar,
            text="MICROPHONE: STARTING",
            font=("Arial", 11),
            text_color="#35A7FF"
        )

        self.mic_label.pack(pady=10)

        self.voice_button = ctk.CTkButton(
            self.sidebar,
            text="STOP LISTENING",
            command=self.stop_voice,
            height=38
        )

        self.voice_button.pack(
            padx=20,
            pady=10,
            fill="x"
        )

        # STOP SPEAKING BUTTON

        self.stop_speech_button = ctk.CTkButton(
            self.sidebar,
            text="STOP SPEAKING",
            command=stop_speaking,
            height=38,
            fg_color="#A83232",
            hover_color="#C03939"
        )

        self.stop_speech_button.pack(
            padx=20,
            pady=8,
            fill="x"
        )

        ctk.CTkLabel(
            self.sidebar,
            text="CONTROLS",
            text_color="gray",
            font=("Arial", 11, "bold")
        ).pack(pady=(30, 10))

        ctk.CTkButton(
            self.sidebar,
            text="Clear Chat",
            command=self.clear_chat,
            fg_color="#343B48",
            hover_color="#454F60"
        ).pack(
            padx=20,
            pady=8,
            fill="x"
        )

        ctk.CTkButton(
            self.sidebar,
            text="Exit JARVIS",
            command=self.close_dashboard,
            fg_color="#A83232",
            hover_color="#C03939"
        ).pack(
            padx=20,
            pady=8,
            fill="x"
        )

        # MAIN AREA

        self.main_area = ctk.CTkFrame(
            self.root,
            corner_radius=0,
            fg_color="transparent"
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=20,
            pady=20
        )

        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(1, weight=1)

        # HEADER

        header = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 15)
        )

        ctk.CTkLabel(
            header,
            text="JARVIS CONTROL CENTER",
            font=("Arial", 23, "bold")
        ).pack(side="left")

        self.clock_label = ctk.CTkLabel(
            header,
            text="",
            font=("Arial", 13),
            text_color="gray"
        )

        self.clock_label.pack(side="right")

        # CHAT

        self.chat_frame = ctk.CTkFrame(
            self.main_area,
            corner_radius=12
        )

        self.chat_frame.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.chat_frame.grid_columnconfigure(0, weight=1)
        self.chat_frame.grid_rowconfigure(0, weight=1)

        self.chat_box = ctk.CTkTextbox(
            self.chat_frame,
            font=("Arial", 14),
            wrap="word",
            corner_radius=10
        )

        self.chat_box.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=12,
            pady=12
        )

        self.chat_box.configure(state="disabled")

        # TEXT INPUT

        input_frame = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent"
        )

        input_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(15, 0)
        )

        input_frame.grid_columnconfigure(0, weight=1)

        self.message_input = ctk.CTkEntry(
            input_frame,
            placeholder_text="Type a message to JARVIS...",
            height=45,
            font=("Arial", 14)
        )

        self.message_input.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10)
        )

        self.message_input.bind(
            "<Return>",
            self.send_message
        )

        self.send_button = ctk.CTkButton(
            input_frame,
            text="SEND",
            width=100,
            height=45,
            command=self.send_message
        )

        self.send_button.grid(
            row=0,
            column=1
        )

        # SYSTEM MONITOR

        self.system_frame = ctk.CTkFrame(
            self.main_area,
            corner_radius=10
        )

        self.system_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(15, 0)
        )

        self.system_frame.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        ctk.CTkLabel(
            self.system_frame,
            text="SYSTEM MONITOR",
            font=("Arial", 12, "bold"),
            text_color="gray"
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            padx=15,
            pady=(12, 5),
            sticky="w"
        )

        self.cpu_label = ctk.CTkLabel(
            self.system_frame,
            text="CPU: --%",
            font=("Arial", 13)
        )

        self.cpu_label.grid(
            row=1,
            column=0,
            padx=15,
            pady=10,
            sticky="w"
        )

        self.ram_label = ctk.CTkLabel(
            self.system_frame,
            text="RAM: --%",
            font=("Arial", 13)
        )

        self.ram_label.grid(
            row=1,
            column=1,
            padx=15,
            pady=10,
            sticky="w"
        )

        self.add_message(
            "JARVIS",
            "Hello. JARVIS is online. Say Hey JARVIS or type a message."
        )

    # ---------------- CHAT ----------------

    def add_message(self, sender, message):

        self.chat_box.configure(state="normal")

        self.chat_box.insert(
            "end",
            f"\n{sender}\n{message}\n"
            + "─" * 55
            + "\n"
        )

        self.chat_box.see("end")

        self.chat_box.configure(state="disabled")

    def clear_chat(self):

        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")

        self.add_message(
            "JARVIS",
            "Chat cleared. How can I help?"
        )

    # ---------------- TEXT INPUT ----------------

    def send_message(self, event=None):

        message = self.message_input.get().strip()

        if not message:
            return

        self.message_input.delete(0, "end")

        self.add_message("YOU", message)

        threading.Thread(
            target=self.process_command,
            args=(message,),
            daemon=True
        ).start()

    # ---------------- COMMAND PROCESSING ----------------

    def process_command(self, command):

        with self.command_lock:

            lower = command.lower().strip()

            try:

                if lower.startswith("remember that "):

                    result = remember(
                        command[len("remember that "):]
                    )

                elif lower.startswith("remember "):

                    result = remember(
                        command[len("remember "):]
                    )

                elif (
                    "what do you remember" in lower
                    or "show my memory" in lower
                ):

                    result = recall()

                elif lower.startswith("forget that "):

                    result = forget(
                        command[len("forget that "):]
                    )

                elif lower.startswith("forget "):

                    result = forget(
                        command[len("forget "):]
                    )

                else:

                    result = activate_routine(command)

                    if result is None:
                        result = handle_command(command)

                    if result is None:
                        result = ask_jarvis(command)

                self.events.put((
                    "message",
                    "JARVIS",
                    result
                ))

                speak(result)

            except Exception as error:

                self.events.put((
                    "message",
                    "ERROR",
                    str(error)
                ))

    # ---------------- VOICE START ----------------

    def start_voice(self):

        if self.voice_thread and self.voice_thread.is_alive():
            return

        self.voice_active.set()

        self.voice_thread = threading.Thread(
            target=self.voice_loop,
            daemon=True
        )

        self.voice_thread.start()

        self.voice_button.configure(
            text="STOP LISTENING"
        )

        self.events.put((
            "mic",
            "MICROPHONE: STARTING"
        ))

    # ---------------- VOICE STOP ----------------

    def stop_voice(self):

        self.voice_active.clear()

        self.voice_button.configure(
            text="START LISTENING"
        )

        self.events.put((
            "mic",
            "MICROPHONE: STOPPING"
        ))

    # ---------------- WAKE WORD ----------------

    def voice_loop(self):

        try:

            self.events.put((
                "message",
                "SYSTEM",
                "Loading wake-word model..."
            ))

            model = Model(
                wakeword_models=["hey_jarvis"],
                inference_framework="onnx"
            )

            self.events.put((
                "message",
                "SYSTEM",
                "Wake-word model loaded. Say Hey JARVIS."
            ))

            while self.voice_active.is_set():

                detected = False

                try:

                    with sd.InputStream(
                        samplerate=SAMPLE_RATE,
                        channels=1,
                        dtype="int16",
                        blocksize=CHUNK_SIZE
                    ) as microphone:

                        while self.voice_active.is_set():

                            audio, overflowed = microphone.read(
                                CHUNK_SIZE
                            )

                            audio = np.squeeze(audio)

                            predictions = model.predict(audio)

                            if any(
                                score >= 0.5
                                for score in predictions.values()
                            ):

                                detected = True
                                model.reset()
                                break

                except Exception as error:

                    self.events.put((
                        "message",
                        "ERROR",
                        f"Microphone error: {error}"
                    ))

                    break

                if not self.voice_active.is_set():
                    break

                if detected:

                    self.events.put((
                        "mic",
                        "MICROPHONE: COMMAND MODE"
                    ))

                    speak("Yes?")

                    if not self.voice_active.is_set():
                        break

                    command = listen_once()

                    if not self.voice_active.is_set():
                        break

                    if command:

                        self.events.put((
                            "message",
                            "YOU",
                            command
                        ))

                        self.process_command(command)

                    else:

                        self.events.put((
                            "message",
                            "SYSTEM",
                            "I didn't catch that. Try again."
                        ))

                    model.reset()

                    time.sleep(0.3)

                    if self.voice_active.is_set():

                        self.events.put((
                            "mic",
                            "MICROPHONE: WAKE WORD ACTIVE"
                        ))

        except Exception as error:

            self.events.put((
                "message",
                "ERROR",
                str(error)
            ))

        finally:

            self.voice_active.clear()

            self.events.put((
                "voice_stopped",
            ))

    # ---------------- EVENT HANDLING ----------------

    def process_events(self):

        try:

            while True:

                event = self.events.get_nowait()

                if event[0] == "message":

                    _, sender, message = event

                    self.add_message(
                        sender,
                        message
                    )

                elif event[0] == "mic":

                    _, status = event

                    self.mic_label.configure(
                        text=status
                    )

                elif event[0] == "voice_stopped":

                    self.voice_button.configure(
                        text="START LISTENING"
                    )

                    self.mic_label.configure(
                        text="MICROPHONE: STANDBY"
                    )

        except queue.Empty:
            pass

        if self.root.winfo_exists():

            self.root.after(
                100,
                self.process_events
            )

    # ---------------- SYSTEM MONITOR ----------------

    def update_system_stats(self):

        cpu = psutil.cpu_percent(interval=None)

        ram = psutil.virtual_memory().percent

        self.cpu_label.configure(
            text=f"CPU: {cpu}%"
        )

        self.ram_label.configure(
            text=f"RAM: {ram}%"
        )

        self.root.after(
            2000,
            self.update_system_stats
        )

    # ---------------- CLOCK ----------------

    def update_clock(self):

        now = datetime.now().strftime(
            "%d %b %Y | %I:%M:%S %p"
        )

        self.clock_label.configure(
            text=now
        )

        self.root.after(
            1000,
            self.update_clock
        )

    # ---------------- EXIT ----------------

    def close_dashboard(self):

        self.voice_active.clear()

        stop_speaking()

        self.root.destroy()

    # ---------------- RUN ----------------

    def run(self):

        self.root.mainloop()


# ---------------- MAIN ----------------

if __name__ == "__main__":

    app = JarvisDashboard()
    app.run()
