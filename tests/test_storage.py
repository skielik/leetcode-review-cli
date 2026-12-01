from datetime import date
import json

from lcr.models import Problem
from lcr.storage import save, load


def test_save_load_round_trip(tmp_path):
    file = tmp_path / "test_problems.json"
    problems = {
        1: Problem(1, "Problem_1", ["Pattern_1", "Pattern_2"], next_review=date(2026, 11, 2)),
        2: Problem(2, "Problem_2", ["Pattern_2"], next_review=date(2026, 11, 3)),
        3: Problem(3, "Problem_3", ["Pattern_1", "Pattern_3"], next_review=date(2026, 11, 10))
    }

    save(problems, file)

    assert load(file) == problems


def test_load_missing_file_returns_empty_dict(tmp_path):
    file = tmp_path / "test_problems.json"

    assert load(file) == {}


def test_save_creates_missing_directories(tmp_path):
    file = tmp_path / "a" / "b" / "test_problems.json"
    problems = {
        1: Problem(1, "Problem_1", ["Pattern_1"])
    }

    save(problems, file)

    assert file.exists()


def test_save_writes_list_with_iso_dates(tmp_path):
    file = tmp_path / "test_problems.json"
    problems = {
        1: Problem(1, "Problem_1", ["Pattern_1"], next_review=date(2026, 11, 2))
    }

    save(problems, file)

    with open(file, "r") as f:
        list_with_data = json.load(f)

    assert isinstance(list_with_data, list)
    assert isinstance(list_with_data[0], dict)
    assert list_with_data[0]['next_review'] == "2026-11-02"


def test_save_overwrites_previous_content(tmp_path):
    file = tmp_path / "test_problems.json"
    first_problems = {
        1: Problem(1, "Problem_1", ["Pattern_1", "Pattern_2"], next_review=date(2026, 11, 2)),
        2: Problem(2, "Problem_2", ["Pattern_2"], next_review=date(2026, 11, 3)),
        3: Problem(3, "Problem_3", ["Pattern_1", "Pattern_3"], next_review=date(2026, 11, 10))
    }

    save(first_problems, file)

    updated_problems = {
        4: Problem(4, "Problem_4", ["Pattern_4", "Pattern_5"], next_review=date(2026, 11, 10)),
        5: Problem(5, "Problem_5", ["Pattern_5"], next_review=date(2026, 11, 15)),
    }

    save(updated_problems, file)

    assert load(file) == updated_problems