from __future__ import annotations

from dataclasses import asdict
from pathlib import Path, PurePosixPath
from typing import Any

from asm_core import Image

from asm_api.config import APP_NAME, APP_VERSION, Settings
from asm_api.schemas import ExtractRequest, InspectRequest, RomsRequest, StorageMapRequest


ENGINE_NAME = "asm_core.Image"


def health(settings: Settings) -> dict[str, Any]:
    return {
        "status": "ok",
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "engine": ENGINE_NAME,
        "read_only_default": True,
        "exports_dir": str(settings.exports_dir),
    }


def inspect_image(request: InspectRequest) -> dict[str, Any]:
    image = Image.open(request.image_path)
    info = image.info(include_sha256=request.include_sha256)
    inspection = image.inspect(max_bytes=request.max_bytes)
    return {
        "engine": ENGINE_NAME,
        "read_only": image.read_only,
        "image_info": _serialize_image_info(info),
        "inspection": inspection.to_dict(),
    }


def storage_map_image(request: StorageMapRequest) -> dict[str, Any]:
    image = Image.open(request.image_path)
    kwargs: dict[str, Any] = {"mode": request.mode}
    if request.block_size_bytes is not None:
        kwargs["block_size_bytes"] = request.block_size_bytes
    report = image.storage_map(**kwargs)
    return {
        "engine": ENGINE_NAME,
        "read_only": image.read_only,
        "storage_map": report.to_dict(),
    }


def roms_from_image(request: RomsRequest) -> dict[str, Any]:
    image = Image.open(request.image_path)
    kwargs: dict[str, Any] = {}
    if request.ranges is not None:
        kwargs["ranges"] = [(item.start, item.end) for item in request.ranges]
    if request.block_size is not None:
        kwargs["block_size"] = request.block_size
    report = image.roms(**kwargs)
    return {
        "engine": ENGINE_NAME,
        "read_only": image.read_only,
        "roms": report.to_dict(),
    }


def extract_from_image(request: ExtractRequest, settings: Settings) -> dict[str, Any]:
    image = Image.open(request.image_path)
    export_dir = _resolve_export_dir(settings, request.export_subdir)
    kwargs: dict[str, Any] = {
        "name": request.name,
        "out": export_dir,
        "start_offset": request.start_offset,
    }
    if request.end_offset is not None:
        kwargs["end_offset"] = request.end_offset
    if request.block_size is not None:
        kwargs["block_size"] = request.block_size

    result = image.extract(**kwargs)
    return {
        "engine": ENGINE_NAME,
        "read_only": image.read_only,
        "exports_dir": str(settings.exports_dir),
        "result": _serialize_extraction_result(result),
    }


def _resolve_export_dir(settings: Settings, export_subdir: str | None) -> Path:
    if not export_subdir:
        settings.exports_dir.mkdir(parents=True, exist_ok=True)
        return settings.exports_dir

    safe_parts = [part for part in PurePosixPath(export_subdir).parts if part not in {"", ".", ".."}]
    export_dir = settings.exports_dir.joinpath(*safe_parts) if safe_parts else settings.exports_dir
    export_dir.mkdir(parents=True, exist_ok=True)
    return export_dir


def _serialize_image_info(info) -> dict[str, Any]:
    payload = asdict(info)
    payload["partitions"] = [
        {
            **asdict(partition),
            "size_label": partition.size_label,
        }
        for partition in info.partitions
    ]
    return payload


def _serialize_extraction_result(result) -> dict[str, Any]:
    return {
        "entry_name": result.entry_name,
        "extracted_path": str(result.extracted_path) if result.extracted_path is not None else None,
        "exported_path": str(result.exported_path) if result.exported_path is not None else None,
        "verified": result.verified,
        "verification": result.verification.to_dict() if result.verification is not None else None,
        "error": result.error,
    }

