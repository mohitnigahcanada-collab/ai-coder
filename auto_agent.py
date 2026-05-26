import os
import glob
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

DB_DIR = "./vector_db"
PROJECT_DIR = "../" # Points to your actual project folder outside the agent directory

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# --- SYSTEM TOOLS FOR THE AGENT ---
def tool_search_project_files():
    """Scans your project directory and lists all python files."""
    files = glob.glob(os.path.join(PROJECT_DIR, "**/*.py"), recursive=True)
    return "\n".join([os.path.abspath(f) for f in files])

def tool_read_file(file_path):
    """Reads the content of a specific project file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def tool_write_script(file_name, code_content):
    """Physically writes and saves a new script onto your computer."""
    try:
        output_path = os.path.join(PROJECT_DIR, file_name)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(code_content)
        return f"✅ Automation Success: Successfully created and saved script at {os.path.abspath(output_path)}"
    except Exception as e:
        return f"❌ Failed to write script: {str(e)}"

# --- MAIN AUTOMATION ENGINE ---
def run_autonomous_task(task_instruction: str):
    print("\n🤖 Automation Stage 1: Scanning local project layout...")
    available_files = tool_search_project_files()

    print("🔍 Automation Stage 2: Researching GitHub reference library...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_store = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    llm = ChatOllama(model="llama3", temperature=0.1)

    system_prompt = (
        "You are an autonomous DevOps engineering agent. Your job is to take a user's instruction, "
        "look at their available files, match it against the elite reference library data, and write a complete script.\n\n"
        "CRITICAL RULE: Output ONLY the raw Python code code inside code blocks. Do not write conversational filler.\n\n"
        "Reference Library Database Context:\n{context}\n\n"
        "User's Project File Map:\n{project_files}"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Execute this automation task: {input}"),
    ])

    # Combine RAG data with local tool data
    chain = (
        {
            "context": retriever | format_docs,
            "project_files": lambda x: available_files,
            "input": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    print("🧠 Automation Stage 3: Generating elite code alignment...")
    generated_code = chain.invoke(task_instruction)

    # Strip away markdown block text if present to get clean python code
    clean_code = generated_code.replace("```python", "").replace("```", "").strip()

    print("💾 Automation Stage 4: Writing script directly to disk...")
    # For testing, we will auto-generate a target file name
    result = tool_write_script("auto_generated_fix.py", clean_code)
    print(result)

if __name__ == "__main__":
    print("--- 🤖 AUTONOMOUS SCRIPT-WRITING AGENT ACTIVE ---")
    task = input("\nWhat routine script or file correction should I write and save for you automatically?: ")
    run_autonomous_task(task)