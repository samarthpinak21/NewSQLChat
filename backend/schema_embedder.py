import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from .config import Config
import os
import pickle

def load_schema():
    with open(Config.SCHEMA_PATH, 'r') as f:
        return json.load(f)

def create_embeddings():
    schema = load_schema()
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    documents = []
    metadata = []
    
    for table, details in schema.items():
        # Create a rich representation for the table
        # Format: "Table: users. Columns: id (integer), name (text)..."
        col_str = ", ".join([f"{c['name']} ({c['type']})" for c in details['columns']])
        doc_text = f"Table: {table}. Columns: {col_str}."
        
        documents.append(doc_text)
        metadata.append(table)
        
    embeddings = model.encode(documents)
    
    # Create FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype('float32'))
    
    # Save index
    faiss.write_index(index, Config.FAISS_INDEX_PATH)
    
    # Save metadata (mapping from index ID to table name)
    with open(Config.FAISS_INDEX_PATH + ".meta", 'wb') as f:
        pickle.dump(metadata, f)
        
    print(f"Schema embeddings saved to {Config.FAISS_INDEX_PATH}")

if __name__ == "__main__":
    create_embeddings()
