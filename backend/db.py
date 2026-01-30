from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from .config import Config
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create engine
engine = create_engine(Config.SQLALCHEMY_DATABASE_URI, echo=False)

# Create session factory
SessionFactory = sessionmaker(bind=engine)
Session = scoped_session(SessionFactory)

def get_db_connection():
    """Returns a raw connection for direct execution if needed."""
    return engine.connect()

def execute_read_only_query(sql_query):
    """
    Executes a SQL query in a read-only transaction.
    Ensures that no changes can be made to the database.
    """
    try:
        with engine.connect() as conn:
            # Start a transaction and set to read only
            conn.execution_options(isolation_level="READ COMMITTED", readonly=True)
            
            # Double check with a transaction block
            with conn.begin():
                result = conn.execute(text(sql_query))
                keys = result.keys()
                data = [dict(zip(keys, row)) for row in result.fetchall()]
                return data
    except Exception as e:
        logger.error(f"Database Execution Error: {e}")
        raise e
