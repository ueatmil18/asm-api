from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from asm_api.config import load_settings
from asm_api.main import create_app


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    app = create_app(load_settings(tmp_path))
    return TestClient(app)


@pytest.fixture()
def sample_image(tmp_path: Path) -> Path:
    image_path = tmp_path / "sample.img"
    package_offset = 4096
    zip_payload = _build_zip_payload()
    image_path.write_bytes((b"RetroArch" + (b"\x00" * (package_offset - 9))) + zip_payload)
    return image_path


def test_health(client: TestClient, tmp_path: Path) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["engine"] == "asm_core.Image"
    assert Path(payload["exports_dir"]).exists()


def test_health_get_includes_cors_headers(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": "http://127.0.0.1:5173"})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert "Vary" in response.headers


def test_health_options_preflight_succeeds(client: TestClient) -> None:
    response = client.options(
        "/health",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert "GET" in response.headers["access-control-allow-methods"]
    assert "POST" in response.headers["access-control-allow-methods"]
    assert "OPTIONS" in response.headers["access-control-allow-methods"]


def test_inspect(client: TestClient, sample_image: Path) -> None:
    response = client.post(
        "/inspect",
        json={"image_path": str(sample_image), "include_sha256": False},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["read_only"] is True
    assert payload["image_info"]["path"] == str(sample_image.resolve())
    assert payload["inspection"]["read_only_warning"] == "modo solo lectura"


def test_storage_map(client: TestClient, sample_image: Path) -> None:
    response = client.post(
        "/storage-map",
        json={"image_path": str(sample_image), "mode": "quick", "block_size_bytes": 1024},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["storage_map"]["mode"] == "quick"
    assert len(payload["storage_map"]["blocks"]) > 0


def test_roms(client: TestClient, sample_image: Path) -> None:
    image_size = sample_image.stat().st_size
    response = client.post(
        "/roms",
        json={
            "image_path": str(sample_image),
            "ranges": [{"start": 4096, "end": image_size}],
            "block_size": 1024,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    names = [entry["name"] for entry in payload["roms"]["classified_entries"]]
    assert "roms/mario.nes" in names


def test_extract_writes_only_inside_exports(client: TestClient, sample_image: Path, tmp_path: Path) -> None:
    image_size = sample_image.stat().st_size
    response = client.post(
        "/extract",
        json={
            "image_path": str(sample_image),
            "name": "mario.nes",
            "export_subdir": "../../outside/roms",
            "start_offset": 4096,
            "end_offset": image_size,
            "block_size": 1024,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    extracted_path = Path(payload["result"]["extracted_path"])
    exports_root = tmp_path / "exports"
    assert extracted_path.is_file()
    assert exports_root in extracted_path.parents
    assert extracted_path.read_bytes() == b"NES\x1Arom"
    assert payload["result"]["verified"] is True


def _build_zip_payload() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_STORED) as archive:
        archive.writestr("roms/mario.nes", b"NES\x1Arom")
        archive.writestr("config/retroarch.cfg", b"video=true")
    return buffer.getvalue()
