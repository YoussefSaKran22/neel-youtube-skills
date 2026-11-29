#!/usr/bin/env python3
"""claims.py - استخرج الادعاءات اللي محتاجة مصدر من سكريبت، قبل ما تنشر. / Pull the checkable claims.

    python3 tools/claims.py script.md
    python3 tools/claims.py script.md --md        # a markdown table you fill in
    python3 tools/claims.py script.md --json

This does NOT check anything. It cannot. What it does is stop the one failure that is easy to miss:
a confident sentence with a number in it that nobody ever went back to confirm. It pulls out every
sentence carrying a number, a study, a superlative, a date, a quotation or an absolute, and prints
them numbered so you can go through them once, on purpose.

Three verdicts, and only three:
  متأكد      you have the source open, or you already know it cold
  محتاج مصدر  it sounds right; find the source or rewrite the line without the number
  يتشال      no source exists; the sentence goes, or it becomes "بيقولوا"

Nothing here calls the network. The checking is your job, and the sources go in the file.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402
from ytcommon import read_text            # noqa: E402

PATTERNS = [
    ("رقم", r"\d+([.,]\d+)?\s?(%|٪)|[\d٠-٩]{2,}\s?(ألف|مليون|مليار|ترليون)"),
    ("دراسة", r"دراس|أبحاث|بحث|باحث|علماء|وفقًا|وفقا|حسب|أثبت|اكتشف|بيقول"),
    ("أول/أكبر", r"أول (مرة|مره|حد|حاجة|من)|أكبر|أقدم|أطول|أسرع|أغلى|أخطر|الوحيد|أفضل|أشهر"),
    ("تاريخ", r"[\d٠-٩]{3,4}\s?(ق\.?\s?م|م\b|هـ)|سنة\s?[\d٠-٩]+|القرن\s?\w+|عام\s?[\d٠-٩]+"),
    ("اقتباس", r"«[^»]+»|\"[^\"]{4,}\""),
    ("حكم مطلق", r"دائمًا|أبدًا|مستحيل|كل الناس|محدش|لا أحد|معروف علميًا|مثبت علميًا"),
]

SPLIT = re.compile(r"(?<=[.!؟?؛])\s+|\n+")


def sentences(text):
    # Headings and on-screen notes are not claims; a script's visual notes are not narration.
    text = "\n".join(l for l in text.splitlines() if not l.strip().startswith("#"))
    text = re.sub(r"\[(?:على الشاشة|ON SCREEN)\s*[:：][^\]]*\]", " ", text, flags=re.I)
    out = []
    for s in SPLIT.split(text):
        s = s.strip(" -•\t")
        if len(s) >= 12:
            out.append(s)
    return out


def main():
    reject_unknown(sys.argv[1:], {"--json", "--md"})
    a = sys.argv[1:]
    as_json = "--json" in a
    as_md = "--md" in a
    a = [x for x in a if x not in ("--json", "--md")]
    files = [x for x in a if not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    text = read_text(files[0])
    rows, seen = [], set()
    for s in sentences(text):
        kinds = [k for k, p in PATTERNS if re.search(p, s)]
        if not kinds:
            continue
        key = s[:80]
        if key in seen:
            continue
        seen.add(key)
        rows.append({"n": len(rows) + 1, "sentence": s, "types": kinds,
                     "verdict": "", "source": ""})
    if as_json:
        print(json.dumps({"source": files[0], "claims": rows}, indent=1, ensure_ascii=False))
        return
    if as_md:
        print("| # | النوع | الادعاء | الحكم | المصدر |")
        print("| --- | --- | --- | --- | --- |")
        for r in rows:
            cell = r["sentence"].replace("|", "/")
            print(f"| {r['n']} | {'، '.join(r['types'])} | {cell} |  |  |")
        print(f"\n{len(rows)} ادعاء. املأ عمود الحكم: متأكد / محتاج مصدر / يتشال.")
        return
    print(f"\n  {files[0]}   {len(rows)} ادعاء محتاج مراجعة\n")
    for r in rows:
        print(f"  {r['n']:2d}. [{'، '.join(r['types'])}]")
        print(f"      {r['sentence'][:150]}{'…' if len(r['sentence']) > 150 else ''}")
        print()
    if not rows:
        print("  مفيش ادعاءات بالأنماط اللي بتتفحص. ده مش معناه إن السكريبت صح — بس مفيش أرقام ولا")
        print("  دراسات ولا تواريخ. راجع أسماء العلم والمصطلحات بإيدك.\n")
        return
    print("  الحكم على كل واحد واحد من تلاتة: متأكد / محتاج مصدر / يتشال.")
    print("  اللي مالوش مصدر ومش هتقدر تجيبه: الجملة تتكتب من غير الرقم، أو تتقال بصيغة «بيقولوا».")
    print("  عايز جدول تملأه؟ زوّد --md\n")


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
