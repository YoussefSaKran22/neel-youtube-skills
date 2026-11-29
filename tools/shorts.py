#!/usr/bin/env python3
"""shorts.py - find the Shorts hiding inside a long video's transcript. Arabic + English.

    python3 tools/shorts.py transcript.srt
    python3 tools/shorts.py transcript.srt --min 20 --max 55 --top 5
    python3 tools/shorts.py transcript.srt --json
    python3 tools/shorts.py transcript.srt --md        # a table you can paste into a doc

A Short cut from a long video is not the best moment in it. It is a moment that survives without the
video around it, and that is a much smaller set. Three things make the set:

  OPENS ON A COMPLETE THOUGHT   the first cue can stand on its own, not "and that is why..."
  HAS A TURN                    a claim, a number, a date, or a "but" that complicates it
  ENDS ON A LINE                the last cue closes a sentence instead of trailing off

On top of that it prefers spans spoken at a pace a Short can carry, and it never returns two spans
that overlap. Every span starts and ends on a cue boundary, so its timecodes are the ones your editor
already has.

It reads .srt, .vtt and whisper .json, the same parser as deadair.py and chapters.py.

What it cannot do: it cannot see the frame. A span that reads well can still be unusable vertically -
a wide shot with the subject at the edge, text baked into the 16:9 frame, a face cropped at the chin.
Check the crop before you cut, and write a new first line: the long video's first line assumes context
a new viewer does not have. Score the new line with tools/hookscore.py.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import CONCRETE, mmss, reject_unknown, word_count, words   # noqa: E402
from deadair import load                                                # noqa: E402
from hookscore import score as hook_score                                # noqa: E402

# Words that mean the sentence started before the span did. A span that opens on one of these needs
# the line before it, and a Short has no line before it.
CONTINUE = {
    "و", "وبعدين", "بعدين", "كمان", "لكن", "بس", "علشان", "عشان", "لان", "لانه", "فـ", "ده", "دي",
    "دول", "كده", "يعني", "وبالتالي", "فبالتالي", "وطبعا", "زي", "وبرضه", "برضه",
    "and", "but", "so", "because", "which", "that", "then", "also", "however", "therefore",
}

# A turn: the sentence complicates, reverses or proves what came before it.
TURN = {
    "بس", "لكن", "لاكن", "الحقيقه", "المشكله", "السبب", "بالعكس", "المفاجاه", "اتضح", "طلع",
    "انما", "الا", "عكس", "الصدمه", "الغريب",
    "but", "however", "actually", "instead", "problem", "reason", "truth", "wrong", "except",
}

# A time reference or a callback means the line leans on something the viewer has already heard.
CONTINUE_PHRASE = re.compile(r"^(?:و|ف)?\s*(?:في نفس|في الوقت ده|زي ما قلت|وكما قلنا|كما قلنا|"
                             r"same time|as i said|back to)", re.I)

# The sign-off. A Short must not end on "see you next time": it ends on the line that pays off.
OUTRO = re.compile(r"أشوفك|اشوفك|في حكاية تانية|شكرا للمشاهدة|شكرًا للمشاهدة|اشترك في القناة|"
                   r"اللينك في الوصف|الرابط في الوصف|subscribe|see you next|thanks for watching", re.I)

TERMINAL = (".", "!", "?", "؟", "…", ":", "؛")


def first_word(text):
    w = words(text)
    if not w:
        return ""
    word = w[0]
    for pre in ("و", "ف"):
        if word.startswith(pre) and word[len(pre):] in CONTINUE:
            return word[len(pre):]
    return word


def ends_line(text):
    t = text.strip()
    return bool(t) and (t.endswith(TERMINAL) or len(words(t)) >= 4)


def is_outro(text):
    return bool(OUTRO.search(text))


def opens_clean(text):
    if CONTINUE_PHRASE.search(text.strip()):
        return False
    return first_word(text) not in CONTINUE


def has_turn(text):
    w = set(words(text))
    if w & TURN:
        return True
    return bool(CONCRETE.search(text))


def density_score(seconds, n_words):
    if seconds <= 0:
        return 0
    wps = n_words / seconds
    if 2.0 <= wps <= 3.6:
        return 100
    if wps < 2.0:
        return max(0, round(100 - (2.0 - wps) * 45))
    return max(0, round(100 - (wps - 3.6) * 35))


def candidates(cues, lo, hi):
    out = []
    n = len(cues)
    for i in range(n):
        start = cues[i][0]
        text = []
        for j in range(i, n):
            text.append(cues[j][2])
            dur = cues[j][1] - start
            if dur < lo:
                continue
            if dur > hi:
                break
            body = " ".join(text)
            first = cues[i][2]
            last = cues[j][2]
            n_words = word_count(body)
            hook = hook_score(first)[1]
            turn = 100 if has_turn(body) else 0
            opening = 100 if opens_clean(first) else 20
            nxt_clean = (j + 1 >= n) or opens_clean(cues[j + 1][2])
            if is_outro(last):
                ending = 0
            elif not ends_line(last):
                ending = 0
            else:
                ending = 100 if nxt_clean else 40      # the next cue continues the sentence
            if CONTINUE_PHRASE.search(last.strip()) or first_word(last) in CONTINUE:
                ending = min(ending, 40)               # the last cue opens a thought it does not close
            score = round(0.30 * hook + 0.25 * turn + 0.15 * opening + 0.15 * ending
                          + 0.15 * density_score(dur, n_words))
            if any(is_outro(cues[k][2]) for k in range(i, j + 1)):
                score = round(score * 0.75)      # a span that walks into the sign-off is not a Short
            out.append({"start": round(start, 2), "end": round(cues[j][1], 2),
                        "seconds": round(dur, 1), "first": first, "last": last,
                        "words": n_words, "hook": hook, "score": score,
                        "turn": bool(turn), "clean_open": bool(opening == 100),
                        "closes": bool(ending == 100)})
    return out


def pick(cands, top):
    cands = sorted(cands, key=lambda c: -c["score"])
    chosen = []
    for c in cands:
        if len(chosen) >= top:
            break
        if any(c["start"] < o["end"] and o["start"] < c["end"] for o in chosen):
            continue
        chosen.append(c)
    chosen.sort(key=lambda c: c["start"])
    return chosen


def main():
    reject_unknown(sys.argv[1:], {"--json", "--md", "--min", "--max", "--top"})
    a = sys.argv[1:]
    as_json = "--json" in a
    as_md = "--md" in a
    a = [x for x in a if x not in ("--json", "--md")]

    def num(flag, default):
        if flag not in a:
            return default
        i = a.index(flag)
        if i + 1 >= len(a):
            print(f"{flag} محتاج رقم ثواني / needs a number of seconds")
            sys.exit(1)
        try:
            return float(a[i + 1])
        except ValueError:
            print(f"{flag} محتاج رقم، وانت كتبت: {a[i + 1]}")
            print(f"{flag} needs a number, got: {a[i + 1]}")
            sys.exit(1)

    lo = num("--min", 20.0)
    hi = num("--max", 55.0)
    top = int(num("--top", 5))
    if lo >= hi:
        print("--min لازم تكون أصغر من --max / --min must be smaller than --max")
        sys.exit(1)
    taken = set()
    for flag in ("--min", "--max", "--top"):
        if flag in a:
            i = a.index(flag)
            taken.add(a[i + 1] if i + 1 < len(a) else "")
    files = [x for x in a if x not in taken and not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    cues = load(files[0])
    if len(cues) < 4:
        print("مفيش مقاطع كفاية في الملف ده — الترانسكريبت فاضي؟")
        print("Not enough cues in that transcript to cut from.")
        sys.exit(1)
    total = cues[-1][1]
    cands = candidates(cues, lo, hi)
    if not cands:
        print(f"مفيش مقطع بين {lo:.0f} و {hi:.0f} ثانية في الترانسكريبت ده (طوله {mmss(total)}).")
        print(f"No span between {lo:.0f}s and {hi:.0f}s in that transcript "
              f"(it is {mmss(total)} long). Try a smaller --min.")
        sys.exit(1)
    chosen = pick(cands, top)
    out = {"source": files[0], "cues": len(cues), "duration": round(total, 2),
           "min": lo, "max": hi, "candidates": len(cands), "shorts": chosen}
    if as_json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if as_md:
        print("| # | من | إلى | الطول | أول سطر | آخر سطر | السكور |")
        print("| --- | --- | --- | --- | --- | --- | --- |")
        for n, c in enumerate(chosen, 1):
            print(f"| {n} | {mmss(c['start'])} | {mmss(c['end'])} | {c['seconds']:.0f}s "
                  f"| {c['first'].replace('|', '/')} | {c['last'].replace('|', '/')} | {c['score']} |")
        print(f"\n{len(chosen)} من {len(cands)} مرشح. الأرقام من الترانسكريبت، والكادر الرأسي بالعين.")
        return
    print(f"\n  {files[0]}   {len(cues)} مقطع   المدة {mmss(total)}   "
          f"{len(cands)} مرشح بين {lo:.0f} و {hi:.0f} ثانية")
    print(f"  SHORTS CANDIDATES / مرشحين الشورتس — أفضل {len(chosen)}\n")
    for n, c in enumerate(chosen, 1):
        why = []
        if c["clean_open"]:
            why.append("بيفتح على فكرة كاملة / opens clean")
        if c["turn"]:
            why.append("فيه تحويلة / has a turn")
        if c["closes"]:
            why.append("بينتهي بجملة / ends on a line")
        print(f"  {n}. {mmss(c['start'])} → {mmss(c['end'])}  ({c['seconds']:.0f} ثانية، "
              f"{c['words']} كلمة)   سكور {c['score']}")
        print(f"     أول سطر: {c['first'][:110]}")
        print(f"     آخر سطر: {c['last'][:110]}")
        print(f"     فيه: {' + '.join(why) if why else 'مفيش — ده مرشح ضعيف، شوف اللي بعده'}")
        print()
    print("  التوقيت من الترانسكريبت، مش من التسجيل النهائي. راجع الكادر الرأسي بإيدك:")
    print("  اللي بيتقص من إطار ١٦:٩، ونص على الشاشة متكرر، ووش مقصوص.")
    print("  واكتب أول سطر جديد لكل واحد — سطر الفيديو الطويل بيفترض سياق مش موجود.")
    print("  The timecodes come from the transcript, not the final cut. Check the vertical crop")
    print("  yourself, and write a new first line for each one, then score it with hookscore.py.\n")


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
