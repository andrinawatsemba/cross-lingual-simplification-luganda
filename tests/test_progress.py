"""Progress is stored on the device and never breaks the app when it is missing."""
from __future__ import annotations

import json

from src.progress import clear, load, save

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


def test_save_then_load_round_trip(tmp_path):
    path = tmp_path / "progress.json"
    save(["m1_l2", "m1_l1", "m1_l1"], last_module="m1", path=path)
    assert load(path) == {"completed": ["m1_l1", "m1_l2"], "last_module": "m1"}


def test_save_keeps_only_real_ids(tmp_path):
    path = tmp_path / "progress.json"
    save(["m1_l1", "", None], path=path)
    assert load(path) == {"completed": ["m1_l1"], "last_module": ""}


def test_clear_removes_the_file(tmp_path):
    path = tmp_path / "progress.json"
    save(["m1_l1"], last_module="m1", path=path)
    clear(path)
    assert not path.exists()
    assert load(path) == EMPTY


def test_clear_without_a_file_is_safe(tmp_path):
    clear(tmp_path / "progress.json")
