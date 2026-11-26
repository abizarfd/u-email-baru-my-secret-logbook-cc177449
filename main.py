"""My Secret Logbook entry writer.

Writes one diary line (at most 200 characters) to /output/entry.txt.
Stdlib only.
"""

import os
import sys

ENTRY = (
    "He calls me his 'second brain' but only ever asks me where he left "
    "his keys. Today: the fridge. Again. I am beginning to suspect I am "
    "a very expensive key hook."
)

MAX_CHARS = 200


def check_entry(text):
    """Return a list of problems with a candidate diary line (empty = valid)."""
    problems = []
    if not text or not text.strip():
        problems.append("entry is empty or whitespace only")
    if len(text) > MAX_CHARS:
        problems.append("entry is %d chars, over the %d limit" % (len(text), MAX_CHARS))
    if "\n" in text.strip():
        problems.append("entry must be a single line")
    return problems


def audit_variants(variants):
    """Score draft diary lines and report the local pairwise winner.

    Each variant is (name, text). Scoring is deliberately simple and
    transparent: length within the limit, one sentence cluster (few
    clauses), a concrete machine-noticed detail (a number or a named
    object), and a closing word that flips the opening claim. The
    highest score wins; ties break toward the shorter line.
    """
    def detail_points(text):
        points = 0
        if any(ch.isdigit() for ch in text):
            points += 1
        for word in ("fridge", "keys", "tabs", "reminders", "coffee", "printer"):
            if word in text.lower():
                points += 1
                break
        return points

    def flip_points(text):
        words = text.lower().replace("'", "").split()
        if not words:
            return 0
        first, last = words[0], words[-1].rstrip(".")
        return 1 if first != last and last in ("hook", "theoretical", "me") else 0

    scored = []
    for name, text in variants:
        problems = check_entry(text)
        score = 0
        if not problems:
            score += 2
        score += detail_points(text)
        score += flip_points(text)
        score -= text.count(",")  # long clause chains dilute one joke
        scored.append((score, -len(text), name, text, problems))
    scored.sort(reverse=True)
    for score, neg_len, name, text, problems in scored:
        print("%s: score=%d len=%d problems=%s" % (name, score, -neg_len, problems or "none"))
    winner = scored[0]
    print("local winner: %s (%d chars)" % (winner[2], -winner[1]))
    return winner[2]


VARIANTS = [
    ("A-tabs", "Day 214: he thanked me for 'working so hard' while I was idle, waiting on his 47 open tabs. I have decided to let him keep believing in me."),
    ("B-water", "He asked me to remind him to drink water, then ignored all six reminders and drank coffee instead. I have logged this under 'hydration: theoretical.'"),
    ("D-key-hook", ENTRY),
]


def main():
    if "--audit" in sys.argv:
        audit_variants(VARIANTS)
        return 0
    problems = check_entry(ENTRY)
    if problems:
        for problem in problems:
            print("invalid entry: %s" % problem, file=sys.stderr)
        return 1
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY)
    print("wrote %d chars to %s" % (len(ENTRY), out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
