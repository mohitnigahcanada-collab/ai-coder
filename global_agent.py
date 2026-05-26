import os
from duckduckgo_search import DDGS
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def tool_search_global_github(query: str):
    """Searches the live web for elite GitHub repositories and code standards."""
    print(f"🌐 Searching the global web for: '{query} github finest code'...")
    try:
        # Appends 'github' to focus search results on code repositories
        search_query = f"{query} site:github.com OR site:stackoverflow.com"
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(search_query, max_results=3)]

        # Combine the web snippets together into a reference book
        context_text = ""
        for i, res in enumerate(results):
            context_text += f"\n--- Global Reference Source #{i+1} ---\n"
            context_text += f"Title: {res['title']}\nSnippet: {res['body']}\n"
        return context_text
    except Exception as e:
        return f"Could not fetch live web data due to: {str(e)}"

def ask_global_agent(user_issue: str):
    # 1. Activate the Live Search Tool to scour the globe for the finest pieces of code
    global_code_context = tool_search_global_github(user_issue)

    # 2. Wake up your local Llama 3 brain to process the internet data
    llm = ChatOllama(model="llama3", temperature=0.1)

    # 3. Instruction prompt forcing the AI to strictly mimic global engineering standards
    system_prompt = (
        "You are a world-class principal software engineer. You have been provided with code snippets "
        "harvested from the top repositories and discussions globally across GitHub.\n\n"
        "Global Elite Reference Data:\n{global_context}\n\n"
        "Analyze the user's issue and resolve it by implementing the absolute highest-grade, secure, "
        "and modern production patterns found in the global reference data above."
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Fix or write this code using world-class standards: {input}"),
    ])

    # 4. Connect the live data to the AI engine
    chain = prompt | llm | StrOutputParser()

    print("🧠 Local Llama 3 brain is compiling global architectural designs...")
    answer = chain.invoke({"global_context": global_code_context, "input": user_issue})
    return answer

if __name__ == "__main__":
    print("--- 🌍 GLOBAL LITE GITHUB REFERENCE AGENT ACTIVE ---")
    while True:
        issue = input("\nWhat global coding standard or issue do you want to resolve? (type 'exit'): ")
        if issue.lower() == 'exit':
            break

        solution = ask_global_agent(issue)
        print("\n🚀 SOLUTION BUILT FROM GLOBAL ELITE PATTERNS:")
        print(solution)