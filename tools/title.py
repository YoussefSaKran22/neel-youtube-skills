#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it. Arabic + English.

    python3 tools/title.py --title "..." --thumb "AI RAN IT"
    python3 tools/title.py titles.txt            # one per line, ranked
    python3 tools/title.py --title "..." --json
    python3 tools/title.py titles.txt --desktop 55 --mobile 28

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures. Arabic characters render a
little wider, so 45-55 and 25-30 are the safer Arabic targets; pass --desktop / --mobile for those.

Arabic has no capital letters, so the all-caps shouting check becomes a kashida-stretching and
repeated-punctuation check, which is what shouting looks like in Arabic.
"""
import json
import os
import re
import sys

from ytcommon import STOP, VAGUE, has_ar, norm, read_text, words
from ytcommon import reject_unknown
DESKTOP, MOBILE, HARD = 60, 40, 100


def check(title, thumb=None, desktop=DESKTOP, mobile=MOBILE):
    t = title.strip()
    n = len(t)
    ar = has_ar(t)
    issues, good = [], []
    if n > HARD:
        issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > desktop:
        issues.append(("length", f"{n} characters - desktop search cuts near {desktop}"
                                 + (" (Arabic: 45-55 reads better)" if ar else "")))
    else:
        good.append(f"{n} characters, inside the {desktop}-character desktop cut")
    if n > mobile:
        head = t[:mobile].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(caps) > 2:
        issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps:
        good.append(f"{len(caps)} all-caps word for emphasis")
    if "\u0640\u0640" in t:
        issues.append(("kashida", "kashida stretching reads as shouting in Arabic - take it out"))
    if any(p in t for p in ("!!", "??", "\u061f\u061f", "!\u061f")):
        issues.append(("punctuation", "repeated ! or ? - one is enough"))
    v = [w for w in words(t) if w in VAGUE]
    if v:
        issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    nums = re.findall(r"\d[\d,.]*%?", norm(t))
    if nums:
        good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    else:
        issues.append(("no-number", "no number, date or name - the most reliable single fix"))
    if t.rstrip().endswith(("?", "\u061f")):
        good.append("open question in the title")
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front:
        issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb:
        tw, hw = set(words(t)) - STOP, set(words(thumb)) - STOP
        shared = tw & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        else:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 3:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - three is the ceiling at feed size"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good, "arabic": ar}


def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100" + ("   [ar]" if r["arabic"] else ""))
    for k, m in r["issues"]:
        print(f"    x  {k:<12} {m}")
    for m in r["good"]:
        print(f"    ok              {m}")


def main():
    reject_unknown(sys.argv[1:], {"--desktop", "--json", "--mobile", "--thumb", "--title"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    opt = {}
    for flag in ("--title", "--thumb", "--desktop", "--mobile"):
        if flag in a:
            i = a.index(flag)
            if i + 1 >= len(a):
                print(__doc__)
                sys.exit(1)
            opt[flag] = a[i + 1]
    used = set(opt.values()) | set(opt)
    rest = [x for x in a if x not in used]
    desktop = int(opt.get("--desktop", DESKTOP))
    mobile = int(opt.get("--mobile", MOBILE))
    thumb = opt.get("--thumb")
    if "--title" in opt:
        if not opt["--title"].strip():
            print("\n  مفيش عنوان. اكتبه بعد --title، أو حط العناوين في ملف سطر سطر.\n")
            print("  Empty title.\n")
            sys.exit(1)
        rows = [check(opt["--title"], thumb, desktop, mobile)]
    elif rest and os.path.exists(rest[0]):
        rows = [check(l, thumb, desktop, mobile) for l in read_text(rest[0]).splitlines() if l.strip()]
    else:
        print(__doc__)
        sys.exit(1)
    if not rows:
        print("no titles found in that file")
        sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
        return
    for r in rows:
        show(r)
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
