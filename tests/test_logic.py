"""Tests for everything that does not need a GPU. Run: pytest -q"""
import pandas as pd
import pytest

from src import analysis, error_tagging, make_blind_sets, overlap_check, prepare_parallel, warnings_check
from src.common import EN, LUG, ERROR_COLS, RATING_COLS, load_yaml, write_csv, write_xlsx
from src.pipelines import PIPELINES

CFG = load_yaml("settings.yaml")
P = load_yaml("prompts.yaml")


class FakeTr:
    def __init__(self):
        self.calls = []

    def translate(self, text, src=EN, tgt=LUG):
        self.calls.append((text, src, tgt))
        return f"LUG[{text}]"


class FakeGen:
    def __init__(self):
        self.calls = []

    def chat(self, system, user):
        self.calls.append(user)
        return "SIMPLE"


# ---------- pipelines: the ORDER of steps is the whole experiment ----------
def test_T_translates_only():
    tr, gen = FakeTr(), FakeGen()
    out, mid = PIPELINES["T"]("hello", tr, gen, P)
    assert out == "LUG[hello]" and mid == "" and gen.calls == []


def test_A_one_step_with_rules_and_text():
    tr, gen = FakeTr(), FakeGen()
    out, _ = PIPELINES["A"]("hello", tr, gen, P)
    assert out == "SIMPLE" and tr.calls == []
    assert "hello" in gen.calls[0] and "Luganda" in gen.calls[0] and "short sentences" in gen.calls[0]


def test_B_translates_then_simplifies_the_luganda():
    tr, gen = FakeTr(), FakeGen()
    out, mid = PIPELINES["B"]("hello", tr, gen, P)
    assert mid == "LUG[hello]" and out == "SIMPLE"
    assert "LUG[hello]" in gen.calls[0]


def test_C_simplifies_then_translates_the_simple_english():
    tr, gen = FakeTr(), FakeGen()
    out, mid = PIPELINES["C"]("hello", tr, gen, P)
    assert mid == "SIMPLE" and out == "LUG[SIMPLE]"
    assert tr.calls == [("SIMPLE", EN, LUG)]


def test_same_rules_in_every_simplifying_prompt():
    rules = P["rules"].strip()
    assert all(rules in P["tasks"][k].format(rules=rules, text="x") for k in "ABC")


# ---------- blind sets ----------
def make_outputs():
    rows = []
    for i in range(12):
        t = "ai" if i < 8 else "everyday"
        for p in ["A", "B", "C"]:
            rows.append({"text_id": f"T{i:02d}", "type": t, "pipeline": p, "phase": "1",
                         "source": f"English {i}", "intermediate": "", "output": f"{p}-out-{i}"})
    return pd.DataFrame(rows)


def test_blind_sheet_hides_pipeline_and_key_maps_back():
    o = make_outputs()
    ids = make_blind_sets.pick_text_ids(o, 6, seed=1)
    assert len(ids) == 6
    assert sum(o[o.text_id.isin(ids)].drop_duplicates("text_id")["type"] == "ai") == 4  # 2:1 kept
    sheet, key = make_blind_sets.build_blind_set(o, ids, seed=1)
    assert len(sheet) == 18
    assert {"pipeline", "text_id", "type"}.isdisjoint(sheet.columns)
    joined = sheet.merge(key, on="blind_id")
    for _, r in joined.iterrows():  # output text still belongs to the pipeline the key says
        assert r["luganda_output"].startswith(r["pipeline"])
    again, _ = make_blind_sets.build_blind_set(o, ids, seed=1)
    assert again["blind_id"].tolist() == sheet["blind_id"].tolist()  # repeatable


# ---------- error tagging hints ----------
def test_auto_hints_find_missing_terms_names_numbers():
    gl = error_tagging.load_glossary(pd.DataFrame(
        {"term_en": ["data", "internet"], "luganda": ["ebikwata; data", "omukutu"], "notes": ["", ""]}))
    src = "Yesterday Sarah saw 1,000 pieces of data on the internet."
    h = error_tagging.auto_hints(src, "Omukutu gulimu ebikwata 1000", gl)
    assert h["auto_missing_terms"] == ""            # both found
    assert "Sarah" in h["auto_missing_names"]        # name lost (names at sentence start are not detected)
    assert h["auto_missing_numbers"] == ""           # 1,000 == 1000
    h2 = error_tagging.auto_hints(src, "Sarah yalaba ebintu", gl)
    assert "data" in h2["auto_missing_terms"] and "internet" in h2["auto_missing_terms"]
    assert "1000" in h2["auto_missing_numbers"]


