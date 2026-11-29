#!/usr/bin/env python3
"""social.py - طول البوست والثريد والكابشن على كل منصة. / Platform length limits, checked.

    python3 tools/social.py post.txt --platform x
    python3 tools/social.py thread.txt --platform x --thread
    python3 tools/social.py caption.txt --platform instagram
    python3 tools/social.py --list

A thread is one file, with posts separated by a line containing only `---`. In a thread the FIRST
post is the hook and every post has to stand alone, because that is how people meet it: one post at
a time, out of order, in someone else's screenshot.

Counts are characters, which is what every platform counts, and an Arabic character counts as one
even though it renders wider. Length is the cheapest thing to get wrong and the easiest to check
before posting; the reason the post is boring is not in this tool.

Nothing here calls the network.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402
from ytcommon import read_text            # noqa: E402

LIMITS = {
    "x": (280, "بوست واحد على X"),
    "threads": (500, "بوست واحد على Threads"),
    "telegram": (4096, "رسالة تليجرام"),
    "instagram": (2200, "كابشن إنستجرام"),
    "facebook": (63206, "بوست فيسبوك"),
    "tiktok": (2200, "كابشن تيك توك"),
    "shorts": (100, "عنوان الشورت"),
    "youtube": (5000, "وصف يوتيوب"),
}


def posts(text, thread):
    if not thread:
        return [text.strip()] if text.strip() else []
    parts = re.split(r"^\s*---\s*$", text, flags=re.M)
    return [p.strip() for p in parts if p.strip()]


def main():
    reject_unknown(sys.argv[1:], {"--json", "--list", "--platform", "--thread"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--list" in a:
        print()
        for k, (n, what) in LIMITS.items():
            print(f"  {k:<10} {n:>6}  {what}")
        print()
        return
    thread = "--thread" in a
    a = [x for x in a if x != "--thread"]
    platform = "x"
    if "--platform" in a:
        i = a.index("--platform")
        if i + 1 >= len(a) or a[i + 1] not in LIMITS:
            print("منصة غير معروفة. شوف: python3 tools/social.py --list")
            sys.exit(1)
        platform = a[i + 1]
    used = {platform}
    files = [x for x in a if x not in used and not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    limit, what = LIMITS[platform]
    items = posts(read_text(files[0]), thread)
    if not items:
        print("الملف فاضي")
        sys.exit(1)
    rows, bad = [], 0
    for n, p in enumerate(items, 1):
        chars = len(p)
        over = chars > limit
        tags = len(re.findall(r"#[\w\u0600-\u06FF_]+", p))
        first = p.splitlines()[0] if p.splitlines() else ""
        notes = []
        if over:
            notes.append(f"طويل بـ{chars - limit} حرف")
            bad += 1
        if tags > 5:
            notes.append(f"{tags} هاشتاج — أكتر من ٥ بيقرا سبام")
        if n == 1 and len(first) > 90:
            notes.append(f"أول سطر {len(first)} حرف — ده أطول من إن حد يقراه في الفيد")
        rows.append({"n": n, "chars": chars, "limit": limit, "over": over,
                     "hashtags": tags, "first_line": first[:120], "notes": notes})
    if as_json:
        print(json.dumps({"source": files[0], "platform": platform, "thread": thread,
                          "posts": rows, "problems": bad}, indent=1, ensure_ascii=False))
        return
    kind = f"{len(items)} بوست" if thread else "بوست واحد"
    label = {"x": "ثريد على X", "threads": "ثريد على Threads"}.get(platform, what) if thread else what
    print(f"\n  {files[0]}   {platform} ({label})   {kind}   الحد {limit} حرف\n")
    for r in rows:
        mark = "x" if r["over"] else "ok"
        print(f"   {mark:<2} {r['n']:2d}. {r['chars']:>5} / {limit}   {r['first_line'][:60]}")
        for note in r["notes"]:
            print(f"        - {note}")
    print(f"\n  {len(items) - bad} سليم، {bad} محتاج قص\n")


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
