from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class RangeItem(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)


class InspectRequest(BaseModel):
    image_path: str
    include_sha256: bool = True
    max_bytes: int = Field(default=64 * 1024 * 1024, gt=0)


class InspectResponse(BaseModel):
    engine: str
    read_only: bool
    image_info: dict[str, Any]
    inspection: dict[str, Any]


class StorageMapRequest(BaseModel):
    image_path: str
    mode: Literal["quick", "full"] = "quick"
    block_size_bytes: int | None = Field(default=None, gt=0)


class StorageMapResponse(BaseModel):
    engine: str
    read_only: bool
    storage_map: dict[str, Any]


class RomsRequest(BaseModel):
    image_path: str
    ranges: list[RangeItem] | None = None
    block_size: int | None = Field(default=None, gt=0)


class RomsResponse(BaseModel):
    engine: str
    read_only: bool
    roms: dict[str, Any]


class ExtractRequest(BaseModel):
    image_path: str
    name: str = Field(min_length=1)
    export_subdir: str | None = None
    start_offset: int = Field(default=0, ge=0)
    end_offset: int | None = Field(default=None, gt=0)
    block_size: int | None = Field(default=None, gt=0)


class ExtractResponse(BaseModel):
    engine: str
    read_only: bool
    exports_dir: str
    result: dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    engine: str
    read_only_default: bool
    exports_dir: str

