#!/usr/bin/env python3
"""hookscore.py - score a YouTube hook before you waste a take on it. Arabic + English.

Five properties, 0-100 each, and a verdict that is 60% the mean and 40% the weakest one. The
weakest-link weighting is deliberate: a hook with four strong properties and one dead one leaks at
the dead one, and averaging hides that.

    python3 tools/hookscore.py hooks.txt            # one hook per line, ranked
    python3 tools/hookscore.py --hook "one line"    # score a single hook
    python3 tools/hookscore.py --json hooks.txt     # machine-readable

Arabic is first-class here: the text is normalised (tashkeel stripped, alef/ya/ta-marbuta unified,
Arabic-Indic digits converted) before anything is counted, and the five properties read Arabic word
sets as well as English ones. The 21 formulas in hooks.json carry Arabic patterns next to the
English ones.

WHAT THIS CAN AND CANNOT TELL YOU. The original panel was measured against 74 real English
short-form hooks: it separates deliberately bad hooks from real ones well, and it separates one
creator's hits from their own misses barely at all. The Arabic rules were added by hand and are NOT
calibrated against Arabic data. Treat a low score as a reason to look again, never a high score as a
promise.
"""
import re
import json
import os
import sys

from ytcommon import CONCRETE, CLOSED, FILLER, VAGUE, YOU, STAKE, CURIOSITY, norm, words, read_text
from ytcommon import reject_unknown
HERE = os.path.dirname(os.path.abspath(__file__))
FORMULAS = json.loads(read_text(os.path.join(HERE, "hooks.json")))["hooks"]


def _clamp(v):
    return max(0, min(100, v))


def specificity(t):
    w = words(t)
    if not w:
        return 0
    nums = len(CONCRETE.findall(norm(t)))
    vague = sum(1 for x in w if x in VAGUE)
    filler = sum(1 for x in w if x in FILLER)
    s = 34 + nums * 22 - vague * 16 - filler * 5
    # A capitalised Latin word that is not sentence-initial reads as a named thing. Arabic has no
    # case, so this bonus simply does not apply there - say so rather than fake a proxy.
    s += min(18, 6 * sum(1 for x in t.split()[1:] if len(x) > 1 and x[:1].isupper() and x[:1].isascii()))
    return _clamp(s)


def address(t):
    w = words(t)
    n = sum(1 for x in w if x in YOU)
    first = 30 if any(x in YOU for x in w[:6]) else 0
    return _clamp(26 + n * 20 + first)


def stakes(t):
    w = words(t)
    n = sum(1 for x in w if x in STAKE)
    return _clamp(22 + n * 26 + (14 if CONCRETE.search(norm(t)) else 0))


def curiosity(t):
    w = words(t)
    n = sum(1 for x in w if x in CURIOSITY)
    q = 18 if t.strip().endswith(("?", "\u061f")) else 0
    closed = -18 if CLOSED.search(norm(t)) else 0
    return _clamp(24 + n * 17 + q + closed)


def brevity(t):
    n = len(words(t))
    if n == 0:
        return 0
    # Arabic packs more meaning per word than English, and Egyptian narration runs ~120-130 wpm,
    # so the comfortable band is 7-20 words instead of 9-24.
    lo, hi = (7, 20) if any("\u0600" <= c <= "\u06ff" for c in t) else (9, 24)
    if lo <= n <= hi:
        return 100
    if n < lo:
        return max(30, 100 - (lo - n) * 11)
    return max(10, 100 - (n - hi) * 7)


PROPS = [("SPECIFICITY", "التحديد", specificity), ("ADDRESS", "المخاطبة", address),
         ("STAKES", "الخسارة", stakes), ("CURIOSITY", "الفضول", curiosity),
         ("BREVITY", "الاختصار", brevity)]

