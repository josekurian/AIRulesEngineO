"""Catalog lifecycle import and static validation utilities."""

from __future__ import annotations

import json
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from pydantic import ValidationError

from rules_engine.catalogs.urf.schema import URF_OPERATORS, UniversalRuleCatalog


@dataclass(frozen=True)
class OperatorFinding:
    """One operator discovered while scanning a catalog source."""

    operator: str
    supported: bool
    path: str


@dataclass(frozen=True)
class CatalogImportReport:
    """Result of importing and validating a catalog lifecycle source."""

    source_path: str
    format: str
    valid: bool
    rule_count: int = 0
    errors: list[str] = field(default_factory=list)
    unsupported_operators: list[OperatorFinding] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "source_path": self.source_path,
            "format": self.format,
            "valid": self.valid,
            "rule_count": self.rule_count,
            "errors": self.errors,
            "unsupported_operators": [
                {
                    "operator": finding.operator,
                    "supported": finding.supported,
                    "path": finding.path,
                }
                for finding in self.unsupported_operators
            ],
        }


def import_catalog_source(path: str | Path) -> UniversalRuleCatalog:
    """Import a JSON, Markdown, or DOCX source into a strict URF catalog model."""
    source_path = Path(path)
    payload = _catalog_payload_from_source(source_path)
    return UniversalRuleCatalog.model_validate(payload)


def validate_catalog_source(path: str | Path) -> CatalogImportReport:
    """Validate a catalog lifecycle source without raising."""
    source_path = Path(path)
    try:
        payload = _catalog_payload_from_source(source_path)
    except (OSError, ValueError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
        return CatalogImportReport(
            source_path=str(source_path),
            format=_format_for_path(source_path),
            valid=False,
            errors=[str(exc)],
        )

    unsupported = [
        finding for finding in scan_unsupported_operators(payload) if not finding.supported
    ]
    try:
        catalog = UniversalRuleCatalog.model_validate(payload)
    except (ValidationError, ValueError) as exc:
        return CatalogImportReport(
            source_path=str(source_path),
            format=_format_for_path(source_path),
            valid=False,
            errors=[str(exc)],
            unsupported_operators=unsupported,
        )

    return CatalogImportReport(
        source_path=str(source_path),
        format=_format_for_path(source_path),
        valid=not unsupported,
        rule_count=len(catalog.rules),
        errors=[] if not unsupported else ["Source contains unsupported URF operators."],
        unsupported_operators=unsupported,
    )


def scan_unsupported_operators(source: str | Path | dict[str, Any]) -> list[OperatorFinding]:
    """Scan a source or parsed payload for supported and unsupported operators."""
    if isinstance(source, dict):
        payload = source
    else:
        payload = _catalog_payload_from_source(Path(source))

    findings: list[OperatorFinding] = []
    _scan_operator_nodes(payload, "$", findings)
    return findings


def _catalog_payload_from_source(path: Path) -> dict[str, Any]:
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text())
    if path.suffix.lower() in {".md", ".markdown"}:
        return _extract_json_payload(path.read_text())
    if path.suffix.lower() == ".docx":
        return _extract_json_payload(_read_docx_text(path))
    raise ValueError(f"Unsupported catalog source format: {path.suffix or '<none>'}")


def _extract_json_payload(text: str) -> dict[str, Any]:
    candidates = _json_code_fences(text)
    if not candidates:
        candidates = _balanced_json_candidates(text)

    for candidate in candidates:
        try:
            payload = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict) and "rules" in payload:
            return payload

    raise ValueError("No URF catalog JSON object found in source.")


def _json_code_fences(text: str) -> list[str]:
    return [
        match.group(1).strip()
        for match in re.finditer(r"```(?:json)?\s*(.*?)```", text, flags=re.DOTALL | re.I)
    ]


def _balanced_json_candidates(text: str) -> list[str]:
    candidates: list[str] = []
    starts = [match.start() for match in re.finditer(r"\{\s*\"(?:version|rule_count|rules)\"", text)]
    for start in starts:
        depth = 0
        in_string = False
        escaped = False
        for index, char in enumerate(text[start:], start=start):
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    candidates.append(text[start : index + 1])
                    break
    return candidates


def _read_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml_bytes = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml_bytes)
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    return "\n".join(node.text or "" for node in root.findall(".//w:t", namespace))


def _scan_operator_nodes(value: Any, path: str, findings: list[OperatorFinding]) -> None:
    if isinstance(value, dict):
        operator = value.get("operator")
        if isinstance(operator, str):
            findings.append(
                OperatorFinding(
                    operator=operator,
                    supported=operator in URF_OPERATORS,
                    path=f"{path}.operator",
                )
            )
        for key, child in value.items():
            _scan_operator_nodes(child, f"{path}.{key}", findings)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _scan_operator_nodes(child, f"{path}[{index}]", findings)


def _format_for_path(path: Path) -> str:
    return path.suffix.lower().lstrip(".") or "unknown"
