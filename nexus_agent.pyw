import os
import time
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
from duckduckgo_search import DDGS
from groq import Groq # Upgraded Brain

# --- CONFIGURATION ---
WAKE_WORD = "nexus"
SAMPLE_RATE = 16000
LISTEN_WINDOW = 3.5
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY")

# Initialize Clients
recognizer = sr.Recognizer()
groq_client = Groq(api_key=GROQ_API_KEY)

def speak_like_human(text):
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
    try:
        recording = sd.rec(int(LISTEN_WINDOW * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()
        temp_filename = "nexus_wake.wav"
        sf.write(temp_filename, recording, SAMPLE_RATE)
        with sr.AudioFile(temp_filename) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
        user_text = recognizer.recognize_google(audio)
        return user_text.lower()
    except:
        return ""

def web_research_brain(user_query):
    # 1. Search
    compiled_results = []
    try:
        with DDGS() as ddgs:
            results = ddgs.text(user_query, max_results=3)
            for r in results:
                compiled_results.append(f"{r['body']}")
        search_data = "\n".join(compiled_results)
    except:
        search_data = "No live search results available."

    # 2. Cloud-Speed Inference
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": f"You are Nexus, a fast assistant. Use this data: {search_data}. Keep response under 2 sentences."
            },
            {"role": "user", "content": user_query}
        ],
        model="llama-3.3-70b-versatile",
    )
    return chat_completion.choices[0].message.content

if __name__ == "__main__":
    speak_like_human("Nexus cloud engine is now online.")

    while True:
        phrase = background_listen()
        if WAKE_WORD in phrase:
            speak_like_human("Yes, I'm listening.")
            try:
                recording = sd.rec(int(6 * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
                sd.wait()
                temp_prompt_file = "nexus_prompt.wav"
                sf.write(temp_prompt_file, recording, SAMPLE_RATE)
                with sr.AudioFile(temp_prompt_file) as source:
                    audio = recognizer.record(source)
                if os.path.exists(temp_prompt_file):
                    os.remove(temp_prompt_file)

                task = recognizer.recognize_google(audio)
                if "exit" in task.lower() or "stop" in task.lower():
                    speak_like_human("Going back to sleep.")
                    continue

                ai_response = web_research_brain(task)
                speak_like_human(ai_response)
            except:
                pass