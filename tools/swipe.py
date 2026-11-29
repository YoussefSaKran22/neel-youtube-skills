#!/usr/bin/env python3
"""swipe.py - rank collected videos by how far each beat its OWN channel, then name the formula.
Arabic + English.

    python3 tools/swipe.py collected.json
    python3 tools/swipe.py collected.json --min 2.0 --json

Input is a list you collected - one object per video:

    [{"channel":"Some Channel","title":"...","views":412000,"url":"...","duration":613}, ...]

Raw view counts rank channel size, not ideas. A 400k video on a 2M-subscriber channel is a normal
Tuesday; a 400k video on a channel whose median is 30k is the thing worth studying. So every video
is scored as a MULTIPLE OF ITS OWN CHANNEL'S MEDIAN, which needs at least four videos per channel to
mean anything - the tool says so rather than quietly ranking on noise.

The formula comes from tools/hooks.json, matched against the TITLE with the English and the Arabic
patterns. It is a judgement about the words on screen, not a claim about why the video worked.
"""
import json
import os
import re
import statistics
import sys

from ytcommon import norm, read_text
from ytcommon import reject_unknown
HERE = os.path.dirname(os.path.abspath(__file__))
FORMULAS = json.loads(read_text(os.path.join(HERE, "hooks.json")))["hooks"]


def _safe(pattern, text):
    try:
        return re.search(pattern, text, re.I) is not None
    except Exception:
        return False


def classify(title):
    nt = norm(title)
    scored = []
    for f in FORMULAS:
        n = sum(1 for p in f.get("match", []) if _safe(p, title))
        n += sum(1 for p in f.get("match_ar", []) if _safe(p, nt))
        if n:
            scored.append((n, f.get("name_ar", ""), f.get("name", "")))
    scored.sort(reverse=True)
    return (scored[0][1], scored[0][2]) if scored else ("غير مصنّف", "Unclassified")


def main():
    reject_unknown(sys.argv[1:], {"--json", "--min"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    lo = float(a[a.index("--min") + 1]) if "--min" in a else 1.5
    files = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    try:
        rows = json.loads(read_text(files[0]))
    except ValueError:
        print(f"\n  الملف ده مش JSON سليم: {files[0]}")
        print(f"  Not valid JSON: {files[0]}")
        print("  المطلوب ليستة فيها الفيديوهات اللي جمعتها (قناة، عنوان، مشاهدات) — الشكل في --help\n")
        sys.exit(1)
    if isinstance(rows, dict):
        rows = rows.get("videos", [])
    if not isinstance(rows, list) or not rows:
        print(f"\n  مفيش فيديوهات في الملف ده: {files[0]}")
        print("  المطلوب ليستة [ {...}, {...} ] — شوف: python3 tools/swipe.py --help\n")
        sys.exit(1)
    by = {}
    for r in rows:
        by.setdefault(r.get("channel", "?"), []).append(r)
    out, thin = [], []
    for ch, vids in by.items():
        views = [float(v.get("views", 0) or 0) for v in vids]
        med = statistics.median(views) if views else 0
        if len(vids) < 4:
            thin.append((ch, len(vids)))
            continue
        for v in vids:
            m = (float(v.get("views", 0) or 0) / med) if med else 0
            ar, en = classify(v.get("title", ""))
            out.append({"channel": ch, "title": v.get("title", ""), "views": int(v.get("views", 0) or 0),
                        "median": int(med), "multiple": round(m, 2), "formula": en,
                        "formula_ar": ar, "url": v.get("url", "")})
    out = [r for r in out if r["multiple"] >= lo]
    out.sort(key=lambda r: -r["multiple"])
    if as_json:
        print(json.dumps({"outliers": out, "skipped_thin_channels": thin}, indent=1, ensure_ascii=False))
        return
    print(f"\n  {len(rows)} videos across {len(by)} channels, outliers at {lo}x or better")
    print(f"  {len(rows)} فيديو على {len(by)} قناة، الخارجين عن المألوف من {lo}x وطالع\n")
    for r in out[:25]:
        print(f"    {r['multiple']:5.2f}x  {r['views']:>9,}  vs {r['median']:>9,} median   "
              f"{r['channel'][:22]:<22} {r['title'][:52]}")
        print(f"            {r['formula_ar']} / {r['formula']}")
    if not out:
        print("    nothing cleared the threshold - collect more per channel or lower --min")
    if thin:
        print(f"\n  skipped {len(thin)} channel(s) with under 4 videos collected - a median off one or")
        print("  two videos is not a median: " + ", ".join(f"{c} ({n})" for c, n in thin[:6]))
    counts = {}
    for r in out:
        counts[r["formula_ar"]] = counts.get(r["formula_ar"], 0) + 1
    if counts:
        print("\n  formulas among the outliers / الفورمة في الخارجين عن المألوف")
        for f, n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"    {n:2d}x  {f}")
    print()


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
