"""Tests for the selection runner's file handling (no GPU; a fake runner)."""
import pandas as pd

from src.common import read_csv, write_csv
from src.model_selection import COLS, run_model


class FakeRunner:
    model_id = "fake/model"
    decoding = {}

    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.calls = []

    def translate(self, text):
        self.calls.append(text)
        return self.outputs.pop(0)


def _items(*ids):
    return pd.DataFrame({"id": list(ids),
                         "english": [f"text {i}" for i in ids],
                         "reference_lug": [f"ref {i}" for i in ids]})


def test_run_model_creates_missing_output_folder(tmp_path):
    out = tmp_path / "fresh" / "nested" / "nllb.csv"
    run_model("nllb", _items("S1", "S2"), out, runner=FakeRunner(["o1", "o2"]))
    assert read_csv(out)["output"].tolist() == ["o1", "o2"]


def test_empty_outputs_are_retried_on_resume(tmp_path):
    out = tmp_path / "x" / "m.csv"
    write_csv(pd.DataFrame([
        {"id": "S1", "english": "text S1", "reference_lug": "ref S1", "output": ""},
        {"id": "S2", "english": "text S2", "reference_lug": "ref S2", "output": "done"},
    ], columns=COLS), out)
    runner = FakeRunner(["new"])
    run_model("m", _items("S1", "S2"), out, runner=runner)
    got = read_csv(out).set_index("id")["output"].to_dict()
    assert got == {"S1": "new", "S2": "done"}
    assert runner.calls == ["text S1"]


def test_warns_when_more_than_a_tenth_of_outputs_are_empty(tmp_path, capsys):
    run_model("m", _items("S1", "S2", "S3"),
              tmp_path / "w" / "m.csv", runner=FakeRunner(["", "", ""]))
    out = capsys.readouterr().out
    assert "WARNING" in out and "empty" in out and "3/3" in out


def test_no_warning_when_few_outputs_are_empty(tmp_path, capsys):
    ids = [f"S{i:02d}" for i in range(1, 21)]
    run_model("m", _items(*ids), tmp_path / "w" / "m.csv",
              runner=FakeRunner([""] + [f"o{i}" for i in range(2, 21)]))
    out = capsys.readouterr().out
    assert "outputs are empty" not in out