FIX = {
    "SPECIFICITY": "بدّل صفة برقم أو اسم أو تاريخ / swap one adjective for a number, a name or a date",
    "ADDRESS": "قول «انت» في أول ست كلمات / say \"you\" in the first six words",
    "STAKES": "قول هيخسر إيه لو فضل زي ما هو / name what it costs them to keep doing it this way",
    "CURIOSITY": "اشيل النص اللي بيجاوب السؤال بنفسه / cut the half that answers itself",
    "BREVITY": "٧ لـ ٢٠ كلمة بالعربي، ٩ لـ ٢٤ بالإنجليزي / read it out loud and stop where you run out of breath",
}


def classify(t):
    """Best-matching formula. Counts English patterns on the raw text and Arabic ones on the
    normalised text, because Arabic patterns are written in normalised form."""
    nt = norm(t)
    best, hits = None, 0
    for f in FORMULAS:
        n = 0
        for p in f.get("match", []):
            if _safe(p, t):
                n += 1
        for p in f.get("match_ar", []):
            if _safe(p, nt):
                n += 1
        if n > hits:
            best, hits = f, n
    return best, hits


def _safe(pattern, text):
    try:
        return re.search(pattern, text, re.I) is not None
    except Exception:
        return False


def band(v):
    return "STRONG / قوي" if v >= 72 else "WORKABLE / مقبول" if v >= 55 else "WEAK / ضعيف"


def score(t):
    parts = {label: fn(t) for label, _, fn in PROPS}
    vals = list(parts.values())
    verdict = round(0.6 * (sum(vals) / len(vals)) + 0.4 * min(vals))
    f, hits = classify(t)
    return parts, verdict, f, hits


def report(t, parts, verdict, f, hits):
    print(f"\n  {t.strip()}")
    print(f"  {'-' * min(72, max(20, len(t.strip())))}")
    for label, ar, _ in PROPS:
        v = parts[label]
        print(f"    {label:<12} {ar:<9} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VERDICT':<12} {'الحكم':<9} {verdict:3d}  {band(verdict)}")
    name = (f.get("name_ar", "") + " / " + f.get("name", "")) if f else "Unclassified / غير مصنّف"
    print(f"    formula      {name}" + (f"  ({hits} pattern{'s' if hits != 1 else ''} matched)" if hits
                                       else "  (no formula matched - that is usually a summary, not a hook)"))
    low = min(parts, key=parts.get)
    print(f"    weakest      {low} - {FIX[low]}")


def main():
    reject_unknown(sys.argv[1:], {"--hook", "--json"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--hook" in a:
        i = a.index("--hook")
        if i + 1 >= len(a):
            print(__doc__)
            sys.exit(1)
        lines = [a[i + 1]]
    elif a and os.path.exists(a[0]):
        lines = [l for l in read_text(a[0]).splitlines() if l.strip()]
    elif a:
        print(f"\n  الملف مش موجود: {a[0]}")
        print(f"  File not found: {a[0]}\n")
        sys.exit(1)
    else:
        print(__doc__)
        sys.exit(1)
    if not lines:
        print("no hooks found in that file")
        sys.exit(1)
    out = []
    for t in lines:
        parts, verdict, f, hits = score(t)
        out.append({"hook": t.strip(), "properties": parts, "verdict": verdict,
                    "band": band(verdict).split(" / ")[0], "matched": hits,
                    "formula": f.get("name") if f else "Unclassified",
                    "formula_ar": f.get("name_ar") if f else "غير مصنّف"})
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps([{k: v for k, v in r.items() if k != "matched"} for r in out],
                         indent=1, ensure_ascii=False))
        return
    for r in out:
        f = next((x for x in FORMULAS if x.get("name") == r["formula"]), None)
        report(r["hook"], r["properties"], r["verdict"], f, r["matched"])
    if len(out) > 1:
        print(f"\n  winner / الأفضل: {out[0]['hook'].strip()}  ({out[0]['verdict']}, {out[0]['band']})\n")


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
