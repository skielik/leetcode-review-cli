# lcr — LeetCode Review CLI

[![CI](https://github.com/skielik/leetcode-review-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/skielik/leetcode-review-cli/actions/workflows/ci.yml)

A command-line tool for spaced repetition of solved LeetCode problems.

## Why?

Everyone preparing for SWE interviews solves LeetCode problems, but solving new problems alone doesn't help you remember the patterns behind them. `lcr` schedules solved problems for review using spaced repetition (the SM-2 algorithm): each problem comes back after growing intervals (1 day, 6 days, then longer), and the worse you recall it, the sooner it returns. You add problems as you solve them, and `lcr` tells you what to review each day.

## Installation

Requires Python 3.10+.

```bash
git clone https://github.com/skielik/leetcode-review-cli.git
cd leetcode-review-cli
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

The `lcr` command is now available while the virtual environment is active.

## Usage

Add a problem you just solved. `--grade` is how well you solved it, from 0 to 5 (see [Grade scale](#grade-scale)):

```bash
lcr add 1431 "Kids With the Greatest Number of Candies" --patterns array "brute force" --grade 4
```

```text
Added 1431 Kids With the Greatest Number of Candies. Next review: 2026-12-08.
```

See which problems are due today, most overdue first:

```bash
lcr today
```

```text
|#  |Title                     |Days overdue|
|151|Reverse Words in a String |           1|
|345|Reverse Vowels of a String|           0|
```

Review a problem and grade how well you recalled it:

```bash
lcr review 151 --grade 4
```

```text
Reviewed 151 Reverse Words in a String. Next review in 6 day(s) (2026-12-13)
```

See average ease per pattern, weakest first:

```bash
lcr stats
```

```text
|Pattern            |Problems|Avg ease|
|manual split       |       1|    2.36|
|strings            |       2|    2.48|
|array              |       2|    2.50|
|greedy             |       1|    2.50|
|brute force        |       1|    2.50|
|collect and reverse|       1|    2.60|
```

## Grade scale

| Grade | Meaning |
|---|---|
| 5 | Solved it cleanly and quickly; can explain why it works |
| 4 | Solved it, but with pauses or small doubts |
| 3 | Solved it with real effort or a minor mistake |
| 2 | Needed a hint |
| 1 | Looked at the solution, but understood it |
| 0 | Couldn't solve it, even with a hint |

A grade of 3 or higher counts as a success.

## How scheduling works

Each problem has an **ease factor** (starts at 2.5) that reflects how easy the problem is for you, and an **interval**, the number of days until the next review.

- After a success, the interval grows based on how many successful reviews in a row you have: 1 day → 6 days → `round(interval × ease)` (e.g. 6 × 2.5 = 15 days).
- After a failure, the streak resets and the problem comes back the next day.
- Every grade also changes the ease factor, which never drops below 1.3:

| Grade | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|
| Ease change | +0.10 | 0 | −0.14 | −0.32 | −0.54 | −0.80 |

So the harder a problem is for you, the lower its ease and the more often it comes back.

### Deviation from SM-2

In the original SM-2, a failed review resets the streak but leaves the ease factor unchanged. In `lcr`, failures lower the ease factor too, for two reasons:

- problems you keep failing get shorter intervals, so you see them more often until they stick;
- failures show up in `lcr stats`; otherwise a problem you failed three times would look the same as a new one.

### Limitations

- **Slow recovery ("ease hell").** Ease only goes up with a grade of 5, by 0.10 at a time. Two failures can drop it from 2.5 to the 1.3 minimum, and it then takes 12 perfect reviews in a row to get back to 2.5.
- **Early reviews.** Reviewing a problem before it's due still multiplies the interval as if the full interval had passed.

[FSRS](https://github.com/open-spaced-repetition/fsrs4anki) is a modern alternative: instead of fixed rules, it models memory (stability, difficulty, probability of recall) and fits its parameters to your review history.

## Data storage

Problems are stored as plain JSON in `~/.lcr/problems.json`, outside the repository. Use `--data-file` to work with a different file:

```bash
lcr --data-file /tmp/demo.json today
```

## Development

```bash
pip install -e ".[dev]"   # editable install + pytest and ruff
python3 -m pytest          # run the tests
ruff format . && ruff check .   # format and lint
```

## Future ideas

- **Pattern-based review.** Repeating the exact same problem can turn into memorizing its solution. Instead, `lcr` could pick a different problem from your weakest pattern, so you practice the idea rather than the answer.
- **Review history.** Store every grade, not just the current ease factor, to show progress over time.
- **FSRS** as an alternative scheduler.

## License

[MIT](LICENSE)