import pytest

from lcr.stats import PatternStat, pattern_stats
from lcr.models import Problem


def test_pattern_stats_empty_dictionary_returns_empty_list():
    assert pattern_stats({}) == []


def test_pattern_stats_one_problem_one_pattern():
    problem = Problem(1, "problem", ["a"])
    problems = {problem.number: problem}

    assert pattern_stats(problems) == [PatternStat("a", 1, 2.5)]


def test_pattern_stats_one_problem_a_few_patterns():
    problem = Problem(1, "problem", ["a", "b", "c"])
    problems = {problem.number: problem}

    stats = pattern_stats(problems)

    assert {"a", "b", "c"} == {s.pattern for s in stats}
    assert all(s.count == 1 for s in stats)


def test_pattern_stats_a_few_problems_one_pattern():
    problem_1 = Problem(1, "problem_1", ["a"], ease_factor=2.25)
    problem_2 = Problem(2, "problem_2", ["a"], ease_factor=2.7)
    problem_3 = Problem(3, "problem_3", ["a"], ease_factor=2.3)
    problem_4 = Problem(4, "problem_4", ["a"], ease_factor=2)
    problems = {
        problem_1.number: problem_1,
        problem_2.number: problem_2,
        problem_3.number: problem_3,
        problem_4.number: problem_4
    }

    stats = pattern_stats(problems)

    assert stats[0].pattern == "a"
    assert stats[0].count == 4
    assert stats[0].average_ease == pytest.approx(2.3125)


def test_pattern_stats_sorts_by_lowest_average_first():
    problem_1 = Problem(1, "problem_1", ["a", "b"], ease_factor=2.5)
    problem_2 = Problem(2, "problem_2", ["b"], ease_factor=1.8)
    problem_3 = Problem(3, "problem_3", ["a"], ease_factor=2.8)
    problem_4 = Problem(4, "problem_4", ["c"], ease_factor=2.5)
    problems = {
        problem_1.number: problem_1,
        problem_2.number: problem_2,
        problem_3.number: problem_3,
        problem_4.number: problem_4
    }

    stats = pattern_stats(problems)

    assert stats[0].pattern == "b"
    assert stats[0].count == 2
    assert stats[0].average_ease == pytest.approx(2.15)
    assert stats[1].pattern == "c"
    assert stats[1].count == 1
    assert stats[1].average_ease == pytest.approx(2.5)
    assert stats[2].pattern == "a"
    assert stats[2].count == 2
    assert stats[2].average_ease == pytest.approx(2.65)


def test_pattern_stats_equal_average_sorted_by_count():
    problem_1 = Problem(1, "problem_1", ["a"])
    problem_2 = Problem(2, "problem_2", ["b"])
    problem_3 = Problem(3, "problem_3", ["b", "c"])
    problem_4 = Problem(4, "problem_4", ["b", "c"])
    problems = {
        problem_1.number: problem_1,
        problem_2.number: problem_2,
        problem_3.number: problem_3,
        problem_4.number: problem_4
    }

    stats = [
        PatternStat("b", 3, 2.5),
        PatternStat("c", 2, 2.5),
        PatternStat("a", 1, 2.5)
    ]

    assert stats == pattern_stats(problems)