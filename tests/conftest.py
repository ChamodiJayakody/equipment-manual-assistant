import psycopg
import pytest

from app.database import connect, create_table


@pytest.fixture
def connection():
    """An empty chunks table. Every change is undone after the test."""
    try:
        connection = connect()
    except (KeyError, psycopg.OperationalError) as error:
        pytest.skip(f"The database isn't ready: {error!r}")
    create_table(connection)
    connection.execute("DELETE FROM chunks")
    yield connection
    connection.rollback()
    connection.close()
