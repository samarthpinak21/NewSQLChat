from .llm import llm_engine
from .sql_validator import validate_sql
from .db import execute_read_only_query
import logging

logger = logging.getLogger(__name__)

def process_query(user_question):
    """
    Orchestrates the Text-to-SQL flow with retries.
    Returns dictionary with keys: sql, data, error, status
    """
    previous_error = None
    max_retries = 2
    
    for attempt in range(max_retries + 1):
        # 1. Generate SQL
        generated_sql = llm_engine.generate_sql(user_question, previous_error)
        
        # 2. Validate SQL
        is_valid, validation_error = validate_sql(generated_sql)
        
        if not is_valid:
            logger.warning(f"Validation failed (Attempt {attempt}): {validation_error}")
            previous_error = f"SQL Invalid: {validation_error}"
            continue # Retry
            
        # 3. Execute SQL
        try:
            results = execute_read_only_query(generated_sql)
            return {
                "status": "success",
                "sql": generated_sql,
                "data": results,
                "error": None
            }
        except Exception as e:
            logger.error(f"Execution failed (Attempt {attempt}): {e}")
            previous_error = f"Database Error: {str(e)}"
            continue # Retry

    # If we get here, all retries failed
    return {
        "status": "error",
        "sql": generated_sql if 'generated_sql' in locals() else None,
        "data": None,
        "error": f"Failed after {max_retries} retries. Last error: {previous_error}"
    }
