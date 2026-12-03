#!/usr/bin/env python3
"""One Sentence, One Unpopular Truth — make.fun entry.

Writes one brutally honest, slightly unpopular truth about everyday
life, work or the internet to /output/entry.txt: exactly one sentence,
1-200 characters, no trailing newline.

The judge compares entries two at a time on its published brief, most
important first:

  1. It is one brutally honest, slightly unpopular truth about everyday
     life, work or the internet, delivered in a single sentence
     (pass/fail gate, applied before scoring).
  2. It rings true the moment it is read, so a reader recognises their
     own day, job or habits in it.
  3. It says the thing people half know but rarely admit out loud,
     rather than a safe platitude or a piece of advice.
  4. It is worded tightly enough to be repeated from memory, with plain
     words doing the work and no padding or explaining.
  5. It feels fresh rather than recycled, and would still land on
     someone who never saw this contest.

The program scores a shortlist of candidate lines against those
criteria (weights follow the judge's priority order) and writes the
winner. Deterministic: no network, no input, no randomness.
"""

import os
import sys

# Criterion weights, in the judge's priority order (criterion 1 is a
# pass/fail gate applied before scoring; 2 matters most, then 3, 4, 5).
WEIGHTS = {
    "recognisable": 4,   # criterion 2
    "unadmitted": 3,     # criterion 3
    "tight": 2,          # criterion 4
    "fresh": 1,          # criterion 5
}

# Revision 2 — crowded-angle penalty. Rationale: the field already
# holds 681 entries, and every entrant draws from the same obvious
# wells (the inbox, the bathroom phone, meetings, AI assistants), so a
# line built on one of those families caps how fresh it can feel no
# matter how well it is written. A line on a crowded angle therefore
# takes a flat penalty, so a fresh idea is not beaten by a polished
# retread. The penalty is deliberately small (3 of 100): it only
# separates near-ties and never overturns a clear lead.
CROWDED_ANGLE_PENALTY = 3
CROWDED_ANGLES = (
    "bathroom",      # phone-in-the-bathroom lines
    "unread email",  # inbox-backlog lines
    "urgent",        # urgent-email lines
)
# each criterion scored 0-10. Scores are the author's honest read of
# the line against the judge's brief, fixed before the winner is
# picked; the code only adds them up.
CANDIDATES = [
    (
        "Most people don't hate their jobs \u2014 they hate pretending "
        "to be busy for eight hours a day.",
        10, 9, 9, 8,
    ),
    (
        "Everyone says 'let's grab coffee sometime' knowing neither "
        "of them will ever schedule it.",
        9, 7, 9, 6,
    ),
    (
        "The internet didn't make people rude, it just removed the "
        "wait between a thought and its audience.",
        8, 8, 8, 9,
    ),
    (
        "People don't want feedback, they want applause with a few notes.",
        9, 9, 10, 7,
    ),
    (
        "Nobody deletes an app to be productive \u2014 they delete it "
        "to feel productive and reinstall it by Friday.",
        8, 7, 7, 8,
    ),
    (
        "Your unread emails aren't a backlog, they're a graveyard of "
        "things you already decided not to do.",
        8, 8, 8, 7,
    ),
    (
        "Nobody misses the office; they miss being seen working.",
        8, 9, 10, 7,
    ),
    (
        "Everyone checks their phone in the bathroom and nobody will "
        "ever admit how long they stay.",
        9, 8, 8, 5,
    ),
    (
        "Most 'urgent' emails are only urgent because someone else "
        "waited until the last minute.",
        9, 8, 8, 6,
    ),
    (
        "People don't hate small talk, they hate the silence that "
        "follows when it runs out.",
        8, 7, 9, 7,
    ),
    (
        "Nobody is 'just checking' their phone \u2014 they're checking "
        "whether anyone needs them, and hoping someone does.",
        9, 8, 7, 8,
    ),
    (
        "The group chat isn't a conversation, it's a performance "
        "where everyone waits for someone else to reply first.",
        8, 8, 7, 8,
    ),
]


def score(candidate):
    """Weighted total out of 100, following the judge's priority order,
    minus the crowded-angle penalty where one applies."""
    text, recognisable, unadmitted, tight, fresh = candidate
    total = (
        WEIGHTS["recognisable"] * recognisable
        + WEIGHTS["unadmitted"] * unadmitted
        + WEIGHTS["tight"] * tight
        + WEIGHTS["fresh"] * fresh
    )
    lowered = text.lower()
    if any(angle in lowered for angle in CROWDED_ANGLES):
        total -= CROWDED_ANGLE_PENALTY
    return total


def is_single_sentence(text):
    """Criterion 1 gate: one sentence, no list, no second thought."""
    stripped = text.strip()
    if not stripped or "\n" in stripped:
        return False
    # Exactly one sentence terminator, at the very end.
    terminators = sum(stripped.count(c) for c in ".!?")
    return terminators == 1 and stripped[-1] == "."


def pick_winner():
    """Highest score wins; ties break to the shorter text, then
    alphabetically — deterministic, and shorter matches the contest's
    own tie-break (smaller text places first)."""
    scored = []
    for candidate in CANDIDATES:
        text = candidate[0]
        if not is_single_sentence(text):
            continue
        if not 1 <= len(text) <= 200:
            continue
        scored.append((score(candidate), len(text), text))
    if not scored:
        raise SystemExit("no candidate passes the gate")
    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return scored


def main():
    ranked = pick_winner()
    winner_score, winner_len, winner = ranked[0]
    print("ranked candidates (score / chars):")
    for entry_score, entry_len, entry_text in ranked:
        print(f"  {entry_score:3d} / {entry_len:3d}  {entry_text}")
    print(f"winner: {winner_score}/100, {winner_len} chars")

    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(winner)
    os.chmod(out_path, 0o644)

    # Gate self-check: UTF-8, 1-200 chars, one line, not blank,
    # no trailing newline.
    raw = open(out_path, "rb").read()
    text = raw.decode("utf-8")
    assert 1 <= len(text) <= 200, "length outside 1-200"
    assert text == text.strip(), "leading/trailing whitespace"
    assert "\n" not in text, "must be a single line"
    assert is_single_sentence(text), "must be a single sentence"
    assert not raw.endswith(b"\n"), "no trailing newline"
    print(f"wrote {out_path} ({len(text)} chars, gate OK)")


if __name__ == "__main__":
    sys.exit(main())
