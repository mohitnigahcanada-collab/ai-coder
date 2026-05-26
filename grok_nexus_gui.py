import os
import time
import threading
import tkinter as tk
from tkinter import messagebox
import speech_recognition as sr
import pyautogui
from groq import Groq
from duckduckgo_search import DDGS
from elevenlabs import play
from elevenlabs.client import ElevenLabs
import random
import math

# --- CONFIGURATION ---
# API keys are retrieved from environment variables for security
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")

# Groq Model for low latency
GROQ_MODEL = "llama-3.1-8b-instant"

# Wake word
WAKE_WORD = "nexus"

# Initialize Clients
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
el_client = ElevenLabs(api_key=ELEVENLABS_API_KEY) if ELEVENLABS_API_KEY else None

class VioletFirewall(tk.Canvas):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(bg='black', highlightthickness=0)
        self.particles = []
        self.width = kwargs.get('width', 400)
        self.height = kwargs.get('height', 400)
        self.create_particles()
        self.animate()

    def create_particles(self):
        for _ in range(50):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            size = random.randint(2, 5)
            speed = random.uniform(0.5, 2.0)
            color = random.choice(['#8A2BE2', '#9400D3', '#9932CC', '#BA55D3'])
            p = self.create_oval(x, y, x+size, y+size, fill=color, outline='')
            self.particles.append({'id': p, 'x': x, 'y': y, 'speed': speed, 'size': size})

    def animate(self):
        self.delete("line")
        for p in self.particles:
            p['y'] -= p['speed']
            if p['y'] < -10:
                p['y'] = self.height + 10
                p['x'] = random.randint(0, self.width)
            self.coords(p['id'], p['x'], p['y'], p['x']+p['size'], p['y']+p['size'])

            # Draw some random connections for the "firewall" look
            if random.random() > 0.95:
                target = random.choice(self.particles)
                self.create_line(p['x'], p['y'], target['x'], target['y'], fill='#4B0082', tags="line", alpha=0.3)

        self.after(30, self.animate)

class NexusApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Nexus AI - Grok Powered")
        self.root.geometry("400x500")
        self.root.configure(bg='black')

        self.label = tk.Label(root, text="NEXUS ONLINE", fg="#BA55D3", bg="black", font=("Helvetica", 16, "bold"))
        self.label.pack(pady=10)

        self.firewall = VioletFirewall(root, width=400, height=300)
        self.firewall.pack()

        self.status_var = tk.StringVar(value="Waiting for 'Nexus'...")
        self.status_label = tk.Label(root, textvariable=self.status_var, fg="white", bg="black", font=("Helvetica", 10))
        self.status_label.pack(pady=20)

        self.recognizer = sr.Recognizer()
        self.is_listening = True

        # Start background listening thread
        self.listen_thread = threading.Thread(target=self.continuous_listen, daemon=True)
        self.listen_thread.start()

    def speak(self, text):
        print(f"Nexus: {text}")
        try:
            audio = el_client.generate(
                text=text,
                voice="Rachel", # You can change the voice here
                model="eleven_monolingual_v1"
            )
            play(audio)
        except Exception as e:
            print(f"ElevenLabs Error (likely missing key): {e}")
            # Fallback to a simple print if ElevenLabs is not configured
            pass

    def perform_research(self, query):
        self.status_var.set(f"Researching: {query}...")
        self.root.update()

        compiled_results = []
        try:
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=5)
                for r in results:
                    compiled_results.append(f"Title: {r['title']}\nSnippet: {r['body']}\n")
            search_data = "\n".join(compiled_results)
        except Exception as e:
            search_data = f"Search failed: {e}"

        try:
            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": f"You are Nexus, a high-performance research assistant. Synthesize the following data into a concise, human-like response (max 3 sentences). Search Data: {search_data}"
                    },
                    {"role": "user", "content": query}
                ],
                model=GROQ_MODEL,
            )
            response = chat_completion.choices[0].message.content
            self.speak(response)
        except Exception as e:
            self.speak(f"I encountered an error with my Groq brain: {e}")

        self.status_var.set("Waiting for 'Nexus'...")

    def handle_local_command(self, command):
        command = command.lower()
        self.status_var.set(f"Executing: {command}")

        if "open" in command:
            app = command.replace("open", "").strip()
            self.speak(f"Opening {app}")
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(app)
            pyautogui.press('enter')

        elif "close" in command:
            self.speak("Closing active window")
            pyautogui.hotkey('alt', 'f4')

        elif "minimize" in command:
            self.speak("Minimizing window")
            pyautogui.hotkey('win', 'd') # Or 'win', 'down'

        elif "maximize" in command:
            self.speak("Maximizing window")
            pyautogui.hotkey('win', 'up')

        elif "type" in command:
            text_to_type = command.split("type")[-1].replace("in the search bar", "").replace("this", "").strip()
            self.speak(f"Typing: {text_to_type}")
            # Assuming we want to type where the focus is, or common search bar hotkeys
            if "search bar" in command:
                pyautogui.hotkey('ctrl', 'l') # Common for browser address/search bar
                time.sleep(0.2)
            pyautogui.write(text_to_type)
            pyautogui.press('enter')

        self.status_var.set("Waiting for 'Nexus'...")

    def process_command(self, text):
        print(f"Heard: {text}")
        # Explicit check for keywords to route the command
        if "research" in text:
            # "research" triggers the AI + DDG workflow
            query = text.split("research")[-1].strip()
            if query:
                self.perform_research(query)
            else:
                self.speak("What would you like me to research?")
        elif any(keyword in text for keyword in ["open", "close", "minimize", "maximize", "type"]):
            # Local control keywords
            self.handle_local_command(text)
        else:
            # General talk using Groq if no specific keyword was found
            try:
                chat_completion = groq_client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": "You are Nexus, a helpful and friendly AI assistant. Keep it brief."},
                        {"role": "user", "content": text}
                    ],
                    model=GROQ_MODEL,
                )
                response = chat_completion.choices[0].message.content
                self.speak(response)
            except:
                pass

    def continuous_listen(self):
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            while self.is_listening:
                try:
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                    text = self.recognizer.recognize_google(audio).lower()

                    if WAKE_WORD in text:
                        # Extract the part after the wake word if any
                        command = text.split(WAKE_WORD)[-1].strip()
                        if command:
                            self.process_command(command)
                        else:
                            self.status_var.set("Yes? Listening...")
                            # Maybe listen for a follow up?
                            # For simplicity in this demo, we assume the command follows the wake word or is in the same phrase
                except sr.WaitTimeoutError:
                    continue
                except Exception as e:
                    print(f"Listening error: {e}")
                    continue

if __name__ == "__main__":
    root = tk.Tk()
    app = NexusApp(root)
    root.mainloop()
