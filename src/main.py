# src/main.py
from sentence_transformers import SentenceTransformer
import faiss
import json
import requests

def get_top_chunks(query, k=10):
    model = SentenceTransformer('all-MiniLM-L6-v2')
    q_embedding = model.encode([query])
    index = faiss.read_index("vector_store/ntp_faiss.index")
    D, I = index.search(q_embedding, k)
    with open("all_chunks.json") as f:
        chunks = json.load(f)
    return [chunks[i]["content"] for i in I[0]]

def build_prompt(retrieved, user_query):
    return f"Context:\n{chr(10).join(retrieved)}\n\nQuestion: {user_query}\nAnswer:"

def call_ollama(prompt):
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3", "prompt": prompt, "stream": False}
    )
    print(r.json()["response"].strip())

if __name__ == "__main__":
    query = "What is the firmware in 3C:3B:DB:FC:3F:2A?"
    # query = "What are the devices with NTP synced?"
    context = get_top_chunks(query, k=10)
    prompt = build_prompt(context, query)
    call_ollama(prompt)