def test_glossary_rows_without_luganda_are_skipped():
    gl = error_tagging.load_glossary(pd.DataFrame({"term_en": ["AI"], "luganda": [""], "notes": [""]}))
    assert gl == []


# ---------- overlap ----------
def test_overlap_removes_test_sentences_and_keeps_others():
    tests = ["A computer is a machine that follows instructions to process data."]
    df = pd.DataFrame({"en": ["A computer is a machine that follows instructions to process data.",
                              "The market opens early on Saturday morning today.",
                              "Thank you."],
                       "lug": ["x y z w", "a b c d e f", "q"]})
    kept, dropped = overlap_check.remove_overlap(df, ["en", "lug"], tests)
    assert len(dropped) == 1 and len(kept) == 2


def test_clean_drops_duplicates_empty_and_bad_ratio():
    raw = pd.DataFrame({"en": ["one two three four", "one two three four", "", "a b c d e f g h i j", "ok fine"],
                        "lug": ["x y z w", "x y z w", "x y", "x y", "ok fine"]})
    c = prepare_parallel.clean(raw)
    assert len(c) == 2  # first pair (deduped) and the last ('ok fine')
    tr, va = prepare_parallel.split(pd.concat([c] * 50, ignore_index=True), seed=1)
    assert len(tr) + len(va) == 100


# ---------- warnings ----------
def test_warning_flags():
    row = {"text_id": "1", "pipeline": "B", "source": "There are 5 cats and 3 dogs in the house today.",
           "output": "ekyo ekyo ekyo ekyo ekyo", "back_translation": ""}
    f = warnings_check.flag_row(pd.Series(row), CFG)
    assert f["repeat_loop"] and f["missing_numbers"] and not f["length_ratio"]
    short = warnings_check.flag_row(pd.Series({**row, "output": "ekyo kimu"}), CFG)
    assert short["length_ratio"]  # 2 words vs 11 words
    ok ={**row, "output": "Waliwo ensolo 5 ne 3 mu nnyumba leero ddala bulungi"}
    f2 = warnings_check.flag_row(pd.Series(ok), CFG)
    assert not f2["repeat_loop"] and not f2["missing_numbers"] and not f2["empty"]


# ---------- analysis end to end ----------
def build_fake_project(root):
    o = make_outputs()
    ids = make_blind_sets.pick_text_ids(o, 6, seed=1)
    sheet, key = make_blind_sets.build_blind_set(o, ids, seed=1)
    write_csv(key, root / "ratings/answer_key/phase1_answer_key.csv")
    for reader, bias in (("reader1", 0), ("reader2", 1)):
        s = sheet.copy()
        for c in RATING_COLS:
            s[c] = [min(5, 2 + (i % 3) + bias) for i in range(len(s))]
        write_xlsx(s, root / f"ratings/completed/phase1_{reader}.xlsx")
    tag = error_tagging.build_sheet(o, pd.DataFrame({"term_en": [], "luganda": [], "notes": []}))
    for c in ERROR_COLS:
        tag[c] = 0
    tag.loc[tag.pipeline == "B", "term_trans"] = 2   # 2 translation errors per B output (12 outputs)
    tag.loc[tag.pipeline == "A", "term_simp"] = 1    # 1 simplification error per A output
    write_xlsx(tag, root / "ratings/error_tagging/phase1_tagging.xlsx")


def test_analysis_tables_and_gate(tmp_path):
    (tmp_path / "ratings/answer_key").mkdir(parents=True)
    (tmp_path / "ratings/completed").mkdir(parents=True)
    (tmp_path / "ratings/error_tagging").mkdir(parents=True)
    build_fake_project(tmp_path)
    r = analysis.load_ratings(["phase1"], tmp_path)
    e = analysis.load_errors(["phase1"], tmp_path)
    assert len(r) == 36 and set(r["reader"]) == {"reader1", "reader2"}
    m = analysis.mean_ratings(r)
    assert {"A", "B", "C"} == set(m["pipeline"]) and "all" in set(m["type"])
    ag = analysis.agreement(r)
    assert len(ag) == 3 and ag["within_1"].min() == 1.0
    es = analysis.error_summary(e).set_index("pipeline")
    assert es.loc["B", "errors_trans"] == 24 and es.loc["A", "errors_simp"] == 12
    assert es.loc["B", "share_from_translation"] == 1.0

    with pytest.raises(SystemExit):  # gate refuses to run until the numbers are filled in
        analysis.gate(r, e, {"translation_error_share_min": None})
    g = {"translation_error_share_min": 0.5, "pipeline_A_fluency_min": 1.0,
         "pipeline_A_meaning_min": 1.0, "simplification_error_share_min": 0.9}
    res = analysis.gate(r, e, g)
    assert bool(res["criterion_1_translation_errors"])
    assert res["simplification_error_share_A_B"] == 0.333  # A: 12 simp, B: 24 trans -> 12/36


