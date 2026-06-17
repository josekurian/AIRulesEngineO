"""Data-pack registry for external catalogs and ruleset bundles."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rules_engine.catalogs.urf import validate_catalog_source


@dataclass(frozen=True)
class DataPack:
    """Installable catalog/ruleset bundle descriptor."""

    pack_id: str
    name: str
    version: str
    catalog_path: Path | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> dict[str, Any]:
        if self.catalog_path is None:
            return {"valid": True, "errors": [], "rule_count": 0}
        return validate_catalog_source(self.catalog_path).as_dict()


class DataPackRegistry:
    """In-memory expansion point for plugin-style data packs."""

    def __init__(self) -> None:
        self._packs: dict[str, DataPack] = {}

    def register(self, pack: DataPack) -> DataPack:
        if pack.pack_id in self._packs:
            raise ValueError(f"Data pack already registered: {pack.pack_id}")
        if pack.catalog_path is not None:
            report = pack.validate()
            if not report["valid"]:
                raise ValueError(f"Invalid data pack catalog: {report['errors']}")
        self._packs[pack.pack_id] = pack
        return pack

    def get(self, pack_id: str) -> DataPack | None:
        return self._packs.get(pack_id)

    def list(self) -> list[DataPack]:
        return list(self._packs.values())

    def clear(self) -> None:
        self._packs.clear()
