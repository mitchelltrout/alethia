import pytest
import arbiter
from server import app as flask_app


@pytest.fixture
def client():
    flask_app.config['TESTING'] = True
    with flask_app.test_client() as c:
        yield c


@pytest.fixture(autouse=True)
def clear_sessions():
    arbiter._sessions.clear()
    yield
    arbiter._sessions.clear()
