#!/usr/bin/env python3
"""Word-timed karaoke .ass captions for 1080x1920 Shorts. No model calls.

Usage:
  python3 captions.py script.txt --duration 26.4 -o out.ass
  python3 captions.py script.txt --mp3 voiceover.mp3 --headline "Oil Just Crashed 7%" -o out.ass

Timing is estimated from word length and punctuation, scaled to the voiceover
length. It is not forced alignment, so check the result against the audio.
"""
import re
import subprocess
import sys

W, H = 1080, 1920
LEAD = 0.15   # seconds of silence before the first word
TAIL = 0.20   # seconds of silence after the last word
CHUNK_WORDS = 3
MAX_CHUNK_CHARS = 26
LINE_BREAK_CHARS = 14

STYLE_FORMAT = ["Name", "Fontname", "Fontsize", "PrimaryColour", "SecondaryColour",
                "OutlineColour", "BackColour", "Bold", "Italic", "Underline",
                "StrikeOut", "ScaleX", "ScaleY", "Spacing", "Angle", "BorderStyle",
                "Outline", "Shadow", "Alignment", "MarginL", "MarginR", "MarginV",
                "Encoding"]

# ASS colours are &HAABBGGRR. Primary = filled (yellow), Secondary = not yet sung (white).
STYLES = [
    ["Karaoke", "Arial", 96, "&H0000FFFF", "&H00FFFFFF", "&H00000000", "&H96000000",
     -1, 0, 0, 0, 100, 100, 0, 0, 1, 7, 2, 2, 60, 60, 420, 1],
    ["Headline", "Arial", 78, "&H00FFFFFF", "&H00FFFFFF", "&H00000000", "&H96000000",
     -1, 0, 0, 0, 100, 100, 0, 0, 1, 6, 2, 8, 60, 60, 160, 1],
]
for row in STYLES:
    assert len(row) == len(STYLE_FORMAT) == 23, "style row must have exactly 23 values"


def ass_time(t):
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return "%d:%02d:%02d.%02d" % (h, m, s, cs)


def clean(text):
    text = re.sub(r"[{}]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        sys.exit("ffprobe could not read the duration of %s" % path)


def weight(word):
    core = re.sub(r"[^A-Za-z0-9]", "", word)
    w = max(len(core), 1) + 1.0
    if word.endswith((".", "?", "!")):
        w += 3.0
    elif word.endswith((",", ";", ":", "\u2014", "-")):
        w += 1.5
    return w


def chunk(words):
    chunks, cur = [], []
    for wd in words:
        cur.append(wd)
        chars = len(" ".join(cur))
        ends = wd.endswith((".", "?", "!", ",", ";", ":"))
        if len(cur) >= CHUNK_WORDS or chars >= MAX_CHUNK_CHARS or (ends and len(cur) >= 2):
            chunks.append(cur)
            cur = []
    if cur:
        if chunks and len(cur) == 1 and len(" ".join(chunks[-1] + cur)) <= MAX_CHUNK_CHARS + 6:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    return chunks


def wrap_headline(text, width=22):
    lines, cur = [], ""
    for wd in clean(text).split():
        if cur and len(cur) + 1 + len(wd) > width:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        lines.append(cur)
    return "\\N".join(lines)


def build(script, duration, headline=None):
    words = clean(script).split()
    if not words:
        sys.exit("The script is empty.")
    span = duration - LEAD - TAIL
    if span <= 1:
        sys.exit("Duration is too short for captions.")
    weights = [weight(w) for w in words]
    scale = span / sum(weights)
    bounds, t = [], LEAD
    for w in weights:
        bounds.append(t)
        t += w * scale
    bounds.append(LEAD + span)
    cs = [int(round(b * 100)) for b in bounds]  # cumulative, so no drift

    events, idx = [], 0
    for ch in chunk(words):
        first, last = idx, idx + len(ch)
        text = ""
        brk = len(" ".join(ch)) > LINE_BREAK_CHARS and len(ch) > 1
        split_at = (len(ch) + 1) // 2 if brk else None
        for j, wd in enumerate(ch):
            k = cs[idx + j + 1] - cs[idx + j]
            sep = "\\N" if (brk and j + 1 == split_at) else (" " if j + 1 < len(ch) else "")
            text += "{\\kf%d}%s%s" % (k, wd, sep)
        start, end = cs[first] / 100.0, cs[last] / 100.0
        events.append("Dialogue: 0,%s,%s,Karaoke,,0,0,0,,%s" % (ass_time(start), ass_time(end), text))
        idx = last

    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % W, "PlayResY: %d" % H,
             "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
             "[V4+ Styles]", "Format: " + ", ".join(STYLE_FORMAT)]
    for row in STYLES:
        lines.append("Style: " + ",".join(str(v) for v in row))
    lines += ["", "[Events]",
              "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    if headline:
        lines.append("Dialogue: 1,%s,%s,Headline,,0,0,0,,%s" %
                     (ass_time(0), ass_time(duration), wrap_headline(headline)))
    lines += events
    return "\n".join(lines) + "\n", words


def main(argv):
    pos = [a for i, a in enumerate(argv) if not a.startswith("-") and (i == 0 or not argv[i - 1].startswith("-"))]
    opt = lambda f: argv[argv.index(f) + 1] if f in argv and argv.index(f) + 1 < len(argv) else None
    if not pos:
        print(__doc__)
        return 2
    try:
        script = open(pos[0], encoding="utf-8").read()
    except OSError as e:
        print("Cannot read script: %s" % e)
        return 2
    dur = opt("--duration")
    mp3 = opt("--mp3")
    if dur:
        duration = float(dur)
    elif mp3:
        duration = probe_duration(mp3)
    else:
        print("Give --duration SECONDS or --mp3 FILE.")
        return 2
    out_path = opt("-o") or "captions.ass"
    text, words = build(script, duration, opt("--headline"))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    n = len(words)
    print("Wrote %s: %d words, %.1fs" % (out_path, n, duration))
    if not 65 <= n <= 80:
        print("WARNING: script is %d words. Target 65-80." % n)
    first = re.split(r"(?<=[.!?])\s+", clean(script))[0]
    if len(first.split()) > 12:
        print("WARNING: first sentence is %d words. Hook should be under 12." % len(first.split()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
