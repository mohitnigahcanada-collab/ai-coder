import os
import pyttsx3
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# --- SETUP THE COMPUTER'S VOICE ENGINE ---
engine = pyttsx3.init()
# Optional: Make it talk a little bit slower so it's easy to understand
engine.setProperty('rate', 175)

def speak(text):
    """This function makes your computer speak out loud."""
    # Clean up the text a bit so it doesn't try to read out loud code formatting like backticks
    clean_text = text.replace("```python", "").replace("```", "")
    engine.say(clean_text)
    engine.runAndWait()

def ask_voice_agent(user_question: str):
    llm = ChatOllama(model="llama3", temperature=0.3)

    system_prompt = (
        "You are a helpful, friendly AI voice assistant. Answer the user's question "
        "simply and clearly so it sounds natural when spoken out loud. Avoid using long "
        "blocks of code or weird symbols unless specifically asked."
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    chain = prompt | llm | StrOutputParser()

    print("\n🧠 Thinking...")
    answer = chain.invoke({"input": user_question})
    return answer

if __name__ == "__main__":
    print("--- 🎙️ TALKING CHATBOT ASSISTANT ACTIVE ---")

    # Introduce itself out loud when it boots up!
    speak("Hello! Your voice assistant is now active. What can I help you with today?")

    while True:
        issue = input("\nTalk to the agent (type 'exit' to quit): ")
        if issue.lower() == 'exit':
            speak("Goodbye!")
            break

        solution = ask_voice_agent(issue)
        print(f"\n🤖 AGENT RESPONSE:\n{solution}")

        # This triggers the computer to speak the answer out loud!
        print("\n🔊 Speaking response...")
        speak(solution)