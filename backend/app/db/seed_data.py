"""Seed catalogue: the 20 BYTEVANTA starter problems (7 Easy / 8 Medium /
5 Hard), taken from the blueprint catalogue.

Rules followed here:

- Every statement, example and hint is written ORIGINAL for BYTEVANTA
  (stdin/stdout style) — no LeetCode text is copied.
- ``examples`` are the SAMPLE cases, mirrored as ``test_cases`` rows
  with ``is_sample=True, is_hidden=False``.
- Hidden cases (``is_sample=False, is_hidden=True``) cover the
  blueprint edge cases plus one larger/performance case per problem.
  Every hidden expected output was checked against a reference
  implementation before it was written down (see /tmp/verify_seed.py
  in the Stage 2 report — the check is not part of the repo).
- A few large inputs are built with small Python expressions at the
  bottom of this file (``_SEQ_*`` / ``_DISTRACTORS``) so the data
  stays readable; their expected outputs are plain literals.
"""

from __future__ import annotations

import itertools


def _seq(a: int, b: int) -> str:
    """Space-separated integers a .. b-1 (for large generated inputs)."""
    return " ".join(str(i) for i in range(a, b))


# --- Generated large inputs (expected outputs are literals below) ---
_SEQ_1_100 = _seq(1, 101)  # 1 .. 100
_SEQ_1_1000 = _seq(1, 1001)  # 1 .. 1000
_SEQ_501_1000 = _seq(501, 1001)  # 501 .. 1000
_SEQ_1_500 = _seq(1, 501)  # 1 .. 500
_ODDS_1_1999 = " ".join(str(i) for i in range(1, 2000, 2))  # 1, 3, ..., 1999
_EVENS_2_2000 = " ".join(str(i) for i in range(2, 2001, 2))  # 2, 4, ..., 2000
_ONES_1000 = " ".join(["1"] * 1000)
_HEIGHTS_1000 = " ".join(["1000"] * 1000)
# Word Ladder distractors: 3-letter words over {x,y,z,p,q,w}. These
# letters are disjoint from the ladder letters {c,a,t,o,d,g}, so no
# distractor is ever one letter away from a ladder word.
_DISTRACTORS = ["".join(t) for t in itertools.product("xyzpqw", repeat=3)][:97]

