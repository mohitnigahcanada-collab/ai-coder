import tkinter as tk
import threading, multiprocessing, os, time, webbrowser
import speech_recognition as sr
import pyautogui
from gtts import gTTS
from playsound import playsound
from groq import Groq

# --- CONFIGURATION ---
# IMPORTANT: Delete this key from your Groq account after testing!
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)
recognizer = sr.Recognizer()

current_speech_process = None

def speak_and_listen(text):
    global current_speech_process
    tts = gTTS(text=text, lang='en')
    tts.save("response.mp3")
    current_speech_process = multiprocessing.Process(target=playsound, args=("response.mp3",))
    current_speech_process.start()

    while current_speech_process.is_alive():
        if is_user_speaking():
            current_speech_process.terminate()
            break
        time.sleep(0.1)

def is_user_speaking():
    with sr.Microphone() as source:
        audio = recognizer.listen(source, phrase_time_limit=1)
        try:
            text = recognizer.recognize_google(audio)
            return len(text) > 0
        except: return False

class NexusAgent:
    def __init__(self):
        pass

    def run_command(self, command):
        command = command.lower()
        print(f"Processing: {command}")

        # 1. Open App Control
        if "open" in command:
            app = command.replace("open", "").strip()
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(app)
            pyautogui.press('enter')

        # 2. Search Control
        elif "search" in command:
            query = command.replace("search", "").strip()
            pyautogui.hotkey('ctrl', 'l')
            pyautogui.write(query)
            pyautogui.press('enter')

        # 3. General AI Brain
        else:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": command}]
            ).choices[0].message.content

            print(f"Nexus says: {response}")
            speak_and_listen(response)

# --- STARTUP LOGIC ---
if __name__ == "__main__":
    agent = NexusAgent()
    print("Nexus is running... say 'Nexus' to start.")

    while True:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source)
            try:
                text = recognizer.recognize_google(audio).lower()
                if "nexus" in text:
                    print("Listening for command...")
                    command_audio = recognizer.listen(source, phrase_time_limit=5)
                    command = recognizer.recognize_google(command_audio)
                    agent.run_command(command)
            except:
                continue