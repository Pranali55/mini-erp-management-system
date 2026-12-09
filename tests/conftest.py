import os, tempfile
import pytest
from fastapi.testclient import TestClient

@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    # Import app after setting environment is difficult because database module may already be loaded.
    import importlib
    import app.database as database
    import app.models as models
    import app.main as main
    database.engine.dispose()
    database.DATABASE_URL = f"sqlite:///{db_file}"
    database.engine = __import__("sqlalchemy").create_engine(database.DATABASE_URL, connect_args={"check_same_thread": False}, future=True)
    database.SessionLocal = __import__("sqlalchemy").orm.sessionmaker(bind=database.engine, autoflush=False, autocommit=False, future=True)
    main.engine = database.engine
    main.Base.metadata.create_all(bind=database.engine)
    def override_get_db():
        db=database.SessionLocal()
        try: yield db
        finally: db.close()
    main.app.dependency_overrides[database.get_db] = override_get_db
    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()
