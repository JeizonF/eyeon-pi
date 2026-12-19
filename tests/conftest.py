#uso de ia em todo o arquivo


import os
import tempfile

os.environ["EYEON_DB"] = f"sqlite:///{tempfile.mkdtemp()}/teste.db"

import pytest
from database import Base, engine, criar_banco
from app import app

@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    criar_banco()
    app.config["TESTING"] = True
    return app.test_client()
