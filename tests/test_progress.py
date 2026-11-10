"""Progress is stored on the device and never breaks the app when it is missing."""
from __future__ import annotations

import json

from src.progress import load

EMPTY = {"completed": [], "last_module": ""}


def test_missing_file_is_empty(tmp_path):
    assert load(tmp_path / "progress.json") == EMPTY


def test_corrupt_file_is_empty(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text("{not json", encoding="utf-8")
    assert load(path) == EMPTY


def test_wrong_shapes_fall_back_to_empty(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text(json.dumps(["m1_l1"]), encoding="utf-8")
    assert load(path) == EMPTY

    path.write_text(json.dumps({"completed": "m1_l1", "last_module": 3}), encoding="utf-8")
    assert load(path) == EMPTY


def test_valid_progress_is_read_and_cleaned(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text(
        json.dumps({"completed": ["m1_l1", "", 7, "m1_l2"], "last_module": "m1"}),
        encoding="utf-8",
    )
    assert load(path) == {"completed": ["m1_l1", "m1_l2"], "last_module": "m1"}
