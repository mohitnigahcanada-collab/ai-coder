import os
import time
import queue
import sys
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- CONFIGURATION ---
SAMPLE_RATE = 16000
RECORD_SECONDS = 4

def speak_like_human(text):
    """Converts text into a realistic human voice and plays it without using pygame."""
    clean_text = text.replace("```python", "").replace("```", "").replace("*", "")

    temp_mp3 = "human_response.mp3"

    # Generate the human vocal file
    tts = gTTS(text=clean_text, lang='en', tld='com', slow=False)
    tts.save(temp_mp3)

    # Play it directly using the lightweight windows audio layer
    try:
        playsound(temp_mp3)
    except Exception as e:
        print(f"Playback note: {e}")

    # Clean up file after speaking
    if os.path.exists(temp_mp3):
        try:
            os.remove(temp_mp3)
        except:
            pass  # Avoid crashing if the file is momentarily locked by Windows

def clean_listen():
    recognizer = sr.Recognizer()
    print(f"\n🎙️ Human Companion Active... Speak your mind now:")

    try:
        recording = sd.rec(int(RECORD_SECONDS * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()

        temp_filename = "direct_voice.wav"
        sf.write(temp_filename, recording, SAMPLE_RATE)

        with sr.AudioFile(temp_filename) as source:
            audio = recognizer.record(source)

        if os.path.exists(temp_filename):
            os.remove(temp_filename)

        user_text = recognizer.recognize_google(audio)
        print(f"🗣️ You said: '{user_text}'")
        return user_text
    except sr.UnknownValueError:
        return None
    except Exception as e:
        print(f"❌ Microphone issue: {str(e)}")
        return None

def ask_brain(question):
    llm = ChatOllama(model="llama3", temperature=0.6)

    system_prompt = (
        "You are a warm, supportive, and natural human conversational partner. "
        "Respond like a close friend talking in a casual conversation. "
        "Keep your answer under 20 words, fluid, and completely natural to listen to."
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}")
    ])
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"input": question})

if __name__ == "__main__":
    print("--- 🎭 PREMIUM HUMAN VERBAL VOICE MODE ACTIVE ---")
    speak_like_human("Hey there. I'm completely set up. Let's talk.")

    while True:
        user_speech = clean_listen()

        if user_speech:
            if "exit" in user_speech.lower() or "quit" in user_speech.lower():
                speak_like_human("Alright, talk to you later. Goodbye!")
                break

            ai_response = ask_brain(user_speech)
            print(f"🤖 AI: {ai_response}")

            speak_like_human(ai_response)
        else:
            continue