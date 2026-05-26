import os
import time
import sys
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- CONFIGURATION ---
SAMPLE_RATE = 16000
RECORD_SECONDS = 5  # Increased slightly to give you room to state research queries

def speak_like_human(text):
    """Converts search summaries into natural human vocal audio."""
    clean_text = text.replace("```python", "").replace("```", "").replace("*", "")
    temp_mp3 = "research_response.mp3"

    tts = gTTS(text=clean_text, lang='en', tld='com', slow=False)
    tts.save(temp_mp3)

    try:
        playsound(temp_mp3)
    except Exception as e:
        print(f"Audio playback note: {e}")

    if os.path.exists(temp_mp3):
        try:
            os.remove(temp_mp3)
        except:
            pass

def clean_listen():
    """Captures vocal commands clearly."""
    recognizer = sr.Recognizer()
    print(f"\n🎙️ Research Agent Listening... Ask me to look up anything:")

    try:
        recording = sd.rec(int(RECORD_SECONDS * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()

        temp_filename = "research_voice.wav"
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

def web_research_brain(user_query):
    """Uses DuckDuckGo & Llama 3 to research live web data like Perplexity."""
    print("🌐 Connecting to search engines...")
    search = DuckDuckGoSearchRun()

    try:
        # Step 1: Scrape live search results matching the user's spoken voice command
        search_results = search.run(user_query)
    except Exception as e:
        print(f"⚠️ Search failed, falling back to local memory. Error: {e}")
        search_results = "No live search results available right now."

    print("🧠 Analyzing data and generating voice summary...")
    llm = ChatOllama(model="llama3", temperature=0.3)

    # Context-driven prompt mimicking Perplexity's analytical tone
    system_prompt = (
        "You are an elite voice-controlled research assistant with live web access. "
        "Analyze the following search engine data and answer the human's query accurately. "
        "Data: {web_data}\n\n"
        "Rules: Respond like a real human. Keep your summary to 2 clear sentences max. "
        "Synthesize the facts. Do not use bullet points or code syntax."
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}")
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"input": user_query, "web_data": search_results})

if __name__ == "__main__":
    print("--- 🌐 WEB-CONNECTED PERPLEXITY-STYLE VERBAL AGENT ACTIVE ---")
    speak_like_human("Research engine linked. Ask me to look up anything live on the web.")

    while True:
        user_speech = clean_listen()

        if user_speech:
            if "exit" in user_speech.lower() or "quit" in user_speech.lower():
                speak_like_human("Closing research pipeline. Goodbye!")
                break

            # Triggers web search + Llama parsing pipeline
            ai_response = web_research_brain(user_speech)
            print(f"🤖 Research Agent: {ai_response}")
            speak_like_human(ai_response)
        else:
            continue