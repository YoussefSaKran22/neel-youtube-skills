#!/usr/bin/env python3
"""retention.py - read a YouTube Studio audience-retention export and find the leaks. Arabic + English.

    python3 tools/retention.py retention.csv
    python3 tools/retention.py retention.csv --transcript transcript.srt   # names what was said
    python3 tools/retention.py retention.csv --transcript transcript.srt --duration 613
    python3 tools/retention.py retention.csv --json

A CSV exported with positions as PERCENTAGES needs --duration (the video length in seconds) before
the tool can say which second a cliff is at, or match the transcript to it. Without it you still get
the leak, the cliffs and the slide, but the cliffs are reported as positions, not seconds.

Get the file from Studio: Analytics -> a video -> Engagement -> the audience-retention chart ->
the download icon -> "Audience retention". Two columns, a position and a percentage still watching.
The position column is read in all three shapes it comes in: Studio's 0..1 elapsed ratio, a
0..100 percentage, or seconds.

It reports three things, because they are three different problems with three different fixes:
  HOOK LEAK    what you lost in the first 30 seconds
  CLIFFS       single steep drops - a specific moment people left at
  SLIDE        the steady bleed rate across the flat middle

With --transcript it prints what you were saying at each cliff, which is the only version of this
report you can act on without scrubbing the video yourself. Arabic transcripts work here: cue
matching goes through the same parser and normaliser as the other tools.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deadair import load as load_cues          # noqa: E402


def load_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.reader(fh):
            nums = []
            for c in r:
                c = c.strip().replace("%", "").replace(",", "")
                try:
                    nums.append(float(c))
                except ValueError:
                    nums.append(None)
            vals = [n for n in nums if n is not None]
            if len(vals) >= 2:
                rows.append((vals[0], vals[1]))
    return rows


def main():
    reject_unknown(sys.argv[1:], {"--duration", "--json", "--transcript"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    vals = {}
    for flag in ("--transcript", "--duration"):
        if flag in a:
            i = a.index(flag)
            if i + 1 >= len(a):
                print(__doc__)
                sys.exit(1)
            vals[flag] = a[i + 1]
    tr = vals.get("--transcript")
    dur = float(vals["--duration"]) if "--duration" in vals else None
    taken = set(vals.values()) | set(vals)
    files = [x for x in a if x not in taken and not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    rows = load_csv(files[0])
    if len(rows) < 8:
        print("could not read at least 8 data points from that csv")
        sys.exit(1)
    xs = [r[0] for r in rows]
    ys = [r[1] for r in rows]
    # The position column comes in three shapes: Studio's "Elapsed video time ratio" (0..1), a
    # percentage (0..100), or seconds. Scale the ratio first, then use --duration to tell seconds
    # from percentages, because a short video's seconds axis also fits under 100.
    if 0.011 < max(xs) <= 1.05:
        xs = [x * 100.0 for x in xs]
        rows = list(zip(xs, ys))
    pct_axis = max(xs) <= 100.5
    if dur and max(xs) < 99.5 and abs(max(xs) - dur) <= max(2.0, 0.02 * dur):
        pct_axis = False

    def at(x):
        return (x / 100.0 * dur) if (pct_axis and dur) else x

    start = ys[0] or 100.0
    cutoff = 30.0 if not pct_axis else (30.0 / dur * 100 if dur else 10.0)
    hook_end = min((y for x, y in rows if x <= cutoff), default=start)
    hook_leak = start - hook_end
    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = xs[i] - xs[i - 1] or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    drops.sort(reverse=True)
    cliffs = [{"from": round(a1, 2), "to": round(b1, 2), "lost": round(d, 2),
               "at_seconds": round(at(a1), 1) if (not pct_axis or dur) else None}
              for _, a1, b1, d in drops[:5] if d > 0.8]
    mid = [d for _, x0, _, d in drops if x0 > cutoff]
    slide = sum(mid) / len(mid) if mid else 0
    said = {}
    if tr and os.path.exists(tr):
        cues = load_cues(tr)
        for c in cliffs:
            if c["at_seconds"] is None:
                continue
            t = c["at_seconds"]
            near = [q[2] for q in cues if q[0] <= t + 4 and q[1] >= t - 4]
            said[str(c["from"])] = " ".join(near)[:140]
    out = {"points": len(rows), "start": start, "hook_leak": round(hook_leak, 2),
           "end": ys[-1], "cliffs": cliffs, "slide_per_unit": round(slide, 3), "said": said}
    unmatched = bool(tr) and not said and any(c["at_seconds"] is None for c in cliffs)
    if as_json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    print(f"\n  {files[0]}   {len(rows)} points   {ys[0]:.1f}% -> {ys[-1]:.1f}%\n")
    verdict = "healthy / صحي" if hook_leak < 25 else "leaking / بيسرّب" if hook_leak < 40 else "severe / كارثة"
    print(f"  HOOK LEAK / تسريب البداية   {hook_leak:.1f}% lost in the opening   [{verdict}]")
    print("              under 25 is healthy for this length. Fix the first line before anything else.\n")
    print("  CLIFFS / المنحدرات          the moments people actually left")
    for c in cliffs:
        where = f"{c['at_seconds']:.0f}s" if c["at_seconds"] is not None else f"{c['from']}"
        tail = f'   "{said.get(str(c["from"]), "")}"' if said else ""
        print(f"    -{c['lost']:5.1f}%  at {where:>8}{tail}")
    if not cliffs:
        print("    none steeper than 0.8% - the loss is all slide, not moments")
    if unmatched:
        print("    (الترانسكريبت مش متوصل بالتلال: الـCSV بالنسب المئوية. زوّد --duration ثواني الفيديو.)")
        print("    (Transcript not matched: CSV positions are percentages - pass --duration.)")
    print(f"\n  SLIDE / الانزلاق            {slide:.3f}% per unit across the middle")
    print("              a flat slide is pacing, not content. Cut the middle, do not rewrite it.\n")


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
