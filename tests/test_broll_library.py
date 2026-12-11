"""Unit tests for the reusable CarsBG11 real B-roll library helper and CLI."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.utils import broll_library


class TestBrollLibrary(unittest.TestCase):
    def _sample_index(self, root: Path) -> Path:
        real_a = root / "01-real-service-and-parts" / "service-bay.mp4"
        real_b = root / "02-real-showroom-lot-and-location" / "showroom.mp4"
        comp = root / "07-fusion-labels-and-comps" / "label.comp"
        for p in (real_a, real_b, comp):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"fake")
        payload = {
            "totalFiles": 3,
            "realFootageFiles": 2,
            "files": [
                {
                    "category": "01-real-service-and-parts",
                    "realFootage": True,
                    "dest": str(real_a),
                    "description": "SUV on hydraulic lift in service bay",
                    "tags": ["real", "service", "lift"],
                    "orientation": "horizontal",
                    "durationSec": 89.4,
                },
                {
                    "category": "02-real-showroom-lot-and-location",
                    "realFootage": True,
                    "dest": str(real_b),
                    "description": "Sofia showroom exterior sign",
                    "tags": ["real", "showroom", "sofia"],
                    "orientation": "vertical",
                    "durationSec": 165.9,
                },
                {
                    "category": "07-fusion-labels-and-comps",
                    "realFootage": False,
                    "dest": str(comp),
                    "description": "Fusion label comp",
                    "tags": ["fusion", "comp"],
                },
            ],
        }
        (root / "INDEX.json").write_text(json.dumps(payload), encoding="utf-8")
        return root

    def test_filter_real_and_query(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._sample_index(Path(tmp))
            idx = broll_library.load_library_index(str(root))
            all_real = broll_library.filter_library_items(idx, real_only=True)
            self.assertEqual(len(all_real), 2)
            service = broll_library.filter_library_items(idx, real_only=True, query="service lift")
            self.assertEqual(len(service), 1)
            self.assertIn("service-bay.mp4", service[0]["dest"])
            vert = broll_library.filter_library_items(idx, real_only=True, orientation="vertical")
            self.assertEqual(len(vert), 1)

    def test_import_dry_run_and_apply(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._sample_index(Path(tmp))
            idx = broll_library.load_library_index(str(root))
            items = broll_library.filter_library_items(idx, real_only=True)

            dry = broll_library.import_library_to_resolve(items, root_bin="B-Rolls", apply=False)
            self.assertTrue(dry["dry_run"])
            self.assertEqual(dry["total_clips"], 2)
            self.assertEqual(len(dry["bins"]), 2)

            calls = []
            existing_bins = set()

            def fake_mp(action: str, params: dict) -> dict:
                calls.append((action, params))
                if action == "set_current_folder":
                    if params["path"] in existing_bins:
                        return {"success": True}
                    return {"error": "not found"}
                if action == "add_subfolder":
                    parent = params.get("parent_path", "")
                    full = f"{parent}/{params['name']}" if parent else params["name"]
                    existing_bins.add(full)
                    return {"success": True, "name": params["name"]}
                if action == "safe_import_media":
                    return {
                        "success": True,
                        "imported": len(params["paths"]),
                        "clips": [{"name": Path(p).name, "id": "id"} for p in params["paths"]],
                    }
                return {"error": f"unexpected {action}"}

            applied = broll_library.import_library_to_resolve(
                items, root_bin="B-Rolls", apply=True, media_pool_call=fake_mp
            )
            self.assertTrue(applied["applied"])
            self.assertEqual(applied["total_imported"], 2)
            self.assertIn("B-Rolls/01-real-service-and-parts", existing_bins)
            self.assertIn("B-Rolls/02-real-showroom-lot-and-location", existing_bins)


if __name__ == "__main__":
    unittest.main()
