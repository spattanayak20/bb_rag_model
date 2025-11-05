from sentence_transformers import SentenceTransformer
import numpy as np
import json

model = SentenceTransformer('all-MiniLM-L6-v2')
with open("all_chunks.json") as f:
    chunks = json.load(f)

embeddings = model.encode([c["content"] for c in chunks], show_progress_bar=True)
np.save("data/all_embeddings.npy", embeddings)