#!/usr/bin/env python3
"""chapters.py - YouTube chapters from a timestamped transcript. Arabic + English.

    python3 tools/chapters.py transcript.srt
    python3 tools/chapters.py transcript.srt --target 8 --json

Prints a description block you can paste straight under a video. YouTube's own rules, enforced here
rather than assumed: the list must start at 00:00, needs at least three entries, and each chapter
must be at least 10 seconds long. A block that breaks any of those silently does not become chapters,
which is why this checks instead of trusting.

Boundaries come from the gaps - the pauses you actually took between sections - scored by how long
the pause was and how much the vocabulary changes across it. It is a first draft you retitle, not a
summariser.

Arabic: keywords come from a Unicode-aware tokenizer (ytcommon.words), so Arabic sections get real
topic words instead of an empty title. The stop list includes the Egyptian function words that would
otherwise top every list (اللي، ده، يعني، عشان ...).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402
from deadair import load                      # same parser, one implementation
from ytcommon import STOP, mmss, words        # noqa: E402


def keywords(text):
    return {w for w in words(text) if len(w) >= 4 and w not in STOP}


def build(cues, target=7):
    """Chapter candidates from cues: (chapters, valid). Same rules YouTube states: three or more,
    the first at 00:00, and every chapter at least ten seconds long."""
    if len(cues) < 6:
        return [], False
    dur = cues[-1][1]
    cand = []
    for i in range(1, len(cues)):
        gap = cues[i][0] - cues[i - 1][1]
        before = " ".join(c[2] for c in cues[max(0, i - 12):i])
        after = " ".join(c[2] for c in cues[i:i + 12])
        kb, ka = keywords(before), keywords(after)
        shift = 1 - (len(kb & ka) / len(kb | ka)) if (kb | ka) else 0
        cand.append((gap * 1.6 + shift * 3.2, cues[i][0], i))
    cand.sort(reverse=True)
    picked, MIN = [0.0], 10.0
    for _, t, i in cand:
        if len(picked) >= target:
            break
        if all(abs(t - p) >= MIN for p in picked) and dur - t >= MIN:
            picked.append(t)
    picked.sort()
    chapters = []
    for n, t in enumerate(picked):
        end = picked[n + 1] if n + 1 < len(picked) else dur
        text = " ".join(c[2] for c in cues if c[0] >= t and c[1] <= end)
        kw = [w for w in keywords(text) if not w.isdigit()]
        kw.sort(key=lambda w: -text.lower().count(w))
        top = kw[:3]
        top.sort(key=lambda w: text.lower().find(w))      # read in the order they were said
        title = " ".join(w.capitalize() for w in top) or "Section"
        chapters.append({"start": round(t, 2), "label": mmss(t), "draft_title": title,
                         "seconds": round(end - t, 2)})
    ok = len(chapters) >= 3 and chapters[0]["start"] == 0 and all(c["seconds"] >= MIN for c in chapters)
    return chapters, ok


def main():
    reject_unknown(sys.argv[1:], {"--json", "--target"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    target = int(a[a.index("--target") + 1]) if "--target" in a else 7
    rest = [x for x in a if not x.startswith("--") and not x.isdigit()]
    if not rest or not os.path.exists(rest[0]):
        print(__doc__)
        sys.exit(1)
    cues = load(rest[0])
    if len(cues) < 6:
        print("too few cues to chapter")
        sys.exit(1)
    chapters, ok = build(cues, target)
    if as_json:
        print(json.dumps({"valid": ok, "chapters": chapters}, indent=1, ensure_ascii=False))
        return
    print()
    for c in chapters:
        print(f"  {c['label']} {c['draft_title']}")
    print(f"\n  {len(chapters)} chapters"
          f"{'' if ok else '  -- INVALID: YouTube needs 3+, a 00:00 first entry and 10s minimum each'}")
    print("  Retitle every line before pasting. These are the topic words, not your words.")
    print("  غيّر عنوان كل سطر قبل ما تلزق. دي كلمات الموضوع، مش كلامك.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  تمام، وقفت. / Stopped.")
        sys.exit(1)
    except (OSError, ValueError, ZeroDivisionError) as e:
        print(f"\n  مش عارف أكمّل: {e}")
        print(f"  Could not continue: {e}")
        print("  راجع المسار أو الرقم اللي كتبته. / Check the path or the number you typed.\n")
        sys.exit(1)
