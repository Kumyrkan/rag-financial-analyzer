import os
import json
import hashlib
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

# System Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_CHUNKS_PATH = DATA_DIR / "chunks.jsonl"
INDEX_DIR = DATA_DIR / "index"
CACHE_DIR = DATA_DIR / "cache"

# Ensure directories exist
INDEX_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Fixed Baseline Model Configuration
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
PREPROCESSING_VERSION = "v1"

def compute_chunk_hash(text: str) -> str:
    """Generates an explicit md5 hash bound to the chunk context and model architecture."""
    payload = f"{text}_{MODEL_NAME}_{PREPROCESSING_VERSION}"
    return hashlib.md5(payload.encode("utf-8")).hexdigest()

def load_embedding_cache() -> dict:
    cache_path = CACHE_DIR / "embedding_cache.json"
    if cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                print("Cache file corrupted. Initializing fresh cache.")
                return {}
    return {}

def save_embedding_cache(cache: dict):
    cache_path = CACHE_DIR / "embedding_cache.json"
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False)

def main():
    print(f"Initializing Embedding Model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)
    
    if not RAW_CHUNKS_PATH.exists():
        raise FileNotFoundError(f"Missing {RAW_CHUNKS_PATH}. Please run the Ingestion notebook first.")
        
    chunks = []
    with open(RAW_CHUNKS_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))
                
    print(f"Loaded {len(chunks)} text chunks for processing.")
    
    embedding_cache = load_embedding_cache()
    embeddings = []
    new_embeddings_computed = 0
    
    print("Processing embeddings against local disk cache...")
    for chunk in chunks:
        text = chunk["text"]
        chunk_hash = compute_chunk_hash(text)
        
        if chunk_hash in embedding_cache:
            embeddings.append(embedding_cache[chunk_hash])
        else:
            # Generate vector representations on CPU
            vector = model.encode(text).tolist()
            embedding_cache[chunk_hash] = vector
            embeddings.append(vector)
            new_embeddings_computed += 1
            
    # Persist cache updates if updates were recorded
    if new_embeddings_computed > 0:
        save_embedding_cache(embedding_cache)
        print(f"Computed and cached {new_embeddings_computed} new embeddings.")
    else:
        print("100% of chunks resolved from local cache layer.")
        
    embeddings_np = np.array(embeddings).astype("float32")
    
    # Cosine Similarity Vector setup via normalized Inner Product (IndexFlatIP)
    faiss.normalize_L2(embeddings_np)
    dimension = embeddings_np.shape[1]
    
    # Construct an exact in-memory Index Flat Inner Product store
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings_np)
    
    # Serialize data stores safely back to disk
    faiss.write_index(index, str(INDEX_DIR / "vector_index.faiss"))
    
    with open(INDEX_DIR / "chunk_store.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False)
        
    print(f"✨ Index operational. Successfully saved {index.ntotal} vectors to {INDEX_DIR}")

if __name__ == "__main__":
    main()