import os
import queue
import sys
import sounddevice as sd
import soundfile as sf
import numpy as np
import speech_recognition as sr
import pyttsx3
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- ADJUSTED HIGH-SPEED CONFIGURATION ---
SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 200        # Made it more sensitive to catch quiet voices
INSTANT_SILENCE_DURATION = 0.7  # Perfectly balanced quick cutoff

engine = pyttsx3.init()
engine.setProperty('rate', 180)

def speak(text):
    """Makes the computer talk out loud."""
    clean_text = text.replace("```python", "").replace("```", "")
    engine.say(clean_text)
    engine.runAndWait()

def listen_instant_cutoff():
    recognizer = sr.Recognizer()
    q = queue.Queue()

    def audio_callback(indata, frames, time, status):
        if status:
            print(status, file=sys.stderr)
        q.put(indata.copy())

    print("\n🎙️ Microphone Listening... Speak clearly now:")

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='int16', callback=audio_callback):
        audio_data = []
        speaking = False
        silence_counter = 0

        max_silence_chunks = int(INSTANT_SILENCE_DURATION * (SAMPLE_RATE / 1024))

        while True:
            try:
                data = q.get(timeout=0.5)
                audio_data.append(data)

                volume_norm = np.linalg.norm(data)

                # Check if you are speaking
                if volume_norm > SILENCE_THRESHOLD:
                    if not speaking:
                        print("🗣️ Hearing your voice...")
                    speaking = True
                    silence_counter = 0
                else:
                    if speaking:
                        silence_counter += 1
                        if silence_counter > max_silence_chunks:
                            print("🤫 Processing immediately...")
                            break
            except queue.Empty:
                if speaking:
                    break
                continue

    recording = np.concatenate(audio_data, axis=0)
    temp_filename = "fast_voice.wav"
    sf.write(temp_filename, recording, SAMPLE_RATE)

    with sr.AudioFile(temp_filename) as source:
        audio = recognizer.record(source)

    if os.path.exists(temp_filename):
        os.remove(temp_filename)

    try:
        user_text = recognizer.recognize_google(audio)
        print(f"🗣️ You said: {user_text}")
        return user_text
    except:
        print("❌ Could not convert speech to text.")
        return None

def ask_brain(question):
    llm = ChatOllama(model="llama3", temperature=0.5)
    system_prompt = (
        "You are a fast voice companion. Respond instantly in one single, short sentence."
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}")
    ])
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"input": question})

if __name__ == "__main__":
    print("--- ⚡ INSTANT-TALKBACK VERBAL MODE ACTIVE ---")
    speak("Ready.")

    while True:
        user_speech = listen_instant_cutoff()

        if user_speech:
            if "exit" in user_speech.lower() or "quit" in user_speech.lower():
                speak("Goodbye!")
                break

            ai_response = ask_brain(user_speech)
            print(f"🤖 AI: {ai_response}")
            speak(ai_response)