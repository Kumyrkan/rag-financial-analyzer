import os
import json
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INDEX_DIR = DATA_DIR / "index"
GT_PATH = BASE_DIR / "evaluation" / "ground_truth.jsonl"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def calculate_metrics(retrieved_ids, expected_ids, k=5):
    retrieved_k = retrieved_ids[:k]
    
    # Recall@K: What fraction of true chunks did we manage to pull?
    hits = set(retrieved_k) & set(expected_ids)
    recall = len(hits) / len(expected_ids) if expected_ids else 0.0
    
    # MRR (Mean Reciprocal Rank): How high up in the top-k was the first true match?
    mrr = 0.0
    for rank, rid in enumerate(retrieved_k, start=1):
        if rid in expected_ids:
            mrr = 1.0 / rank
            break
            
    return recall, mrr

def main():
    if not GT_PATH.exists():
        raise FileNotFoundError(f"Missing ground truth definitions file at {GT_PATH}")
        
    # Load index and mapping metadata
    index = faiss.read_index(str(INDEX_DIR / "vector_index.faiss"))
    with open(INDEX_DIR / "chunk_store.json", "r", encoding="utf-8") as f:
        chunk_store = json.load(f)
        
    print("Loading embedding model for eval execution...")
    model = SentenceTransformer(MODEL_NAME)
    
    with open(GT_PATH, "r", encoding="utf-8") as f:
        ground_truth = [json.loads(line) for line in f if line.strip()]
        
    total_recall = 0.0
    total_mrr = 0.0
    
    print(f"\nEvaluating retrieval strategy against {len(ground_truth)} ground truth examples...")
    print("-" * 60)
    
    for i, item in enumerate(ground_truth, start=1):
        q = item["question"]
        expected = item["expected_chunk_ids"]
        
        # Vector search execution
        q_vec = model.encode([q]).astype("float32")
        faiss.normalize_L2(q_vec)
        distances, indices = index.search(q_vec, k=5)
        
        # Resolve indices back to internal chunk ids
        retrieved_ids = []
        for idx in indices[0]:
            if idx != -1 and idx < len(chunk_store):
                retrieved_ids.append(chunk_store[idx]["chunk_id"])
                
        recall, mrr = calculate_metrics(retrieved_ids, expected, k=5)
        total_recall += recall
        total_mrr += mrr
        
        print(f"Q{i}: '{q[:40]}...' -> Recall@5: {recall:.2f} | MRR: {mrr:.2f}")

    mean_recall = total_recall / len(ground_truth) if ground_truth else 0.0
    mean_mrr = total_mrr / len(ground_truth) if ground_truth else 0.0
    
    print("\n" + "="*40)
    print("      FINAL EVALUATION RESULTS")
    print("="*40)
    print(f"Target Threshold Recall@5 : >= 0.75")
    print(f"Calculated Mean Recall@5  : {mean_recall:.4f}")
    print(f"Calculated Mean MRR       : {mean_mrr:.4f}")
    print("="*40)
    
    if mean_recall < 0.75:
        print("❌ FAIL: System did not meet minimum production threshold specification.")
        exit(1)
    else:
        print("✅ PASS: Retrieval verification matches operational criteria.")
        exit(0)

if __name__ == "__main__":
    main()