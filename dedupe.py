#!/usr/bin/env python3
"""Topic dedupe checker. No network, no model calls.

Usage:
  python3 dedupe.py "candidate topic"            check against topics_used.txt
  python3 dedupe.py "candidate topic" --add      also append it if SAFE
  python3 dedupe.py "topic" --file other.txt     use another list

Exit code: 0 = SAFE, 1 = DUPLICATE, 2 = file or usage error.
"""
import re
import sys

STOP = set("""a an the and or but is are was were be been of to in on for your you
what why how just now this that it its with as at by from new here means mean
will can has have had did does do not just today tonight again still more
about into over after before than then so if our we they their them his her""".split())

GROUPS = {
    "inflation": "cpi inflation inflationary consumer",
    "fed": "fed fomc federal reserve powell",
    "rate": "rate rates interest",
    "decision": "decision cut hike hold holds meeting announcement",
    "shutdown": "shutdown shut funding expires expire expiring government govt congress",
    "drop": "crash crashes crashed plunge plunges tumble tumbles fall falls drop drops slump slumps",
    "emergency": "emergency rainy",
    "compound": "compound compounding compounded",
    "fee": "fee fees expense expenses",
}


def stem(w):
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    for suf in ("ing", "ed"):
        if len(w) > 5 and w.endswith(suf):
            w = w[: -len(suf)]
            break
    return w


SYN = {}
for canon, words in GROUPS.items():
    for word in words.split():
        SYN[stem(word)] = canon


def tokens(text):
    out = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP or w.isdigit():
            continue
        s = stem(w)
        if s in STOP or len(s) < 2:
            continue
        out.add(SYN.get(s, s))
    return out


def compare(cand, past):
    shared = cand & past
    need = min(2, len(cand), len(past))
    if not shared or len(shared) < need:
        return 0.0, shared
    return len(shared) / min(len(cand), len(past)), shared


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    add = "--add" in argv
    path = "topics_used.txt"
    if "--file" in argv:
        i = argv.index("--file")
        if i + 1 >= len(argv):
            print("--file needs a path")
            return 2
        path = argv[i + 1]
        args = [a for a in args if a != path]
    if not args:
        print(__doc__)
        return 2
    candidate = args[0].strip()
    try:
        with open(path, encoding="utf-8") as f:
            past = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    except FileNotFoundError:
        print("Missing %s. Create it with one posted topic per line." % path)
        return 2

    ctoks = tokens(candidate)
    if not ctoks:
        print("No usable keywords in the candidate topic.")
        return 2

    best = (0.0, None, set())
    for p in past:
        score, shared = compare(ctoks, tokens(p))
        if score > best[0]:
            best = (score, p, shared)

    if best[0] >= 0.5:
        print("DUPLICATE")
        print('Matches past topic: "%s"' % best[1])
        print("Shared keywords: %s" % ", ".join(sorted(best[2])))
        print("A sequel needs a new number or development. If it has one, rename it and recheck.")
        return 1

    print("SAFE")
    print("Keywords checked: %s" % ", ".join(sorted(ctoks)))
    if add:
        with open(path, "a", encoding="utf-8") as f:
            f.write(candidate + "\n")
        print("Added to %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
