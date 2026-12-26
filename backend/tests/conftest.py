import os

import pytest


# App modules create repository singletons at import time. Select the isolated
# local test backend before test modules import FastAPI routes and services.
os.environ["APP_ENV"] = "development"
os.environ["USE_SUPABASE"] = "false"


@pytest.fixture(autouse=True)
def isolated_csv_data_dir(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setenv("DATINGAPP_DATA_DIR", str(data_dir))
    monkeypatch.setenv("USE_SUPABASE", "false")
    yield data_dir
