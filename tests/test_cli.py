from datetime import date, timedelta

import pytest

from lcr.cli import main
from lcr.models import Problem
from lcr.storage import load, save


@pytest.fixture
def data_file(tmp_path):
    return tmp_path / "problems.json"


def test_add_creates_problem(data_file, capsys):
    main(
        [
            "--data-file",
            str(data_file),
            "add",
            "1",
            "Test",
            "--patterns",
            "  PatterN Test ",
            " pAttern  ",
            "--grade",
            "4",
        ]
    )

    problems = load(data_file)

    assert problems[1].number == 1
    assert problems[1].title == "Test"
    assert problems[1].patterns == ["pattern test", "pattern"]
    assert problems[1].repetitions == 1
    assert "Added" in capsys.readouterr().out


def test_add_duplicate_gives_error(data_file, capsys):
    main(
        ["--data-file", str(data_file), "add", "1", "Test", "--patterns", "pattern", "--grade", "4"]
    )
    before = load(data_file)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "--data-file",
                str(data_file),
                "add",
                "1",
                "Duplicate",
                "--patterns",
                "pattern",
                "--grade",
                "4",
            ]
        )

    assert exc_info.value.code == 2
    assert before == load(data_file)
    assert "already exists" in capsys.readouterr().err


def test_add_invalid_grade(data_file, capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "--data-file",
                str(data_file),
                "add",
                "1",
                "Test",
                "--patterns",
                "pattern",
                "--grade",
                "7",
            ]
        )

    assert exc_info.value.code == 2
    assert not data_file.exists()
    assert "grade" in capsys.readouterr().err


def test_today_file_not_exists(data_file, capsys):
    main(["--data-file", str(data_file), "today"])

    assert "No problems yet" in capsys.readouterr().out


def test_today_print_only_today_and_past_problems(data_file, capsys):
    today = date.today()

    problems = {
        1: Problem(1, "Overdue Task", ["pattern"], next_review=today - timedelta(days=2)),
        2: Problem(2, "Due Today Task", ["pattern"], next_review=today),
        3: Problem(3, "Future Task", ["pattern"], next_review=today + timedelta(days=3)),
    }

    save(problems, data_file)

    main(["--data-file", str(data_file), "today"])

    out = capsys.readouterr().out

    assert "Overdue Task" in out
    assert "Due Today Task" in out
    assert "Future Task" not in out


def test_today_only_future_problems_prints_none_due(data_file, capsys):
    today = date.today()

    problems = {
        1: Problem(1, "Task in one day", ["pattern"], next_review=today + timedelta(days=1)),
        2: Problem(2, "Task in two days", ["pattern"], next_review=today + timedelta(days=2)),
        3: Problem(3, "Task in three days", ["pattern"], next_review=today + timedelta(days=3)),
    }

    save(problems, data_file)

    main(["--data-file", str(data_file), "today"])

    assert "No problems due today" in capsys.readouterr().out


def test_review_problem_due_today(data_file, capsys):
    today = date.today()

    problems = {1: Problem(1, "Test", ["pattern"], repetitions=1, interval=1, next_review=today)}

    save(problems, data_file)

    main(["--data-file", str(data_file), "review", "1", "--grade", "4"])

    out = capsys.readouterr().out

    problems = load(data_file)

    assert "Reviewed" in out
    assert "Note" not in out
    assert problems[1].repetitions == 2


def test_review_future_problem_with_note(data_file, capsys):
    today = date.today()

    problems = {
        1: Problem(
            1, "Test", ["pattern"], repetitions=1, interval=1, next_review=today + timedelta(days=5)
        )
    }

    save(problems, data_file)

    main(["--data-file", str(data_file), "review", "1", "--grade", "4"])

    out = capsys.readouterr().out

    problems = load(data_file)

    assert "Reviewed" in out
    assert "Note" in out
    assert problems[1].repetitions == 2


def test_review_no_such_problem_error(data_file, capsys):

    problems = {1: Problem(1, "Test", ["pattern"])}

    save(problems, data_file)

    with pytest.raises(SystemExit) as exc_info:
        main(["--data-file", str(data_file), "review", "2", "--grade", "4"])

    assert exc_info.value.code == 2
    assert "does not exist" in capsys.readouterr().err
    assert load(data_file) == problems


def test_stats_sorts_correctly(data_file, capsys):
    problems = {
        1: Problem(1, "Test_1", ["two pointers"], ease_factor=2.6),
        2: Problem(2, "Test_2", ["hash map"], ease_factor=1.8),
    }

    save(problems, data_file)

    main(["--data-file", str(data_file), "stats"])

    out = capsys.readouterr().out

    assert out.index("hash map") < out.index("two pointers")
