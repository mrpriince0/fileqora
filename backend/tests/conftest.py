import io
import time

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture(scope="session")
def client(tmp_path_factory):
    settings = Settings(storage_dir=tmp_path_factory.mktemp("jobs"), rate_limit_per_minute=10_000,
                        max_file_mb=5, max_total_mb=8)
    with TestClient(create_app(settings)) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def run(client):
    def _run(slug, files, options="{}", expect="done"):
        payload = [("files", (name, io.BytesIO(data), "application/octet-stream")) for name, data in files]
        response = client.post(f"/api/v1/tools/{slug}", files=payload, data={"options": options})
        if expect == "rejected":
            assert response.status_code in (413, 422), response.text
            return response.json()["detail"]
        assert response.status_code == 202, response.text
        job = response.json()
        url, params = f"/api/v1/jobs/{job['job_id']}", {"token": job["token"]}
        for _ in range(600):
            status = client.get(url, params=params).json()
            if status["status"] in ("done", "failed"):
                break
            time.sleep(0.2)
        assert status["status"] == expect, status
        if expect == "failed":
            return status["error"]
        download = client.get(url + "/download", params=params)
        assert download.status_code == 200
        return status["filename"], download.content
    return _run
