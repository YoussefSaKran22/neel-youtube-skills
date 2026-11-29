#!/usr/bin/env python3
"""scriptcheck.py - read a script the way the pack says a script should read. Arabic + English.

    python3 tools/scriptcheck.py script.md
    python3 tools/scriptcheck.py script.md --target 420 --wpm 125
    python3 tools/scriptcheck.py script.md --profile profile/voice.md
    python3 tools/scriptcheck.py script.md --json
    python3 tools/scriptcheck.py script.md --strict      # exit 1 when something needs fixing

Nine things, each with a verdict and one line saying what to do about it:

  HOOK        the first spoken line, scored with the same scorer as hookscore.py
  OPENING     openers this pack forbids: "النهارده هنتكلم عن", "في عالم اليوم", "دعونا", a channel
              intro, a subscribe ask in the first hundred words
  TURN        does a line early on say what the video actually does
  LENGTH      words, and the runtime that comes out of them at --wpm
  SENTENCES   average and longest, because a sentence you cannot say in one breath gets cut in edit
  FILLER      امم، يعني، طيب، خلاص and their English cousins
  FOREIGN     Latin words inside an Arabic script, the ones that make a script sound translated
  NUMBERS     every figure in the script, because a figure without a source is not ready
  CLOSING     a sign-off instead of a payoff, and whether the on-screen notes are there at all

With --profile it also flags the words in "كلمات مش بتقولها" from profile/voice.md.

Nothing here judges whether the idea is good. It judges whether the script is ready to be read out
loud, which is the part that can be checked without taste.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import lang, read_text, reject_unknown, word_count, words   # noqa: E402
from hookscore import FIX, PROPS, score as hook_score, band                       # noqa: E402

BANNED_OPENERS = [
    r"النهارده هنتكلم عن", r"النهاردة هنتكلم عن", r"في الفيديو ده هنتكلم", r"في عالم اليوم",
    r"دعونا", r"دعنا نبدأ", r"قبل ما نبدأ", r"في الفيديو ده هنعرف", r"أهلاً بيكم في قناة",
    r"اهلا بيكم في قناة", r"مرحباً بكم في قناة",
    r"in today'?s video", r"let'?s dive in", r"before we (start|begin)", r"welcome back to",
]
SUBSCRIBE = [r"اشترك في القناة", r"اشتركوا في القناة", r"اعمل لايك", r"subscribe", r"like and subscribe"]
SIGN_OFF = [r"أشوفك", r"اشوفك", r"في الفيديو الجاي", r"في الحلقة الجاية", r"شكرا للمشاهدة",
            r"شكرًا للمشاهدة", r"سلام عليكم", r"see you next", r"thanks for watching"]
TURN_HINT = [r"هنتكلم", r"هنشوف", r"الحكاية", r"الفيديو ده", r"تعالى", r"خليني", r"هوريك",
             r"هحكيلك", r"here'?s", r"this video", r"let me show"]
SCREEN = re.compile(r"\[\s*(?:على الشاشة|on screen|شاشة|b-?roll|لقطة)\s*[:：]", re.I)
SENT_SPLIT = re.compile(r"(?<=[.!?؟…])\s+|\n{2,}")
DIGITS = re.compile(r"[0-9\u0660-\u0669]+")

# Only hesitation: words that carry nothing on their own. Ordinary Egyptian words like كده or زي are
# not filler, and counting them would make every script look padded.
HESITATION = {
    "امم", "اه", "اها", "يعني", "طيب", "خلاص", "بصراحه", "تمام", "اوكيه", "اوكي", "ماشي", "يلا",
    "um", "uh", "er", "ah", "okay", "basically", "literally", "actually",
}


def strip_markup(text):
    """Drop headings, bold markers and screen-note-only lines: none of them are spoken."""
    keep = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("[") and s.endswith("]"):
            continue
        keep.append(re.sub(r"\*\*|__|`", "", s))
    return "\n".join(keep)


def sentences(text):
    body = re.sub(r"\[[^\]]*\]", " ", strip_markup(text))   # screen notes are not spoken
    return [s.strip() for s in SENT_SPLIT.split(body) if len(words(s)) >= 2]


def never_words(profile_path):
    """The 'words I never use' block from voice.md.

    The block is written for a human: quoted phrases, sometimes with an explanation after them
    ("«الطعام» لما أقصد «الأكل»"). Only the quoted phrase before such an explanation is a banned
    word; the one after it is the replacement.
    """
    if not profile_path or not os.path.exists(profile_path):
        return []
    raw = read_text(profile_path)
    m = re.search(r"##[^\n]*كلمات مش بتقولها[^\n]*\n(.*?)(?:\n##|\Z)", raw, re.S)
    if not m:
        return []
    out, seen = [], set()

    def push(w):
        w = w.strip().strip("«»\"'.,").strip()
        if 2 <= len(w) <= 40 and len(w.split()) <= 5 and w not in seen and "TODO" not in w:
            seen.add(w)
            out.append(w)

    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or "TODO" in line:
            continue
        head = line.split("لما أقصد")[0].split("when i mean")[0]
        quoted = re.findall(r"«([^»]{2,40})»", head)
        if quoted:
            for q in quoted:
                push(q)
        elif len(words(head)) <= 4:
            push(head.lstrip("-•* ").strip())
    return out


def main():
    reject_unknown(sys.argv[1:], {"--json", "--md", "--target", "--wpm", "--profile", "--strict"})
    a = sys.argv[1:]
    as_json = "--json" in a
    as_md = "--md" in a
    strict = "--strict" in a
    a = [x for x in a if x not in ("--json", "--md", "--strict")]

    def val(flag, default):
        if flag not in a:
            return default
        i = a.index(flag)
        if i + 1 >= len(a):
            print(f"{flag} محتاج قيمة / needs a value")
            sys.exit(1)
        return a[i + 1]

    target = val("--target", None)
    wpm = val("--wpm", "125")
    profile = val("--profile", None)
    try:
        target = float(target) if target is not None else None
        wpm = float(wpm)
    except ValueError:
        print("--target و --wpm محتاجين أرقام / --target and --wpm need numbers")
        sys.exit(1)
    taken = {v for v in (val("--target", None), val("--wpm", None), profile) if v}
    files = [x for x in a if x not in taken and not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    text = read_text(files[0])
    spoken = re.sub(r"\[[^\]]*\]", " ", strip_markup(text))
    n_words = word_count(spoken)
    if n_words < 20:
        print("السكريبت قصير أوي — أقل من ٢٠ كلمة مش سكريبت.")
        print("That is under twenty spoken words; that is not a script yet.")
        sys.exit(1)

    checks = []

    def add(key, ar, en, status, detail, fix=""):
        checks.append({"check": key, "ar": ar, "en": en, "status": status,
                       "detail": detail, "fix": fix})

    sents = sentences(text)
    first = sents[0] if sents else ""
    parts, verdict, formula, hits = hook_score(first)
    weakest = min(parts, key=parts.get)
    add("HOOK", "الهوك", "hook", "ok" if verdict >= 55 else "fix",
        f"{verdict} {band(verdict)} — «{first[:90]}»",
        f"{weakest}: {FIX[weakest]}" if verdict < 55 else "")

    opening = " ".join(sents[:4])
    hit = [p for p in BANNED_OPENERS if re.search(p, opening, re.I)]
    sub_hit = [p for p in SUBSCRIBE if re.search(p, " ".join(sents[:6]), re.I)]
    if hit or sub_hit:
        add("OPENING", "البداية", "opening", "fix",
            "، ".join(hit + sub_hit) or "", "اشيلها. الفيديو بيسرّب عند التلاتين ثانية بسببها.")
    else:
        add("OPENING", "البداية", "opening", "ok", "مفيش مقدمة قناة ولا طلب اشتراك في الأول", "")

    early = " ".join(sents[:6])
    turn = [p for p in TURN_HINT if re.search(p, early, re.I)]
    add("TURN", "التحويلة", "turn", "ok" if turn else "warn",
        "في سطر بيقول الفيديو بيعمل إيه" if turn else "مفيش سطر بيقول الفيديو بيعمل إيه",
        "" if turn else "زوّد جملة واحدة بعد الهوك: الفيديو ده هيعمل إيه، وابدأ تنفّذ فورًا.")

    est = n_words / wpm * 60 if wpm else 0
    dur = f"{int(est // 60)}:{int(est % 60):02d}"
    if target:
        diff = est - target
        status = "ok" if abs(diff) <= max(15, target * 0.1) else "warn"
        detail = f"{n_words} كلمة ≈ {dur} على {wpm:.0f} كلمة/دقيقة، والهدف {int(target // 60)}:{int(target % 60):02d}"
        fix = "" if status == "ok" else ("طويل" if diff > 0 else "قصير") + f" بحوالي {abs(int(diff))} ثانية"
    else:
        status, detail, fix = "ok", f"{n_words} كلمة ≈ {dur} على {wpm:.0f} كلمة/دقيقة", ""
    add("LENGTH", "الطول", "length", status, detail, fix)

    lens = [word_count(s) for s in sents] or [0]
    longest = max(lens)
    limit = 25 if lang(text) != "en" else 32
    avg = sum(lens) / len(lens)
    add("SENTENCES", "الجمل", "sentences",
        "ok" if longest <= limit else "warn",
        f"متوسط {avg:.1f} كلمة، وأطول جملة {longest} كلمة (الحد {limit})",
        "" if longest <= limit else "اقسم أطول جملة. الجملة اللي مش بتتقال في نفس واحد بتتقص في المونتاج.")

    fill = [w for w in words(spoken) if w in HESITATION]
    rate = len(fill) / n_words * 100
    top = sorted({w for w in fill}, key=lambda w: -fill.count(w))[:5]
    add("FILLER", "الحشو", "filler",
        "ok" if rate < 1.2 else "warn",
        f"{len(fill)} كلمة حشو ({rate:.1f} لكل ١٠٠ كلمة)" + (f": {'، '.join(top)}" if top else ""),
        "" if rate < 1.2 else "امسح اللي مش بيضيف. الحشو بيتحسب في الطول وبيبطّأ الإيقاع.")

    latin = sorted({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'’-]{1,}", spoken)})
    latin = [w for w in latin if w not in {"ok", "tv", "url"}]
    add("FOREIGN", "كلمات أجنبية", "foreign",
        "ok" if len(latin) <= 3 else "warn",
        f"{len(latin)} كلمة لاتينية" + (f": {'، '.join(latin[:8])}" if latin else ""),
        "" if len(latin) <= 3 else "لو ليها مقابل عربي، استخدمه. الكلمة الأجنبية بتكسر الصوت.")

    nums = sorted(set(DIGITS.findall(spoken)))
    add("NUMBERS", "الأرقام", "numbers",
        "warn" if nums else "ok",
        f"{len(nums)} رقم في السكريبت: {'، '.join(nums[:8])}" if nums else "مفيش أرقام",
        "شغّل tools/claims.py وحدد مصدر كل رقم قبل التسليم." if nums else "")

    tail = sents[-1] if sents else ""
    sign = [p for p in SIGN_OFF if re.search(p, tail, re.I)]
    screens = len(SCREEN.findall(text))
    if sign:
        add("CLOSING", "القفلة", "closing", "fix", f"«{tail[:80]}»",
            "اقفل بالمكافأة أو بسؤال، مش بـ«أشوفك في الفيديو الجاي».")
    else:
        add("CLOSING", "القفلة", "closing", "ok", f"«{tail[:80]}»", "")
    add("SCREEN", "على الشاشة", "on screen", "ok" if screens else "warn",
        f"{screens} ملاحظة على الشاشة" if screens else "مفيش ولا ملاحظة [على الشاشة: ...]",
        "" if screens else "راس بيتكلم من غير حاجة تتشاف يبقى بودكاست. اكتب إيه اللي على الشاشة.")

    if profile:
        nevers = never_words(profile)
        found = [w for w in nevers if re.search(re.escape(w), spoken)]
        add("PROFILE", "كلمات مش بتقولها", "never-words",
            "fix" if found else "ok",
            ("لقيت: " + "، ".join(found[:6])) if found else
            (f"{len(nevers)} كلمة من الملف، مفيش ولا واحدة في السكريبت" if nevers else
             "مفيش قايمة كلمات في الملف"),
            "دي كلمات قايل إنه مش بيقولها. بدّلها." if found else "")

    fixes = [c for c in checks if c["status"] == "fix"]
    warns = [c for c in checks if c["status"] == "warn"]
    out = {"source": files[0], "words": n_words, "wpm": wpm,
           "estimated_seconds": round(est, 1), "target": target,
           "checks": checks, "fix": len(fixes), "warn": len(warns)}
    if as_json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if as_md:
        print("| الفحص | الحالة | النتيجة | التصليح |")
        print("| --- | --- | --- | --- |")
        for c in checks:
            state = {"ok": "تمام", "warn": "بص عليه", "fix": "يتصلح"}[c["status"]]
            print(f"| {c['ar']} | {state} | {c['detail'].replace('|', '/')} | {c['fix'].replace('|', '/')} |")
        print(f"\n{len(fixes)} يتصلح، {len(warns)} بص عليهم. {n_words} كلمة ≈ {dur}.")
        return
    print(f"\n  {files[0]}   {n_words} كلمة   ≈ {dur} على {wpm:.0f} كلمة/دقيقة")
    print("  SCRIPT CHECK / فحص السكريبت\n")
    mark = {"ok": "  ok ", "warn": "  !  ", "fix": "  x  "}
    for c in checks:
        print(f"{mark[c['status']]} {c['ar']} / {c['check']:<10} {c['detail']}")
        if c["fix"]:
            print(f"       ← {c['fix']}")
    print()
    if fixes:
        print(f"  {len(fixes)} حاجة تتصلح قبل التسليم، و{len(warns)} بص عليهم.")
    elif warns:
        print(f"  مفيش حاجة واقفة. {len(warns)} حاجة تستاهل نظرة.")
    else:
        print("  السكريبت نضيف على القواعد دي. الفكرة نفسها مش شغل الأداة.")
    print("  الأداة بتقرا القواعد، مش بتقرا الفكرة. الحكم النهائي لصاحب القناة.\n")
    if strict and fixes:
        sys.exit(1)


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
