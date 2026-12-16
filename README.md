# Wealth Playbook Toolkit

Small, local-first Python utilities for planning and producing finance-focused short-form content.

**No API keys. No network calls. No model calls.** The included scripts use Python's standard library. The optional audio-duration workflow uses `ffprobe` from FFmpeg.

## What's included

### 1. Topic dedupe checker — `dedupe.py`

Compare a proposed topic against a plain-text history to reduce accidental repetition.

```bash
python3 dedupe.py "Why expense ratios quietly reduce returns"
python3 dedupe.py "Why expense ratios quietly reduce returns" --add
python3 dedupe.py "Candidate topic" --file my_topics.txt
```

- One topic per line in `topics_used.txt` (comments beginning with `#` are ignored).
- Prints `SAFE` or `DUPLICATE` and a useful match explanation.
- Exit codes: `0` safe, `1` duplicate, `2` usage or file error.
- `--add` appends only a topic classified as safe. Review the list periodically; this is a lightweight keyword heuristic, not semantic plagiarism detection.

### 2. Word-timed Shorts captions — `captions.py`

Generate an editable SubStation Alpha (`.ass`) caption file for a vertical 1080×1920 video.

```bash
python3 captions.py script.txt --duration 26.4 -o captions.ass
python3 captions.py script.txt --mp3 voiceover.mp3 --headline "Markets moved today" -o captions.ass
```

- Estimates word timing from word length and punctuation, scaled to the supplied audio duration.
- Adds optional headline text and karaoke-style word highlighting.
- With `--mp3`, requires `ffprobe` to be installed and available on PATH.
- Timing is an estimate, **not forced alignment**. Check the captions against the voiceover before publishing.
- The script warns when the word count or opening sentence is outside its suggested ranges.

## Requirements

- Python 3.8 or newer (standard library only).
- Optional: FFmpeg/ffprobe for automatic audio-duration detection.

No package installation is required.

## Quick start

1. Clone this repository.
2. Open a terminal in the repository folder.
3. Run either command above.
4. Review generated output before using it in a published video.

## Project status

These are small creator-workflow utilities, not investment research, financial advice, automated trading, or a guarantee of content performance. Topic matching is heuristic and caption timing needs human review.

## License

MIT. See [LICENSE](LICENSE).
