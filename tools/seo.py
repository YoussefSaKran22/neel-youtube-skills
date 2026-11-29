#!/usr/bin/env python3
"""seo.py - build or check a YouTube description, tags and hashtags. Arabic + English.

    python3 tools/seo.py --title "..." --script script.md                 # build a draft
    python3 tools/seo.py --title "..." --script script.md --transcript t.srt
    python3 tools/seo.py description.txt --title "..."                    # check what you wrote
    python3 tools/seo.py --title "..." --tags "طماطم, تاريخ الأكل, مطبخ"
    python3 tools/seo.py description.txt --json

The rules it checks are the ones YouTube documents (Help Center and Data API, read November 2026):

  description   5,000 characters, no < or >
  first lines   what shows before "Show more": a few lines, so the promise has to be in them
  hashtags      up to three appear above the title; more than 60 on a video and all of them are
                ignored. Many sites still say 15; that number is out of date
  chapters      first timestamp 00:00, three or more, ascending, ten seconds each
  tags          500 characters for the whole list, and the count includes the commas and the two
                quotes YouTube adds around any tag that contains a space
  title         100 characters, no < or >

Build mode writes a draft you still have to edit: the first line is taken from the script, the
chapters come from the transcript, and the links block is a placeholder on purpose. It does not
invent claims, sources or numbers, and it does not guess your links.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import STOP, read_text, reject_unknown, strip_markup, words   # noqa: E402
from deadair import load                                                             # noqa: E402
from chapters import build as build_chapters                                         # noqa: E402

HASHTAG = re.compile(r"#[\w\u0600-\u06FF_]+", re.UNICODE)
STAMP = re.compile(r"^\s*(\d{1,2}:\d{2}(?::\d{2})?)\s*(.*)$")
BAD_OPENERS = [r"النهارده هنتكلم", r"النهاردة هنتكلم", r"في عالم اليوم", r"دعونا", r"قبل ما نبدأ",
               r"in today'?s video", r"let'?s dive in", r"welcome back to"]
DESC_MAX = 5000
TITLE_MAX = 100
TAGS_MAX = 500
HASHTAG_MAX = 60


def stamp_seconds(s):
    parts = [int(p) for p in s.split(":")]
    return parts[0] * 3600 + parts[1] * 60 + parts[2] if len(parts) == 3 else parts[0] * 60 + parts[1]


def tags_budget(tags):
    """YouTube counts the tag text, a comma between tags, and two quotes around a tag with a space."""
    total = 0
    for i, t in enumerate(tags):
        t = t.strip()
        if not t:
            continue
        total += len(t) + (2 if " " in t else 0) + (1 if i else 0)
    return total


def keywords(text, n=8):
    out, seen = [], set()
    for w in words(text):
        if len(w) < 3 or w in STOP or w.isdigit() or w in seen:
            continue
        seen.add(w)
        out.append(w)
    return out[:n]


def analyse_description(text, title=None, tags=None):
    checks = []

    def add(key, ar, status, detail, fix=""):
        checks.append({"check": key, "ar": ar, "status": status, "detail": detail, "fix": fix})

    n = len(text)
    add("LENGTH", "الطول", "ok" if n <= DESC_MAX else "fix",
        f"{n} من {DESC_MAX} حرف",
        "" if n <= DESC_MAX else f"اشيل {n - DESC_MAX} حرف. الحد ٥٠٠٠.")

    bad = [p for p in BAD_OPENERS if re.search(p, text[:200], re.I)]
    head = " ".join(text.strip().splitlines()[:3])[:200]
    first_line = text.strip().splitlines()[0] if text.strip() else ""
    status = "fix" if bad else ("warn" if len(first_line) < 25 else "ok")
    add("FIRST", "أول سطور", status,
        (f"مقدمة محرّمة: {bad[0]}" if bad else f"«{head[:90]}»"),
        "دي اللي بتظهر قبل «عرض المزيد». لازم فيها الوعد، مش مقدمة."
        if bad or len(first_line) < 25 else "")

    ht = HASHTAG.findall(text)
    add("HASHTAGS", "الهاشتاجات",
        "fix" if len(ht) > HASHTAG_MAX else "ok",
        f"{len(ht)} هاشتاج" + (f": {' '.join(ht[:6])}" if ht else ""),
        f"أكتر من {HASHTAG_MAX} وهيتجاهلهم كلهم. تلاتة بتظهر فوق العنوان."
        if len(ht) > HASHTAG_MAX else ("مفيش هاشتاجات — تلاتة بتظهر فوق العنوان." if not ht else ""))

    stamps = []
    for line in text.splitlines():
        m = STAMP.match(line)
        if m:
            stamps.append((stamp_seconds(m.group(1)), m.group(1), m.group(2).strip()))
    if stamps:
        problems = []
        if stamps[0][0] != 0:
            problems.append("أول واحد مش 00:00")
        if len(stamps) < 3:
            problems.append("أقل من تلات فصول")
        ascending = all(stamps[i][0] > stamps[i - 1][0] for i in range(1, len(stamps)))
        if not ascending:
            problems.append("الترتيب مش تصاعدي")
        if ascending:
            short = [s[1] for i, s in enumerate(stamps)
                     if i + 1 < len(stamps) and stamps[i + 1][0] - s[0] < 10]
            if short:
                problems.append(f"فصل أقل من ١٠ ثواني: {short[0]}")
        add("CHAPTERS", "الفصول", "fix" if problems else "ok",
            f"{len(stamps)} فصل" + (f" — {'، '.join(problems)}" if problems else ""),
            "الفصل الأول 00:00، تلاتة على الأقل، وكل واحد ١٠ ثواني على الأقل." if problems else "")
    else:
        add("CHAPTERS", "الفصول", "warn", "مفيش فصول في الوصف",
            "لو الفيديو أطول من ٥ دقايق، الفصول بتظهر في البحث وبتخلي الناس تكمل.")

    if tags is not None:
        used = tags_budget(tags)
        add("TAGS", "الوسوم", "ok" if used <= TAGS_MAX else "fix",
            f"{len(tags)} وسم، {used} من {TAGS_MAX} حرف (الفاصلة والاقتباس بيتحسبوا)",
            "" if used <= TAGS_MAX else f"اشيل {used - TAGS_MAX} حرف من الوسوم.")

    if title:
        tn = len(title)
        add("TITLE", "العنوان", "ok" if tn <= TITLE_MAX else "fix",
            f"{tn} من {TITLE_MAX} حرف",
            "" if tn <= TITLE_MAX else f"اشيل {tn - TITLE_MAX} حرف.")
        kw = keywords(title, 6)
        missing = [w for w in kw if w not in words(text)]
        add("KEYWORDS", "كلمات العنوان", "ok" if not missing else "warn",
            "كل كلمات العنوان موجودة في الوصف" if not missing else
            f"مش موجودة في الوصف: {'، '.join(missing[:6])}",
            "" if not missing else "الوصف اللي مفيهوش كلمات العنوان بيخلي يوتيوب يخمّن الفيديو عن إيه.")
    return checks


def build_description(title, script, transcript, links):
    text = strip_markup(read_text(script)) if script else ""
    sents = [s.strip() for s in re.split(r"(?<=[.!?؟…])\s+", re.sub(r"\[[^\]]*\]", " ", text)) if len(words(s)) >= 3]
    hook = sents[0] if sents else title
    body = " ".join(sents[1:3]) if len(sents) > 1 else ""
    lines = [hook]
    if body:
        lines += ["", body]
    chapters = []
    if transcript and os.path.exists(transcript):
        cues = load(transcript)
        if len(cues) >= 6:
            chapters, _ = build_chapters(cues, 6)
    if chapters:
        lines += ["", "الفصول / Chapters"]
        for c in chapters:
            lines.append(f"{c['label']} {c['draft_title']}")
    lines += ["", "🔗 " + (links if links else "روابط / Links:") , ""]
    tagline = " ".join("#" + w for w in keywords(title, 3))
    if tagline:
        lines.append(tagline)
    return "\n".join(lines).strip() + "\n", chapters


def main():
    reject_unknown(sys.argv[1:], {"--title", "--script", "--transcript", "--tags", "--links",
                                  "--json", "--md"})
    a = sys.argv[1:]
    as_json = "--json" in a
    as_md = "--md" in a
    a = [x for x in a if x not in ("--json", "--md")]

    def val(flag, default=None):
        if flag not in a:
            return default
        i = a.index(flag)
        if i + 1 >= len(a):
            print(f"{flag} محتاج قيمة / needs a value")
            sys.exit(1)
        return a[i + 1]

    title = val("--title")
    script = val("--script")
    transcript = val("--transcript")
    links = val("--links")
    tags_raw = val("--tags")
    tags = [t.strip() for t in re.split(r"[,\n]+", tags_raw)] if tags_raw else None
    taken = {v for v in (title, script, transcript, links, tags_raw) if v}
    files = [x for x in a if x not in taken and not x.startswith("--")]

    if files:
        if not os.path.exists(files[0]):
            print(f"مش لاقي الملف: {files[0]} / File not found: {files[0]}")
            sys.exit(1)
        text = read_text(files[0])
        source = files[0]
        built = None
    elif title:
        text, chapters = build_description(title, script, transcript, links)
        source = "draft"
        built = text
    else:
        print(__doc__)
        sys.exit(1)

    checks = analyse_description(text, title, tags)
    fixes = [c for c in checks if c["status"] == "fix"]
    warns = [c for c in checks if c["status"] == "warn"]
    out = {"source": source, "chars": len(text), "title": title, "tags": tags,
           "tags_budget": tags_budget(tags) if tags else None,
           "hashtags": HASHTAG.findall(text), "checks": checks,
           "fix": len(fixes), "warn": len(warns)}
    if built is not None:
        out["draft"] = built
    if as_json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if built is not None and not as_md:
        print("\n  مسودة وصف — عدّلها قبل ما تلزقها / Draft description, edit before pasting:\n")
        for line in built.splitlines():
            print("  " + line)
        print()
    if as_md:
        print("| الفحص | الحالة | النتيجة | التصليح |")
        print("| --- | --- | --- | --- |")
        for c in checks:
            state = {"ok": "تمام", "warn": "بص عليه", "fix": "يتصلح"}[c["status"]]
            print(f"| {c['ar']} | {state} | {c['detail'].replace('|', '/')} | {c['fix'].replace('|', '/')} |")
        print(f"\n{len(fixes)} يتصلح، {len(warns)} بص عليهم. {len(text)} حرف.")
        return
    print(f"  SEO CHECK / فحص الوصف — {source}   {len(text)} حرف\n")
    mark = {"ok": "  ok ", "warn": "  !  ", "fix": "  x  "}
    for c in checks:
        print(f"{mark[c['status']]} {c['ar']} / {c['check']:<10} {c['detail']}")
        if c["fix"]:
            print(f"       ← {c['fix']}")
    print()
    if fixes:
        print(f"  {len(fixes)} حاجة تتصلح، و{len(warns)} بص عليهم.")
    else:
        print(f"  مفيش حاجة واقفة. {len(warns)} حاجة تستاهل نظرة." if warns else "  الوصف نضيف.")
    print("  الحدود دي من توثيق يوتيوب نفسه. الوسوم إشارة ضعيفة — يوتيوب بيقول كده.")
    print("  YouTube's own docs: tags play a minimal role; the title, thumbnail and description matter more.\n")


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