PROBLEMS: list[dict] = [
    {
        "slug": "sum-of-two-indices",
        "title": "Sum of Two (indices)",
        "difficulty": "Easy",
        "topics": ["Arrays", "Hashing"],
        "description": (
            "You are given a list of integers and a target value. Find two "
            "different positions in the list whose values add up to the "
            "target. Return the two positions as 0-based indices, smaller "
            "index first. If several pairs work, return the one with the "
            "smallest first index, then the smallest second index. If no "
            "such pair exists, return -1 -1."
        ),
        "constraints": (
            "1 ≤ n ≤ 10^5.\n"
            "-10^9 ≤ numbers[i] ≤ 10^9, -10^9 ≤ target ≤ 10^9."
        ),
        "input_format": (
            "The first line contains an integer n, the length of the list.\n"
            "The second line contains n space-separated integers.\n"
            "The third line contains the target integer."
        ),
        "output_format": (
            "Two space-separated 0-based indices, smaller first — "
            "or -1 -1 when no pair adds up to the target."
        ),
        "examples": [
            {
                "input": "4\n2 7 11 15\n9",
                "output": "0 1",
                "explanation": "2 + 7 = 9, at positions 0 and 1.",
            },
            {
                "input": "3\n3 2 4\n6",
                "output": "1 2",
                "explanation": "2 + 4 = 6.",
            },
            {
                "input": "2\n1 2\n5",
                "output": "-1 -1",
                "explanation": "No pair adds up to 5.",
            },
        ],
        "hints": [
            "Try every pair and you get an O(n²) check — can you remember what you have already seen?",
            "For each number x, the partner you need is target − x. A hash map from value to index finds it in one pass.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "4\n2 7 11 15\n9", "expected": "0 1", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "3\n3 2 4\n6", "expected": "1 2", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "2\n1 2\n5", "expected": "-1 -1", "is_sample": True, "is_hidden": False, "order": 2},
            {"input": "4\n3 3 3 3\n6", "expected": "0 1", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "5\n-1 -2 -3 -4 -5\n-8", "expected": "2 4", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "6\n10 20 30 40 50 60\n100", "expected": "3 5", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": "1\n5\n10", "expected": "-1 -1", "is_sample": False, "is_hidden": True, "order": 6},
            {"input": f"100\n{_SEQ_1_100}\n199", "expected": "98 99", "is_sample": False, "is_hidden": True, "order": 7},
        ],
    },
    {
        "slug": "reverse-the-words",
        "title": "Reverse the Words",
        "difficulty": "Easy",
        "topics": ["Strings"],
        "description": (
            "Given a line of text, reverse the order of its words. A word "
            "is a maximal run of non-space characters. The output must "
            "contain the words in reverse order, separated by exactly one "
            "space, with no leading or trailing spaces."
        ),
        "constraints": (
            "The line has at most 10^4 characters. It may contain leading, "
            "trailing or repeated spaces, and it may be empty."
        ),
        "input_format": "A single line of text. It may be empty.",
        "output_format": (
            "The words in reverse order, separated by single spaces. "
            "If the line has no words, output an empty line."
        ),
        "examples": [
            {
                "input": "hello world",
                "output": "world hello",
                "explanation": None,
            },
            {
                "input": "  the   sky  is  blue ",
                "output": "blue is sky the",
                "explanation": "Extra spaces are collapsed; only the word order changes.",
            },
            {
                "input": "single",
                "output": "single",
                "explanation": None,
            },
        ],
        "hints": [
            "Split the line on whitespace first — that already drops the extra spaces.",
            "Reversing the list of words is all the work; joining with a single space formats the answer.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "hello world", "expected": "world hello", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "  the   sky  is  blue ", "expected": "blue is sky the", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "single", "expected": "single", "is_sample": True, "is_hidden": False, "order": 2},
            {"input": "   ", "expected": "", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "  hello  ", "expected": "hello", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "one  two   three", "expected": "three two one", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": " ".join(f"word{i}" for i in range(1, 51)), "expected": " ".join(f"word{i}" for i in range(50, 0, -1)), "is_sample": False, "is_hidden": True, "order": 6},
        ],
    },
    {
        "slug": "valid-bracket-sequence",
        "title": "Valid Bracket Sequence",
        "difficulty": "Easy",
        "topics": ["Stack"],
        "description": (
            "Given a string made only of the characters ( ) [ ] { }, decide "
            "whether the brackets are correctly matched: every opening "
            "bracket must be closed by the same type of bracket, in the "
            "correct order, and no closing bracket may appear without a "
            "matching opener."
        ),
        "constraints": (
            "0 ≤ length of the string ≤ 10^4.\n"
            "The string contains only the characters ()[]{}."
        ),
        "input_format": "One line, possibly empty, containing only bracket characters.",
        "output_format": '"true" if the sequence is valid, otherwise "false".',
        "examples": [
            {"input": "()[]{}", "output": "true", "explanation": None},
            {
                "input": "(]",
                "output": "false",
                "explanation": "A parenthesis opened must close with a parenthesis, not a square bracket.",
            },
            {
                "input": "([)]",
                "output": "false",
                "explanation": "The brackets cross: the square bracket opens inside the parentheses but closes outside them.",
            },
        ],
        "hints": [
            "A stack remembers the open brackets in order — the most recent opener must match the next closer.",
            "An empty string has nothing unmatched, so it is valid.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "()[]{}", "expected": "true", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "(]", "expected": "false", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "([)]", "expected": "false", "is_sample": True, "is_hidden": False, "order": 2},
            {"input": "", "expected": "true", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "]]", "expected": "false", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "({[]})", "expected": "true", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": "(((", "expected": "false", "is_sample": False, "is_hidden": True, "order": 6},
            {"input": "(" * 500 + ")" * 500, "expected": "true", "is_sample": False, "is_hidden": True, "order": 7},
        ],
    },
    {
        "slug": "best-day-to-trade",
        "title": "Best Day to Trade",
        "difficulty": "Easy",
        "topics": ["Arrays"],
        "description": (
            "You are given the price of a single stock on each of n "
            "consecutive days. You may buy on one day and sell on a later "
            "day, at most once. What is the largest profit you can make? "
            "If no profitable trade exists, the answer is 0 — you simply "
            "do not trade."
        ),
        "constraints": "1 ≤ n ≤ 10^5.\n0 ≤ price ≤ 10^4.",
        "input_format": (
            "The first line contains n.\n"
            "The second line contains n space-separated prices."
        ),
        "output_format": "A single integer: the maximum profit, or 0.",
        "examples": [
            {
                "input": "6\n7 1 5 3 6 4",
                "output": "5",
                "explanation": "Buy at 1 on day 2 and sell at 6 on day 5.",
            },
            {
                "input": "5\n7 6 4 3 1",
                "output": "0",
                "explanation": "Prices only fall, so no trade makes a profit.",
            },
        ],
        "hints": [
            "Track the lowest price seen so far as you scan the days once.",
            "The best profit ending on a given day is that day's price minus the lowest price before it.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "6\n7 1 5 3 6 4", "expected": "5", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "5\n7 6 4 3 1", "expected": "0", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "1\n5", "expected": "0", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "3\n2 4 1", "expected": "2", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "6\n3 2 6 5 0 3", "expected": "4", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": f"1000\n{_SEQ_1_1000}", "expected": "999", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "climb-the-steps",
        "title": "Climb the Steps",
        "difficulty": "Easy",
        "topics": ["Dynamic Programming"],
        "description": (
            "A staircase has n steps. From any step you may climb either "
            "1 step or 2 steps. How many different ways are there to reach "
            "the top (step n) starting from the ground (step 0)?"
        ),
        "constraints": (
            "1 ≤ n ≤ 90.\nThe answer fits in a 64-bit signed integer."
        ),
        "input_format": "A single integer n.",
        "output_format": "A single integer: the number of distinct ways.",
        "examples": [
            {"input": "2", "output": "2", "explanation": "1+1 or 2."},
            {"input": "3", "output": "3", "explanation": "1+1+1, 1+2, or 2+1."},
            {"input": "5", "output": "8", "explanation": None},
        ],
        "hints": [
            "Let f(k) be the ways to reach step k. The last move is 1 or 2 steps, so f(k) = f(k−1) + f(k−2).",
            "This is the Fibonacci sequence shifted by one — but compute it iteratively, not by naive recursion.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "2", "expected": "2", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "3", "expected": "3", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "5", "expected": "8", "is_sample": True, "is_hidden": False, "order": 2},
            {"input": "1", "expected": "1", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "10", "expected": "89", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "45", "expected": "1836311903", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": "90", "expected": "4660046610375530309", "is_sample": False, "is_hidden": True, "order": 6},
        ],
    },
]

PROBLEMS += [
    {
        "slug": "merge-two-sorted-lists",
        "title": "Merge Two Sorted Lists",
        "difficulty": "Easy",
        "topics": ["Linked Lists", "Arrays"],
        "description": (
            "You are given two lists of integers, each sorted in "
            "non-decreasing order. Merge them into a single list, also "
            "sorted in non-decreasing order, containing every element "
            "from both lists."
        ),
        "constraints": (
            "0 ≤ n, m ≤ 10^5.\n-10^9 ≤ value ≤ 10^9."
        ),
        "input_format": (
            "The first line contains n and m, the lengths of the two lists.\n"
            "Then come n integers for the first list, followed by m integers "
            "for the second list. The numbers are whitespace-separated — "
            "line breaks are not significant."
        ),
        "output_format": (
            "The merged list as space-separated integers on one line. "
            "If both lists are empty, output an empty line."
        ),
        "examples": [
            {
                "input": "3 3\n1 2 4\n1 3 4",
                "output": "1 1 2 3 4 4",
                "explanation": None,
            },
            {
                "input": "0 3\n5 6 7",
                "output": "5 6 7",
                "explanation": "The first list is empty, so the answer is the second list.",
            },
        ],
        "hints": [
            "Walk both lists with two pointers, always taking the smaller front element.",
            "When one list runs out, append the rest of the other list unchanged.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "3 3\n1 2 4\n1 3 4", "expected": "1 1 2 3 4 4", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "0 3\n5 6 7", "expected": "5 6 7", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "3 0\n1 2 3", "expected": "1 2 3", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "3 3\n1 2 3\n4 5 6", "expected": "1 2 3 4 5 6", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "0 0", "expected": "", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": f"50 50\n{' '.join(str(i) for i in range(1, 100, 2))}\n{' '.join(str(i) for i in range(2, 101, 2))}", "expected": _SEQ_1_100, "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "first-bad-version",
        "title": "First Bad Version",
        "difficulty": "Easy",
        "topics": ["Binary Search"],
        "description": (
            "A product has n versions numbered 1 to n. Every version after "
            "the first bad version is also bad, so the versions look like "
            "some good versions followed by some bad versions — possibly "
            "none, possibly all. You are given the status of every version "
            "and must find the first bad one."
        ),
        "constraints": "1 ≤ n ≤ 10^6.",
        "input_format": (
            "The first line contains n.\n"
            "The second line contains n space-separated values, 0 for good "
            "and 1 for bad, in non-decreasing order."
        ),
        "output_format": (
            "The 1-based index of the first bad version, "
            "or -1 if no version is bad."
        ),
        "examples": [
            {
                "input": "5\n0 0 0 1 1",
                "output": "4",
                "explanation": "Versions 4 and 5 are bad; 4 is the first.",
            },
            {
                "input": "3\n0 0 0",
                "output": "-1",
                "explanation": "No version is bad.",
            },
        ],
        "hints": [
            "The array is sorted (all 0s then all 1s), so binary search applies.",
            "The first bad version is the first 1 — think lower bound.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "5\n0 0 0 1 1", "expected": "4", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "3\n0 0 0", "expected": "-1", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "4\n1 1 1 1", "expected": "1", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "4\n0 0 0 1", "expected": "4", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "1\n1", "expected": "1", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "1\n0", "expected": "-1", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": "1000\n" + " ".join(["0"] * 999 + ["1"]), "expected": "1000", "is_sample": False, "is_hidden": True, "order": 6},
        ],
    },
    {
        "slug": "group-the-anagrams",
        "title": "Group the Anagrams",
        "difficulty": "Medium",
        "topics": ["Hashing", "Strings"],
        "description": (
            "An anagram is a word that uses exactly the same letters as "
            "another word, in a different order. Group the given words so "
            "that each group holds words that are anagrams of each other. "
            "Groups are ordered by their first word (alphabetically), and "
            "the words inside each group are sorted alphabetically. Every "
            "word appears in exactly one group."
        ),
        "constraints": (
            "1 ≤ n ≤ 10^4.\n"
            "Each word has length 0 to 100 and consists of lowercase "
            "English letters (a word may be empty)."
        ),
        "input_format": (
            "The first line contains n.\n"
            "The next n lines each contain one word (a line may be empty)."
        ),
        "output_format": (
            "One group per line. Within a group, words are separated by a "
            "single space. Groups are ordered by their first word."
        ),
        "examples": [
            {
                "input": "6\neat\ntea\ntan\nate\nnat\nbat",
                "output": "ate eat tea\nbat\nnat tan",
                "explanation": "eat, tea and ate share the letters a, e, t; tan and nat share a, n, t; bat stands alone. Groups are ordered by first word: ate < bat < nat.",
            },
        ],
        "hints": [
            "Two words are anagrams exactly when their sorted letters match.",
            "Use the sorted letters as a dictionary key and collect the words under it.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "6\neat\ntea\ntan\nate\nnat\nbat", "expected": "ate eat tea\nbat\nnat tan", "is_sample": True, "is_hidden": False, "order": 0},
            # Two empty strings form a group whose joined form is a single
            # space; output comparison normalises trailing whitespace, so
            # the first line reads as empty.
            {"input": "4\n\na\n\nb", "expected": " \na\nb", "is_sample": False, "is_hidden": True, "order": 1},
            {"input": "3\na\nb\na", "expected": "a a\nb", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "3\nabc\ndef\nghi", "expected": "abc\ndef\nghi", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "4\nsame\nsame\nsame\nsame", "expected": "same same same same", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "12\nabc\nbca\ncab\nabc\nbca\ncab\ndef\nefd\ndef\nefd\nghi\nghi", "expected": "abc abc bca bca cab cab\ndef def efd efd\nghi ghi", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "longest-streak-without-repeat",
        "title": "Longest Streak Without Repeat",
        "difficulty": "Medium",
        "topics": ["Strings", "Sliding Window"],
        "description": (
            "Given a string, find the length of the longest substring that "
            "contains no repeated character. A substring is a run of "
            "consecutive characters."
        ),
        "constraints": "0 ≤ length of the string ≤ 10^5.",
        "input_format": "One line, possibly empty.",
        "output_format": (
            "A single integer: the length of the longest substring "
            "without a repeated character."
        ),
        "examples": [
            {
                "input": "abcabcbb",
                "output": "3",
                "explanation": "abc is the longest repeat-free run.",
            },
            {"input": "bbbbb", "output": "1", "explanation": None},
            {
                "input": "pwwkew",
                "output": "3",
                "explanation": "wke (or kew) has length 3.",
            },
        ],
        "hints": [
            "Slide a window across the string, expanding right and shrinking left whenever a character repeats.",
            "Remember the last position where each character was seen.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "abcabcbb", "expected": "3", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "bbbbb", "expected": "1", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "pwwkew", "expected": "3", "is_sample": True, "is_hidden": False, "order": 2},
            {"input": "aaaaaaa", "expected": "1", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "abcdefg", "expected": "7", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "", "expected": "0", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": "abcdefghij" * 100, "expected": "10", "is_sample": False, "is_hidden": True, "order": 6},
        ],
    },
    {
        "slug": "product-except-self",
        "title": "Product Except Self",
        "difficulty": "Medium",
        "topics": ["Arrays"],
        "description": (
            "Given an array, build a new array where the value at each "
            "position is the product of all the numbers except the one at "
            "that position. Do not use division."
        ),
        "constraints": (
            "2 ≤ n ≤ 10^5.\n"
            "-30 ≤ numbers[i] ≤ 30.\n"
            "The product of all numbers except any one is guaranteed to "
            "fit in a 32-bit signed integer."
        ),
        "input_format": (
            "The first line contains n.\n"
            "The second line contains n space-separated integers."
        ),
        "output_format": "The n products, space-separated, on one line.",
        "examples": [
            {
                "input": "4\n1 2 3 4",
                "output": "24 12 8 6",
                "explanation": None,
            },
            {
                "input": "4\n-1 1 0 -3",
                "output": "0 0 3 0",
                "explanation": "The zero makes every product except its own position zero; its own product is (−1)·1·(−3) = 3.",
            },
        ],
        "hints": [
            "For each position, the answer is (product of everything to the left) × (product of everything to the right).",
            "Two passes — one left-to-right, one right-to-left — give both products in O(n) time.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "4\n1 2 3 4", "expected": "24 12 8 6", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "4\n-1 1 0 -3", "expected": "0 0 3 0", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "4\n1 2 0 4", "expected": "0 0 8 0", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "4\n0 0 3 4", "expected": "0 0 0 0", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "3\n-2 -3 -4", "expected": "12 8 6", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": f"1000\n{_ONES_1000}", "expected": _ONES_1000, "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
]

PROBLEMS += [
    {
        "slug": "coin-change-fewest-coins",
        "title": "Coin Change - Fewest Coins",
        "difficulty": "Medium",
        "topics": ["Dynamic Programming"],
        "description": (
            "You have coins of given denominations and an unlimited supply "
            "of each. What is the smallest number of coins that add up to "
            "exactly the amount? If it is impossible, return -1."
        ),
        "constraints": (
            "0 ≤ amount ≤ 10^4.\n"
            "1 ≤ k ≤ 12, the number of denominations.\n"
            "1 ≤ coin value ≤ 10^4."
        ),
        "input_format": (
            "The first line contains the amount.\n"
            "The second line contains k, the number of denominations.\n"
            "The third line contains k space-separated coin values."
        ),
        "output_format": "A single integer: the fewest coins, or -1.",
        "examples": [
            {
                "input": "11\n3\n1 2 5",
                "output": "3",
                "explanation": "5 + 5 + 1.",
            },
            {
                "input": "3\n1\n2",
                "output": "-1",
                "explanation": "No combination of 2s makes 3.",
            },
        ],
        "hints": [
            "Let dp[x] be the fewest coins for amount x; dp[x] = 1 + min(dp[x − coin]) over coins not larger than x.",
            "dp[0] = 0 — zero coins make amount zero.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "11\n3\n1 2 5", "expected": "3", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "3\n1\n2", "expected": "-1", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "0\n3\n1 2 5", "expected": "0", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "7\n2\n3 5", "expected": "-1", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "3\n2\n5 10", "expected": "-1", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "6\n3\n1 3 4", "expected": "2", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": "100\n3\n1 5 10", "expected": "10", "is_sample": False, "is_hidden": True, "order": 6},
        ],
    },
    {
        "slug": "number-of-islands",
        "title": "Number of Islands",
        "difficulty": "Medium",
        "topics": ["Graphs"],
        "description": (
            "A grid of 0s (water) and 1s (land) is given. An island is a "
            "group of 1s connected up, down, left or right (diagonals do "
            "not connect). Count the islands."
        ),
        "constraints": "1 ≤ rows, cols ≤ 300.",
        "input_format": (
            "The first line contains rows and cols.\n"
            "Then rows lines, each a string of 0/1 characters with no spaces."
        ),
        "output_format": "A single integer: the number of islands.",
        "examples": [
            {
                "input": "4 5\n11110\n11010\n11000\n00000",
                "output": "1",
                "explanation": None,
            },
            {
                "input": "4 5\n11000\n11000\n00100\n00011",
                "output": "3",
                "explanation": None,
            },
        ],
        "hints": [
            "Walk the grid; when you meet an unvisited 1, you have found a new island — flood-fill it so it is not counted again.",
            "Depth-first search and breadth-first search both work; mark visited cells as you go.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "4 5\n11110\n11010\n11000\n00000", "expected": "1", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "4 5\n11000\n11000\n00100\n00011", "expected": "3", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "2 3\n000\n000", "expected": "0", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "2 2\n11\n11", "expected": "1", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "1 1\n1", "expected": "1", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "10 10\n" + "\n".join("1010101010" if r % 2 == 0 else "0101010101" for r in range(10)), "expected": "50", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "course-order",
        "title": "Course Order",
        "difficulty": "Medium",
        "topics": ["Graphs"],
        "description": (
            "There are numCourses courses numbered 0 to numCourses − 1. "
            "Each prerequisite pair [a, b] means course b must be taken "
            "before course a. Can you finish all the courses? Answer true "
            "if yes, false if the prerequisites contain a cycle — including "
            "a course that requires itself."
        ),
        "constraints": (
            "1 ≤ numCourses ≤ 2000.\n0 ≤ m ≤ 5000, the number of pairs."
        ),
        "input_format": (
            "The first line contains numCourses and m.\n"
            "Then m lines, each with a pair a b meaning b before a."
        ),
        "output_format": '"true" if all courses can be finished, otherwise "false".',
        "examples": [
            {
                "input": "2 1\n1 0",
                "output": "true",
                "explanation": None,
            },
            {
                "input": "2 2\n1 0\n0 1",
                "output": "false",
                "explanation": "Each course requires the other — a cycle.",
            },
        ],
        "hints": [
            "Build a graph of prerequisites and look for a cycle — a course that (indirectly) requires itself.",
            "Topological sorting works: repeatedly remove a course with no remaining prerequisites; if any remain, there is a cycle.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "2 1\n1 0", "expected": "true", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "2 2\n1 0\n0 1", "expected": "false", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "3 0", "expected": "true", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "2 1\n0 0", "expected": "false", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "3 3\n0 1\n1 2\n2 0", "expected": "false", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "100 99\n" + "\n".join(f"{i} {i - 1}" for i in range(1, 100)), "expected": "true", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "k-largest-elements",
        "title": "K Largest Elements",
        "difficulty": "Medium",
        "topics": ["Heap"],
        "description": (
            "Given n integers and a number k, return the k largest values "
            "in descending order."
        ),
        "constraints": (
            "1 ≤ k ≤ n ≤ 10^5.\n-10^9 ≤ value ≤ 10^9."
        ),
        "input_format": (
            "The first line contains n and k.\n"
            "The second line contains n space-separated integers."
        ),
        "output_format": "The k largest values, descending, space-separated.",
        "examples": [
            {
                "input": "6 2\n3 2 1 5 6 4",
                "output": "6 5",
                "explanation": None,
            },
            {
                "input": "5 3\n1 2 3 4 5",
                "output": "5 4 3",
                "explanation": None,
            },
        ],
        "hints": [
            "Sorting the whole array works, but a min-heap of size k is enough — keep only the k biggest seen so far.",
            "The heap's smallest element is the k-th largest overall.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "6 2\n3 2 1 5 6 4", "expected": "6 5", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "5 3\n1 2 3 4 5", "expected": "5 4 3", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "4 4\n4 1 3 2", "expected": "4 3 2 1", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "6 3\n5 5 5 1 2 3", "expected": "5 5 5", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "5 2\n-5 -1 -3 -2 -4", "expected": "-1 -2", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": f"1000 5\n{_SEQ_1_1000}", "expected": "1000 999 998 997 996", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "rotated-array-search",
        "title": "Rotated Array Search",
        "difficulty": "Medium",
        "topics": ["Binary Search"],
        "description": (
            "A sorted array of distinct integers was rotated at some "
            "unknown pivot: for example [0, 1, 2, 4, 5, 6, 7] rotated at "
            "position 3 becomes [4, 5, 6, 7, 0, 1, 2]. Given the rotated "
            "array and a target value, find the target's 0-based index, "
            "or -1 if it is absent. Aim for O(log n)."
        ),
        "constraints": (
            "1 ≤ n ≤ 10^5.\nAll values are distinct."
        ),
        "input_format": (
            "The first line contains n and target.\n"
            "The second line contains n space-separated integers."
        ),
        "output_format": "The 0-based index of the target, or -1.",
        "examples": [
            {
                "input": "7 0\n4 5 6 7 0 1 2",
                "output": "4",
                "explanation": None,
            },
            {
                "input": "7 3\n4 5 6 7 0 1 2",
                "output": "-1",
                "explanation": "3 is not in the array.",
            },
        ],
        "hints": [
            "At each step, at least one half of the current range is still sorted — check whether the target lies in that half.",
            "First find which side is sorted by comparing the middle element with the ends.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "7 0\n4 5 6 7 0 1 2", "expected": "4", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "7 3\n4 5 6 7 0 1 2", "expected": "-1", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "5 3\n1 2 3 4 5", "expected": "2", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "5 9\n4 5 1 2 3", "expected": "-1", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "5 1\n2 3 4 5 1", "expected": "4", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "5 5\n5 1 2 3 4", "expected": "0", "is_sample": False, "is_hidden": True, "order": 5},
            {"input": f"1000 750\n{_SEQ_501_1000} {_SEQ_1_500}", "expected": "249", "is_sample": False, "is_hidden": True, "order": 6},
        ],
    },
]

PROBLEMS += [
    {
        "slug": "trapping-rain-water",
        "title": "Trapping Rain Water",
        "difficulty": "Hard",
        "topics": ["Arrays", "Stack"],
        "description": (
            "You are given the heights of n bars standing side by side, "
            "each 1 unit wide. After it rains, water collects in the dips "
            "between bars. How many units of water are trapped? The water "
            "trapped above a bar is the smaller of the tallest bar to its "
            "left and the tallest bar to its right, minus the bar's own "
            "height — or zero if that is negative."
        ),
        "constraints": (
            "1 ≤ n ≤ 2×10^4.\n0 ≤ height ≤ 10^5."
        ),
        "input_format": (
            "The first line contains n.\n"
            "The second line contains n space-separated heights."
        ),
        "output_format": "A single integer: the total trapped water.",
        "examples": [
            {
                "input": "12\n0 1 0 2 1 0 1 3 2 1 2 1",
                "output": "6",
                "explanation": None,
            },
            {
                "input": "6\n4 2 0 3 2 5",
                "output": "9",
                "explanation": None,
            },
        ],
        "hints": [
            "Precompute, for each position, the tallest bar to its left and to its right.",
            "Two pointers from both ends achieve the same in O(1) extra space — move the pointer at the shorter side.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "12\n0 1 0 2 1 0 1 3 2 1 2 1", "expected": "6", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "6\n4 2 0 3 2 5", "expected": "9", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "5\n3 3 3 3 3", "expected": "0", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "5\n1 2 3 4 5", "expected": "0", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "5\n100000 0 100000 0 100000", "expected": "200000", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "7\n5 1 1 1 1 1 5", "expected": "20", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "median-of-two-sorted-arrays",
        "title": "Median of Two Sorted Arrays",
        "difficulty": "Hard",
        "topics": ["Binary Search"],
        "description": (
            "Two sorted arrays are given. Find the median of all their "
            "elements combined, without necessarily merging them. The "
            "median is the middle value (odd total) or the average of the "
            "two middle values (even total). Print it as an integer when "
            "it is whole, otherwise with .5 — medians of integers are "
            "only ever whole or .5."
        ),
        "constraints": (
            "0 ≤ n, m ≤ 1000.\n-10^6 ≤ value ≤ 10^6.\n"
            "At least one array is non-empty."
        ),
        "input_format": (
            "The first line contains n and m, the lengths of the two arrays.\n"
            "Then come n integers for the first array, followed by m integers "
            "for the second array. The numbers are whitespace-separated — "
            "line breaks are not significant."
        ),
        "output_format": "The median: an integer, or a number ending in .5.",
        "examples": [
            {
                "input": "2 1\n1 3\n2",
                "output": "2",
                "explanation": "Combined: 1, 2, 3 — the middle is 2.",
            },
            {
                "input": "2 2\n1 2\n3 4",
                "output": "2.5",
                "explanation": "Combined: 1, 2, 3, 4 — the middle two are 2 and 3.",
            },
        ],
        "hints": [
            "Binary-search the split point so that everything left of the split in both arrays is ≤ everything right of it.",
            "The median sits at the boundary between the two halves.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "2 1\n1 3\n2", "expected": "2", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "2 2\n1 2\n3 4", "expected": "2.5", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "0 3\n1 2 3", "expected": "2", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "3 3\n1 2 3\n4 5 6", "expected": "3.5", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "1 1\n1\n2", "expected": "1.5", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": f"1000 1000\n{_ODDS_1_1999}\n{_EVENS_2_2000}", "expected": "1000.5", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "word-ladder-length",
        "title": "Word Ladder Length",
        "difficulty": "Hard",
        "topics": ["Graphs"],
        "description": (
            "A word ladder changes one letter at a time: each step replaces "
            "exactly one letter, and every intermediate word must be in the "
            "given word list. Given a begin word, an end word and a list of "
            "words, find the length of the shortest ladder from begin to "
            "end, counting both the begin and end words. Return 0 if no "
            "ladder exists. The begin word itself does not need to be in "
            "the list."
        ),
        "constraints": (
            "The begin word, end word and list words all have the same "
            "length, between 1 and 10.\n"
            "1 ≤ n ≤ 5000, the number of words in the list.\n"
            "All words consist of lowercase English letters."
        ),
        "input_format": (
            "The first line contains beginWord and endWord separated by a space.\n"
            "The second line contains n.\n"
            "Then n lines, one word each."
        ),
        "output_format": (
            "A single integer: the shortest ladder length, or 0."
        ),
        "examples": [
            {
                "input": "hit cog\n6\nhot\ndot\ndog\nlot\nlog\ncog",
                "output": "5",
                "explanation": "hit → hot → dot → dog → cog.",
            },
            {
                "input": "hit cog\n5\nhot\ndot\ndog\nlot\nlog",
                "output": "0",
                "explanation": "cog is not in the list, so no ladder reaches it.",
            },
        ],
        "hints": [
            "Breadth-first search from the begin word finds the shortest ladder — each level is one more word.",
            "Group words by their wildcard patterns (e.g. h*t matches hot and hat) to find neighbours fast.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "hit cog\n6\nhot\ndot\ndog\nlot\nlog\ncog", "expected": "5", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "hit cog\n5\nhot\ndot\ndog\nlot\nlog", "expected": "0", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "hit hit\n3\nhot\ndot\ndog", "expected": "1", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "hit cog\n2\nhot\nxyz", "expected": "0", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "cat dog\n100\n" + "\n".join(["cot", "dot", "dog"] + _DISTRACTORS), "expected": "4", "is_sample": False, "is_hidden": True, "order": 4},
        ],
    },
    {
        "slug": "largest-rectangle-in-histogram",
        "title": "Largest Rectangle in Histogram",
        "difficulty": "Hard",
        "topics": ["Stack"],
        "description": (
            "Given n bars of a histogram with heights, find the area of the "
            "largest rectangle that fits entirely inside the bars. A "
            "rectangle spans a run of consecutive bars and its height is "
            "the shortest bar in that run."
        ),
        "constraints": (
            "1 ≤ n ≤ 10^5.\n0 ≤ height ≤ 10^6."
        ),
        "input_format": (
            "The first line contains n.\n"
            "The second line contains n space-separated heights."
        ),
        "output_format": "A single integer: the maximum rectangle area.",
        "examples": [
            {
                "input": "6\n2 1 5 6 2 3",
                "output": "10",
                "explanation": "Bars 5 and 6 (height 5, width 2) give 10.",
            },
            {
                "input": "2\n2 4",
                "output": "4",
                "explanation": None,
            },
        ],
        "hints": [
            "A stack of increasing heights tracks, for each bar, how far left and right it can extend.",
            "When a shorter bar appears, every taller bar on the stack ends there — compute its area then.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "6\n2 1 5 6 2 3", "expected": "10", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "2\n2 4", "expected": "4", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "4\n3 3 3 3", "expected": "12", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "1\n7", "expected": "7", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "5\n5 4 3 2 1", "expected": "9", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": f"1000\n{_HEIGHTS_1000}", "expected": "1000000", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
    {
        "slug": "edit-distance",
        "title": "Edit Distance",
        "difficulty": "Hard",
        "topics": ["Dynamic Programming", "Strings"],
        "description": (
            "Given two strings, find the minimum number of single-character "
            "edits — insert a character, delete a character, or replace a "
            "character — needed to turn the first string into the second."
        ),
        "constraints": "0 ≤ length of each string ≤ 500.",
        "input_format": (
            "Two lines, one string each. Either line may be empty."
        ),
        "output_format": "A single integer: the minimum number of edits.",
        "examples": [
            {
                "input": "horse\nros",
                "output": "3",
                "explanation": "horse → rorse → rose → ros.",
            },
            {
                "input": "intention\nexecution",
                "output": "5",
                "explanation": None,
            },
        ],
        "hints": [
            "Let dp[i][j] be the distance between the first i characters of one string and the first j of the other.",
            "If the last characters match, the cost is dp[i−1][j−1]; otherwise take 1 plus the best of insert, delete and replace.",
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "is_published": True,
        "test_cases": [
            {"input": "horse\nros", "expected": "3", "is_sample": True, "is_hidden": False, "order": 0},
            {"input": "intention\nexecution", "expected": "5", "is_sample": True, "is_hidden": False, "order": 1},
            {"input": "abc\n\n", "expected": "3", "is_sample": False, "is_hidden": True, "order": 2},
            {"input": "bytevanta\nbytevanta", "expected": "0", "is_sample": False, "is_hidden": True, "order": 3},
            {"input": "\n\n", "expected": "0", "is_sample": False, "is_hidden": True, "order": 4},
            {"input": "a" * 100 + "\n" + "a" * 99 + "b", "expected": "1", "is_sample": False, "is_hidden": True, "order": 5},
        ],
    },
]
