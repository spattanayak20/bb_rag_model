import faiss
import numpy as np

vectors = np.load("data/all_embeddings.npy")
dimension = vectors.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(vectors)
faiss.write_index(index, "vector_store/ntp_faiss.index")