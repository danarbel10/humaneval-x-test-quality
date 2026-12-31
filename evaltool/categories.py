"""Input categories for each selected problem, taken from its prompt.

Each entry is (kind, label, function that says if an input belongs to it).
kind is one of: normal, boundary, empty, invalid, large.
"""
import re


def _overlap(a, b):
    return min(a[1], b[1]) - max(a[0], b[0])


def _is_prime(n):
    return n > 1 and all(n % i for i in range(2, n))


def _parts(date):
    """(month, day) if the date has the format mm-dd-yyyy, otherwise None."""
    ok = re.fullmatch(r"(\d\d)-(\d\d)-\d{4}", date)
    return (int(ok.group(1)), int(ok.group(2))) if ok else None


def _date(check):
    return lambda date: _parts(date) is not None and check(*_parts(date))


def _has_triple(numbers):
    return any(numbers.count(n) > 2 for n in numbers)


def _is_nested(text):
    return re.search(r"\[.*\[.*\].*\]", text) is not None


CATEGORIES = {
    "Java/163": [
        ("normal", "a < b", lambda a, b: a < b),
        ("normal", "a > b (reversed)", lambda a, b: a > b),
        ("boundary", "a = b", lambda a, b: a == b),
        ("boundary", "range ends below 8", lambda a, b: max(a, b) < 8),
        ("boundary", "even start 4, 6 or 8", lambda a, b: min(a, b) in (4, 6, 8)),
        ("boundary", "odd start 3, 5 or 7", lambda a, b: min(a, b) in (3, 5, 7)),
        ("empty", "no even digit in the range", lambda a, b: min(a, b) > 8 or max(a, b) < 2),
        ("large", "a value above 100", lambda a, b: max(a, b) > 100),
    ],
    "Java/126": [
        ("empty", "empty list", lambda x: not x),
        ("boundary", "one element", lambda x: len(x) == 1),
        ("normal", "sorted, no duplicates", lambda x: len(x) > 1 and x == sorted(set(x))),
        ("normal", "not sorted", lambda x: x != sorted(x)),
        ("boundary", "number appears twice", lambda x: any(x.count(n) == 2 for n in x)),
        ("boundary", "triple in the middle",
         lambda x: _has_triple(x) and x.count(x[0]) < 3 and x.count(x[-1]) < 3),
        ("boundary", "triple at the start", lambda x: bool(x) and x.count(x[0]) > 2),
        ("boundary", "triple at the end", lambda x: bool(x) and x.count(x[-1]) > 2),
        ("large", "a value above 127", lambda x: any(n > 127 for n in x)),
    ],
    "Java/127": [
        ("empty", "no overlap", lambda a, b: _overlap(a, b) < 0),
        ("boundary", "overlap of length 0", lambda a, b: _overlap(a, b) == 0),
        ("boundary", "overlap of length 1", lambda a, b: _overlap(a, b) == 1),
        ("boundary", "overlap of length 2", lambda a, b: _overlap(a, b) == 2),
        ("normal", "odd prime length",
         lambda a, b: _overlap(a, b) > 2 and _is_prime(_overlap(a, b))),
        ("normal", "even length above 2",
         lambda a, b: _overlap(a, b) > 2 and _overlap(a, b) % 2 == 0),
        ("normal", "odd non-prime length",
         lambda a, b: _overlap(a, b) > 2 and _overlap(a, b) % 2 == 1
         and not _is_prime(_overlap(a, b))),
        ("normal", "negative borders", lambda a, b: min(a + b) < 0),
        ("large", "overlap longer than 20", lambda a, b: _overlap(a, b) > 20),
    ],
    "Java/99": [
        ("normal", "whole number", lambda v: "." not in v),
        ("normal", "fraction below .5", lambda v: 0 < abs(float(v)) % 1 < 0.5),
        ("normal", "fraction above .5", lambda v: abs(float(v)) % 1 > 0.5),
        ("boundary", "positive tie (.5)", lambda v: float(v) > 0 and float(v) % 1 == 0.5),
        ("boundary", "negative tie (.5)", lambda v: float(v) < 0 and float(v) % 1 == 0.5),
        ("normal", "negative, not a tie", lambda v: float(v) < 0 and float(v) % 1 != 0.5),
        ("boundary", "zero", lambda v: float(v) == 0),
        ("boundary", "between -1 and 1, not 0", lambda v: 0 < abs(float(v)) < 1),
        ("boundary", "decimal with trailing 0", lambda v: "." in v and v.endswith("0")),
        ("large", "value above 1000", lambda v: abs(float(v)) > 1000),
    ],
    "Java/124": [
        ("normal", "valid date", _date(lambda m, d: 1 <= m <= 12 and 1 <= d <= 28)),
        ("empty", "empty string", lambda s: s == ""),
        ("invalid", "month above 12", _date(lambda m, d: m > 12)),
        ("boundary", "month 00", _date(lambda m, d: m == 0)),
        ("boundary", "day 00", _date(lambda m, d: d == 0)),
        ("boundary", "last valid day of a month",
         _date(lambda m, d: d == {2: 29, 4: 30, 6: 30, 9: 30, 11: 30}.get(m, 31))),
        ("boundary", "day 32 in a 31-day month",
         _date(lambda m, d: m in (1, 3, 5, 7, 8, 10, 12) and d == 32)),
        ("boundary", "day 31 in a 30-day month", _date(lambda m, d: m in (4, 6, 9, 11) and d == 31)),
        ("boundary", "February 30 or 31", _date(lambda m, d: m == 2 and d > 29)),
        ("invalid", "missing parts", lambda s: s != "" and "/" not in s and s.count("-") < 2),
        ("invalid", "yyyy-mm-dd order", lambda s: re.fullmatch(r"\d{4}-\d\d-\d\d", s) is not None),
        ("invalid", "slashes (prompt example)", lambda s: "/" in s),
        ("invalid", "one-digit month or day",
         lambda s: re.fullmatch(r"\d-\d\d?-\d{4}|\d\d-\d-\d{4}", s) is not None),
        ("invalid", "letters", lambda s: re.search("[A-Za-z]", s) is not None),
    ],
    "Java/132": [
        ("empty", "empty string", lambda s: s == ""),
        ("boundary", "one bracket", lambda s: len(s) == 1),
        ("normal", "balanced and nested", lambda s: s in ("[[]]", "[[[[]]]]", "[][][[]]", "[[][]]")),
        ("normal", "flat pairs such as [][]", lambda s: re.fullmatch(r"(\[\])+", s) is not None),
        ("normal", "nested, but not balanced",
         lambda s: _is_nested(s) and s.count("[") != s.count("]")),
        ("boundary", "one bracket short of nested", lambda s: s in ("[[]", "[]]")),
        ("invalid", "only opening brackets", lambda s: set(s) == {"["}),
        ("invalid", "only closing brackets", lambda s: set(s) == {"]"}),
        ("boundary", "nested without \"[[\" or \"]]\"",
         lambda s: _is_nested(s) and ("[[" not in s or "]]" not in s)),
        ("large", "length above 20", lambda s: len(s) > 20),
    ],
}
