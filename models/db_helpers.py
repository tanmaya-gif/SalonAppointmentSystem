from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from models import db

def execute_query(query, params=None):
    """Executes a general SQL query."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result

    except (SQLAlchemyError, Exception) as error:
        db.session.rollback()
        raise error
    
def insert_record(query, params=None):
    """Adds a new record and returns the primary key of the inserted row if available."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        
        
        try:
            return result.lastrowid
        except AttributeError:
            return result.inserted_primary_key[0] if result.inserted_primary_key else None

    except (SQLAlchemyError, Exception) as error:
        db.session.rollback()
        raise error

def update_record(query, params=None):
    """Updates an existing record and returns the number of affected rows."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.rowcount

    except (SQLAlchemyError, Exception) as error:
        db.session.rollback()
        raise error

def delete_record(query, params=None):
    """Deletes a record and returns the number of affected rows."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result.rowcount

    except (SQLAlchemyError, Exception) as error:
        db.session.rollback()
        raise error

def fetch_records(query, params=None):
    """Retrieves records as a list of mappings."""
    try:
        result = db.session.execute(text(query), params or {})
        return result.fetchall()

    except (SQLAlchemyError, Exception) as error:
        db.session.rollback()
        raise error