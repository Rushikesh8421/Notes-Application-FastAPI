import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app
import models  # noqa: F401  (registers the tables with Base)

load_dotenv()

TEST_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.environ["POSTGRES_HOST"],
    port=int(os.environ["POSTGRES_PORT"]),
    database=os.environ["TEST_POSTGRES_DB"],
)

# If TEST_POSTGRES_DB were ever set to your dev database name by mistake, the tests would wipe your dev data. A cheap guard is to add this line right after the URL.

assert TEST_DATABASE_URL.database != os.environ["POSTGRES_DB"]

# "Test DB must differ from dev DB"

test_engine = create_engine(TEST_DATABASE_URL)
TestSessionLocal = sessionmaker(bind=test_engine)


@pytest.fixture()
def client():
    Base.metadata.create_all(test_engine)

    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(test_engine)