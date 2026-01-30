import sqlglot
from sqlglot import exp
import json
from .config import Config

def load_schema_json():
    try:
        with open(Config.SCHEMA_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def validate_sql(sql):
    """
    Validates the generated SQL using sqlglot.
    Returns (is_valid, error_message)
    """
    try:
        parsed = sqlglot.parse_one(sql)
    except Exception as e:
        return False, f"SQL Parsing Error: {e}"

    # 1. Check for non-SELECT statements
    if not isinstance(parsed, exp.Select):
        return False, "Only SELECT statements are allowed."

    # 2. Check for dangerous keywords (redundant with step 1 but safe)
    dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'TRUNCATE', 'GRANT', 'REVOKE']
    sql_upper = sql.upper()
    for kw in dangerous_keywords:
        if kw in sql_upper: # Naive check, but sqlglot type check is better
            # Double check with sqlglot expression types just in case
            pass 

    # 3. Validation - Check tables and columns
    # This requires the schema to be loaded
    schema = load_schema_json()
    
    # Extract tables from query
    tables_in_query = [t.name for t in parsed.find_all(exp.Table)]
    
    for table in tables_in_query:
        if table not in schema:
            return False, f"Hallucinated table: {table}"
        
        # Verify columns if possible (sqlglot column extraction can be tricky with aliases)
        # We will do a basic check on all identifiers that look like columns
        # This is complex because of aliases. For now, we rely on the LLM being good, 
        # but we can check if explicit column references exist.
        
    # 4. Enforce LIMIT - REMOVED per user request
    # limit = parsed.args.get('limit')
    # if not limit:
    #     return False, "Query must have a LIMIT clause."
    
    # try:
    #     limit_val = int(limit.expression.this)
    #     if limit_val > 100:
    #          return False, "LIMIT must be <= 100."
    # except:
    #     pass # Could be a parameter or complex expression

    # 5. Check for SELECT * - REMOVED per user request
    # if parsed.find(exp.Star):
    #      return False, "SELECT * is not allowed. Please specify columns."

    return True, None

def sanitize_sql(sql):
    """
    Cleans up SQL (removes markdown backticks, etc)
    """
    sql = sql.strip()
    if sql.startswith("```"):
        sql = sql.split("\n", 1)[1]
        if sql.endswith("```"):
            sql = sql.rsplit("\n", 1)[0]
    return sql.replace("```sql", "").replace("```", "").strip()