def test_phase_comparison():
    rows = []
    for t in ["a", "b", "c"]:
        for cond, score in (("B", 3), ("B+", 4)):
            rows.append({"set": "phase2", "pipeline": cond, "text_id": t, "reader": "r1", "blind_id": f"{t}{cond}",
                         "type": "ai", **{c: score for c in RATING_COLS}})
    pc = analysis.phase_comparison(pd.DataFrame(rows))
    assert pc.loc[0, "fluency_change"] == 1.0 and pc.loc[0, "n_texts"] == 3


# ---------- pilot / test separation ----------
def _cfg(tmp):
    return {"paths": {"texts": "texts.csv", "pilot_texts": "pilot.csv", "glossary": "g.csv", "pairs": "p.csv"}}


def _write(tmp, name, text):
    (tmp / name).write_text(text, encoding="utf-8")


def _base_files(tmp):
    _write(tmp, "g.csv", "term_en,luganda,notes\n")
    _write(tmp, "p.csv", "pair_id,type,english_source,luganda_simple,checked_by_speaker\n")


def test_validate_flags_pilot_text_inside_test_set(tmp_path):
    from src import validate_data
    _base_files(tmp_path)
    same = "A computer is a machine that follows instructions to do useful work for people every day."
    _write(tmp_path, "texts.csv", f'id,type,topic,text\nAI01,ai,x,"{same}"\n')
    _write(tmp_path, "pilot.csv", f'id,type,topic,text\nP_AI01,ai,x,"{same}"\n')
    errors, _ = validate_data.validate(_cfg(tmp_path), tmp_path)
    assert any("overlaps a test text" in e for e in errors)


def test_validate_flags_shared_ids_and_leftover_pilot_rows(tmp_path):
    from src import validate_data
    _base_files(tmp_path)
    _write(tmp_path, "texts.csv", 'id,type,topic,pilot,text\nAI01,ai,x,1,"Data is facts we keep."\n')
    _write(tmp_path, "pilot.csv", 'id,type,topic,text\nAI01,ai,y,"The market opens early on Saturday morning today."\n')
    errors, _ = validate_data.validate(_cfg(tmp_path), tmp_path)
    assert any("pilot rows" in e for e in errors)
    assert any("BOTH pilot and test" in e for e in errors)


def test_validate_clean_split_has_no_errors(tmp_path):
    from src import validate_data
    _base_files(tmp_path)
    _write(tmp_path, "texts.csv", 'id,type,topic,text\nAI01,ai,x,"Data is facts we keep about things around us."\n')
    _write(tmp_path, "pilot.csv", 'id,type,topic,text\nP_AI01,ai,y,"The market opens early on Saturday morning today."\n')
    errors, _ = validate_data.validate(_cfg(tmp_path), tmp_path)
    assert errors == []


def test_migrate_pilot_moves_rows_and_prefixes_ids():
    from src import migrate_pilot
    df = pd.DataFrame({"id": ["AI01", "AI02", "EV01"], "type": ["ai", "ai", "everyday"], "topic": ["a", "b", "c"],
                       "pilot": ["1", "0", "1"], "text": ["t1", "t2", "t3"]})
    rest, pilot = migrate_pilot.migrate(df)
    assert pilot["id"].tolist() == ["P_AI01", "P_EV01"] and list(pilot.columns) == ["id", "type", "topic", "text"]
    assert rest["id"].tolist() == ["AI02"] and "pilot" not in rest.columns
    rest2, none = migrate_pilot.migrate(rest)   # running again changes nothing
    assert none is None and rest2["id"].tolist() == ["AI02"]


def test_prompts_carry_the_new_rules():
    rules = P["rules"]
    assert "info" in rules and "Write only the answer" in rules
    for k in "AB":
        assert "Swahili" in P["tasks"][k]
