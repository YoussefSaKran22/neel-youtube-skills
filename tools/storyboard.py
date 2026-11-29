#!/usr/bin/env python3
"""storyboard.py - سكريبت ← ستوري بورد: لقطة، حركة، نص على الشاشة، وتوقيت. / Script to shot list.

    python3 tools/storyboard.py script.md
    python3 tools/storyboard.py script.md --wpm 130 --target 420
    python3 tools/storyboard.py script.md --json

Input is a script where each beat is a paragraph, and every visual note is written inline as
`[على الشاشة: ...]` or `[ON SCREEN: ...]`. Blank line between beats. `#` lines are section headings
and are skipped.

It turns the beats into a shot list with estimated timings, and it says what is missing: a beat with
no visual note is a podcast beat, and a beat with 45+ words is a beat no single shot can carry.

Timings are an ESTIMATE from word count at --wpm (default 125, which is roughly Egyptian Arabic
narration). It is not a substitute for the real take: record it, then fix the timings.

Nothing here calls the network, and nothing here renders a frame.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402
from ytcommon import mmss, read_text, words      # noqa: E402

NOTE = re.compile(r"\[(?:على الشاشة|ON SCREEN)\s*[:：]\s*([^\]]+)\]", re.I)
SHOTS = ["لقطة تعريف (wide)", "تفصيل (close-up)", "صور أرشيف", "موشن جرافيك", "شاشة/رسم بياني"]


def parse(path):
    """Paragraphs are beats. A paragraph that holds only a visual note belongs to the beat above it,
    which is how people actually write scripts: the line of narration, then what is on screen."""
    blocks, cur = [], []
    for raw in read_text(path).splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            if cur:
                blocks.append(cur)
                cur = []
            continue
        cur.append(line)
    if cur:
        blocks.append(cur)
    beats, pending = [], []
    for block in blocks:
        notes, text = [], []
        for line in block:
            for m in NOTE.finditer(line):
                notes.append(m.group(1).strip())
            rest = NOTE.sub("", line).strip()
            if rest:
                text.append(rest)
        narration = " ".join(text).strip()
        if narration:
            beats.append({"narration": narration, "screen": notes})
        elif beats:
            beats[-1]["screen"].extend(notes)
        else:
            pending.extend(notes)
    if pending and beats:
        beats[0]["screen"] = pending + beats[0]["screen"]
    for b in beats:
        b["screen"] = list(dict.fromkeys(b["screen"]))
    return beats


def main():
    reject_unknown(sys.argv[1:], {"--json", "--target", "--wpm"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    opt = {}
    for flag in ("--wpm", "--target"):
        if flag in a:
            i = a.index(flag)
            if i + 1 >= len(a):
                print(__doc__)
                sys.exit(1)
            opt[flag] = a[i + 1]
    wpm = float(opt.get("--wpm", 125))
    target = float(opt["--target"]) if "--target" in opt else None
    used = set(opt.values()) | set(opt)
    files = [x for x in a if x not in used and not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    beats = parse(files[0])
    if not beats:
        print("مفيش مقاطع في الملف ده — السكريبت فاضي؟")
        sys.exit(1)
    t = 0.0
    shots, warnings = [], []
    for i, b in enumerate(beats):
        n = len(words(b["narration"]))
        secs = max(2.0, round(n / wpm * 60, 1))
        screen = " / ".join(b["screen"])
        if "موشن" in screen:
            shot = "موشن جرافيك"
        elif re.search(r"[\d٠-٩]", b["narration"]):
            shot = "نص على الشاشة + لقطة تعريف"
        else:
            shot = SHOTS[i % len(SHOTS)]
        motion = ("حركة مطلوبة: العنصر الأساسي بيدخل أو بيتحرك"
                  if i % 3 == 0 else "زووم أو بان بطيء")
        shots.append({"n": i + 1, "start": round(t, 1), "end": round(t + secs, 1),
                      "in": mmss(t), "out": mmss(t + secs), "seconds": secs, "words": n,
                      "narration": b["narration"], "screen": screen, "shot": shot, "motion": motion,
                      "caption": "كابشن تحت، بعيد عن نص الشرح"})
        if not b["screen"]:
            warnings.append(f"مقطع {i + 1}: مفيش أي ملاحظة على الشاشة — ده بودكاست مش فيديو.")
        if n >= 45:
            warnings.append(f"مقطع {i + 1}: {n} كلمة على لقطة واحدة — قسّمه أو غيّر الكادر في النص.")
        t += secs
    if len(beats) < 5:
        warnings.append(f"{len(beats)} مقطع بس — يا الفيديو قصير جدًا، يا السكريبت مش متقسّم بأسطر فاضية.")
    if target and t > target * 1.1:
        warnings.append(f"المدة المقدرة {mmss(t)} والهدف {mmss(target)} — في حاجة تتشال.")
    out = {"source": files[0], "wpm": wpm, "total_seconds": round(t, 1), "total": mmss(t),
           "beats": shots, "warnings": warnings}
    if as_json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    print(f"\n  {files[0]}   {len(beats)} مقطع   تقدير {mmss(t)}   على {wpm:g} كلمة/دقيقة")
    print("  التوقيت تقدير من عدد الكلمات، مش من التسجيل. صحّحه بعد التصوير.\n")
    for s in shots:
        head = s["narration"][:90] + ("…" if len(s["narration"]) > 90 else "")
        print(f"  {s['n']:2d}. {s['in']} → {s['out']}  ({s['seconds']:g} ثانية، {s['words']} كلمة)")
        print(f"      كلام: {head}")
        print(f"      على الشاشة: {s['screen'] or '—'}")
        print(f"      لقطة مقترحة: {s['shot']}   |   حركة: {s['motion']}")
        print(f"      كابشن: {s['caption']}")
    assets = [s["screen"] for s in shots if s["screen"]]
    print("\n  قايمة الأصول اللي تتجمع قبل المونتاج")
    for x in dict.fromkeys(assets):
        print(f"    - {x}")
    if not assets:
        print("    (مفيش — وده مش طبيعي)")
    if warnings:
        print(f"\n  {len(warnings)} ملاحظة")
        for w in warnings:
            print(f"    ! {w}")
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
