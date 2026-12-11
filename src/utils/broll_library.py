"""Reusable CarsBG11 real B-roll library index reader and Resolve bin importer."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

DEFAULT_BROLLS_DIR = Path(os.environ.get("CARSBG_BROLLS_DIR", r"M:\Brolls"))
MEDIA_EXTENSIONS = {".mp4", ".mov", ".mkv", ".mxf", ".png", ".jpg", ".jpeg", ".mp3", ".wav"}


class BrollLibraryError(ValueError):
    """Raised when the reusable B-roll library index cannot be read or filtered."""


def resolve_library_dir(library_dir: Optional[str] = None) -> Path:
    root = Path(library_dir) if library_dir else DEFAULT_BROLLS_DIR
    return root


def load_library_index(library_dir: Optional[str] = None) -> Dict[str, Any]:
    root = resolve_library_dir(library_dir)
    index_path = root / "INDEX.json"
    if not index_path.is_file():
        raise BrollLibraryError(
            f"Reusable B-roll index not found: {index_path}. "
            "Run collect-brolls.ts to build M:\\Brolls\\INDEX.json."
        )
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise BrollLibraryError(f"Failed to read {index_path}: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("files"), list):
        raise BrollLibraryError(f"Invalid B-roll index structure in {index_path}")
    return payload


def filter_library_items(
    index: Dict[str, Any],
    *,
    real_only: bool = True,
    category: Optional[str] = None,
    query: Optional[str] = None,
    orientation: Optional[str] = None,
    media_only: bool = True,
    require_exists: bool = False,
) -> List[Dict[str, Any]]:
    cat_needle = (category or "").strip().lower()
    query_terms = [t for t in (query or "").strip().lower().split() if t]
    orient_needle = (orientation or "").strip().lower()
    matched: List[Dict[str, Any]] = []

    for row in index.get("files") or []:
        if not isinstance(row, dict):
            continue
        dest = str(row.get("dest") or "")
        if not dest:
            continue
        if real_only and not row.get("realFootage"):
            continue
        if media_only and Path(dest).suffix.lower() not in MEDIA_EXTENSIONS:
            continue
        row_cat = str(row.get("category") or "")
        if cat_needle and cat_needle not in row_cat.lower():
            continue
        if orient_needle and str(row.get("orientation") or "").lower() != orient_needle:
            continue
        if query_terms:
            hay = " ".join([
                row_cat,
                dest,
                str(row.get("description") or ""),
                " ".join(str(tag) for tag in (row.get("tags") or [])),
            ]).lower()
            if not all(term in hay for term in query_terms):
                continue
        if require_exists and not Path(dest).is_file():
            continue
        matched.append(row)
    return matched


def group_items_by_bin(
    items: Iterable[Dict[str, Any]],
    *,
    root_bin: str = "B-Rolls",
) -> Dict[str, List[Dict[str, Any]]]:
    base = root_bin.strip("/") or "B-Rolls"
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for row in items:
        cat = str(row.get("category") or "misc").strip("/")
        bin_path = f"{base}/{cat}"
        grouped.setdefault(bin_path, []).append(row)
    return grouped


def _ensure_bin(
    media_pool_call: Callable[[str, Dict[str, Any]], Dict[str, Any]],
    bin_path: str,
) -> None:
    parts = [part for part in bin_path.strip("/").split("/") if part and part != "Master"]
    parent = ""
    for part in parts:
        target = f"{parent}/{part}" if parent else part
        probe = media_pool_call("set_current_folder", {"path": target})
        if probe.get("error") or probe.get("success") is False:
            params: Dict[str, Any] = {"name": part}
            if parent:
                params["parent_path"] = parent
            created = media_pool_call("add_subfolder", params)
            if created.get("error") or created.get("success") is False:
                raise BrollLibraryError(f"Could not create Media Pool bin '{target}': {created}")
        parent = target


def import_library_to_resolve(
    items: List[Dict[str, Any]],
    *,
    root_bin: str = "B-Rolls",
    apply: bool = False,
    media_pool_call: Optional[Callable[[str, Dict[str, Any]], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    grouped = group_items_by_bin(items, root_bin=root_bin)
    plan = [
        {
            "target_folder": bin_path,
            "count": len(rows),
            "paths": [str(r["dest"]) for r in rows],
        }
        for bin_path, rows in grouped.items()
    ]
    if not apply:
        return {
            "success": True,
            "applied": False,
            "dry_run": True,
            "total_clips": len(items),
            "bins": plan,
            "source_media_modified": False,
        }
    if media_pool_call is None:
        raise BrollLibraryError("Resolve media_pool dispatcher is required when --apply is set")

    imported_bins: List[Dict[str, Any]] = []
    total_imported = 0
    for entry in plan:
        target = entry["target_folder"]
        paths = entry["paths"]
        _ensure_bin(media_pool_call, target)
        res = media_pool_call(
            "safe_import_media",
            {"paths": paths, "target_folder": target, "dry_run": False},
        )
        if res.get("error") or res.get("success") is False:
            raise BrollLibraryError(f"Import into '{target}' failed: {res}")
        count = int(res.get("imported") or len(res.get("clips") or []))
        total_imported += count
        imported_bins.append({
            "target_folder": target,
            "requested": len(paths),
            "imported": count,
            "clips": res.get("clips") or [],
        })

    return {
        "success": True,
        "applied": True,
        "dry_run": False,
        "total_requested": len(items),
        "total_imported": total_imported,
        "bins": imported_bins,
        "source_media_modified": False,
    }
