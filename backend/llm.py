import requests
import json
import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer
from .config import Config
from .sql_validator import sanitize_sql

class LLMEngine:
    def __init__(self):
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.metadata = []
        self.load_index()

    def load_index(self):
        try:
            self.index = faiss.read_index(Config.FAISS_INDEX_PATH)
            with open(Config.FAISS_INDEX_PATH + ".meta", 'rb') as f:
                self.metadata = pickle.load(f)
        except Exception as e:
            print(f"Warning: Could not load FAISS index: {e}")

    def retrieve_schema(self, query, k=3):
        if not self.index:
            return {}
            
        query_vector = self.encoder.encode([query]).astype('float32')
        D, I = self.index.search(query_vector, k)
        
        relevant_tables = {}
        full_schema = self._load_full_schema() # Helper to get full details
        
        for idx in I[0]:
            if idx < len(self.metadata):
                table_name = self.metadata[idx]
                if table_name in full_schema:
                    relevant_tables[table_name] = full_schema[table_name]
                    
        return relevant_tables

    def _load_full_schema(self):
        try:
            with open(Config.SCHEMA_PATH, 'r') as f:
                return json.load(f)
        except:
            return {}

    def generate_sql(self, question, previous_error=None):
        schema = self.retrieve_schema(question)
        schema_str = json.dumps(schema, indent=2)
        print(f"DEBUG: Retrieved Schema: {schema_str}")
        
        prompt = f"""You are a strict SQL generator for PostgreSQL.

Schema:
{schema_str}

Rules:
1. Return strictly ONLY valid SQL. No markdown (no ```sql), no explanations, no notes.
2. Use exact table and column names from the provided schema. Do not make up tables (e.g. city_coordinates).
3. Always wrap table and column names in double quotes, e.g. "LocationData", "LAT".
4. Limit results to 50.
5. If the answer is not in the schema, return SELECT 'No relevant data found' as text.

Example Output:
SELECT "LAT", "LONG" FROM "LocationData" WHERE "LOCATION" = 'Delhi' LIMIT 50;

Question: {question}
"""
        if previous_error:
            prompt += f"\nPrevious Error: {previous_error}\nCorrect the SQL ensuring you fix issues mentioned."

        # Call Ollama
        payload = {
            "model": Config.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1 # Low temperature for determinism
            }
        }
        
        try:
            response = requests.post(f"{Config.OLLAMA_BASE_URL}/api/generate", json=payload)
            response.raise_for_status()
            result = response.json()
            raw_sql = result.get('response', '')
            print(f"DEBUG: Raw LLM Output: {raw_sql}")
            return sanitize_sql(raw_sql)
        except Exception as e:
            return f"Error calling LLM: {e}"

# Singleton instance
llm_engine = LLMEngine()
