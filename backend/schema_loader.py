import json
from .db import engine
from sqlalchemy import text
import os
from .config import Config

def extract_schema():
    """
    Extracts schema information from PostgreSQL information_schema.
    Returns a dictionary structured by table.
    """
    schema = {}
    
    with engine.connect() as conn:
        # Get tables
        tables_query = text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = conn.execute(tables_query).fetchall()
        
        for table in tables:
            table_name = table[0]
            schema[table_name] = {
                "columns": [],
                "foreign_keys": []
            }
            
            # Get columns
            columns_query = text(f"""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = '{table_name}'
            """)
            columns = conn.execute(columns_query).fetchall()
            for col in columns:
                schema[table_name]["columns"].append({
                    "name": col[0],
                    "type": col[1]
                })

            # Get foreign keys
            fk_query = text(f"""
                SELECT
                    kcu.column_name, 
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name 
                FROM 
                    information_schema.key_column_usage AS kcu
                    JOIN information_schema.constraint_column_usage AS ccu
                    ON kcu.constraint_name = ccu.constraint_name
                    JOIN information_schema.table_constraints AS tc
                    ON kcu.constraint_name = tc.constraint_name
                WHERE kcu.table_name = '{table_name}' AND tc.constraint_type = 'FOREIGN KEY'
            """)
            fks = conn.execute(fk_query).fetchall()
            for fk in fks:
                schema[table_name]["foreign_keys"].append({
                    "column": fk[0],
                    "references_table": fk[1],
                    "references_column": fk[2]
                })

    return schema

def save_schema(schema):
    """Saves the schema to a JSON file."""
    with open(Config.SCHEMA_PATH, 'w') as f:
        json.dump(schema, f, indent=4)
    print(f"Schema saved to {Config.SCHEMA_PATH}")

if __name__ == "__main__":
    schema = extract_schema()
    save_schema(schema)
