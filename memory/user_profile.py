import os
os.environ["GOOGLE_API_KEY"] = "AIzaSyDu2qrFn-mmLzQp_R91S3twGJ6o13JJUkY"

user_data = {
    "name": "Nurtas",
    "age": 16,
    "interests": ["programming", "gaming", "joking", "memes"],
    "goal": "to become a great programmer"
}

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

# 1. Модель Gemini
llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro")

# 2. Embeddings (ВАЖНО!)
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

# 3. Векторная память
memory_db = Chroma(
    persist_directory="memory",
    embedding_function=embeddings
)

# --- СОХРАНЕНИЕ ---
def save_memory(text):
    memory_db.add_texts([text])
    memory_db.persist()

# --- ПОИСК ---
def recall_memory(query):
    docs = memory_db.similarity_search(query, k=3)
    return [doc.page_content for doc in docs]

# --- ФИЛЬТР (чтобы не сохранять мусор) ---
def should_save(text):
    keywords = ["goal", "project", "i want", "my plan", "я хочу", "моя цель",
                "я люблю", "я интересуюсь", "я живу", "i live", "i love"]
    return any(k in text.lower() for k in keywords)

# --- ОСНОВНАЯ ФУНКЦИЯ ---
def ask_ai(user_input):
    memories = recall_memory(user_input)
    context = "\n".join(memories)

    response = llm.invoke([
        ("system", f"""
        You are Jarvis-like assistant.
        You remember the user and adapt to them.
        You speak clearly and intelligently.

        Relevant memory:
        {context}
        """),
        ("human", user_input)
    ])

    if should_save(user_input):
        fact_prompt = f"Extract useful long-term memory from: {user_input}"
        fact = llm.invoke(fact_prompt).content
        save_memory(fact)

    return response.content

# --- ТЕСТ ---
if __name__ == "__main__":
    while True:
        user_input = input("You: ")
        answer = ask_ai(user_input)
        print("AI:", answer)
