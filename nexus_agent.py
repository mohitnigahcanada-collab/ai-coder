import os
import time
import sys
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
from duckduckgo_search import DDGS
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- CONFIGURATION ---
WAKE_WORD = "nexus"
SAMPLE_RATE = 16000
LISTEN_WINDOW = 3.5  # Tailored window for quick phrase processing

# Global Recognizer Instance
recognizer = sr.Recognizer()

def speak_like_human(text):
    """Converts text into a realistic human voice."""
    clean_text = text.replace("```python", "").replace("```", "").replace("*", "")
    temp_mp3 = "nexus_response.mp3"

    tts = gTTS(text=clean_text, lang='en', tld='com', slow=False)
    tts.save(temp_mp3)
    try:
        playsound(temp_mp3)
    except:
        pass
    if os.path.exists(temp_mp3):
        try: os.remove(temp_mp3)
        except: pass

def background_listen():
    """Listens in the background waiting for the wake word."""
    try:
        # Record a short burst
        recording = sd.rec(int(LISTEN_WINDOW * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()

        temp_filename = "nexus_wake.wav"
        sf.write(temp_filename, recording, SAMPLE_RATE)

        with sr.AudioFile(temp_filename) as source:
            # The secret sauce: Adjusting dynamically to room noise levels
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)

        if os.path.exists(temp_filename):
            os.remove(temp_filename)

        user_text = recognizer.recognize_google(audio)
        print(f"👂 Heard in background: '{user_text}'")  # Prints everything it hears so we can debug!
        return user_text.lower()
    except:
        return ""

def web_research_brain(user_query):
    """Direct native call to the search engine backend."""
    print("🌐 Nexus is searching live web indexes...")
    compiled_results = []
    try:
        with DDGS() as ddgs:
            results = ddgs.text(user_query, max_results=3)
            for r in results:
                compiled_results.append(f"Title: {r['title']}\nSnippet: {r['body']}\n")
        search_data = "\n".join(compiled_results)
    except Exception as e:
        search_data = "No live search results available right now."

    print("🧠 Synthesizing web insights...")
    llm = ChatOllama(model="llama3", temperature=0.3)
    system_prompt = (
        "You are Nexus, an elite voice assistant. Answer the human's request "
        "using this live data feed: {web_data}\n\n"
        "Rules: Keep your summary under 2 sentences. Sound natural, direct, and conversational."
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}")
    ])
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"input": user_query, "web_data": search_data})

if __name__ == "__main__":
    print(f"--- 🤫 NEXUS IS BACKGROUND LISTENING: Say '{WAKE_WORD}' ---")
    speak_like_human("Background systems online and calibrated.")

    while True:
        phrase = background_listen()

        if WAKE_WORD in phrase:
            print("🔓 Nexus Activated!")
            speak_like_human("Yes, what can I find out for you?")

            print("🎙️ State your research task...")
            try:
                recording = sd.rec(int(6 * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
                sd.wait()

                temp_prompt_file = "nexus_prompt.wav"
                sf.write(temp_prompt_file, recording, SAMPLE_RATE)

                with sr.AudioFile(temp_prompt_file) as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.record(source)
                if os.path.exists(temp_prompt_file):
                    os.remove(temp_prompt_file)

                task = recognizer.recognize_google(audio)
                print(f"🗣️ Task captured: {task}")

                if "exit" in task.lower() or "quit" in task.lower():
                    speak_like_human("Going back to sleep.")
                    continue

                ai_response = web_research_brain(task)
                print(f"🤖 Nexus: {ai_response}")
                speak_like_human(ai_response)

            except Exception as e:
                print("❌ Wake cycle skipped or phrase unclear.")

            print(f"\n--- 🤫 Back in sleep mode. Say '{WAKE_WORD}' ---")