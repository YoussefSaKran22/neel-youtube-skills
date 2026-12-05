#!/usr/bin/env python3
"""claims.py - استخرج الادعاءات اللي محتاجة مصدر من سكريبت، قبل ما تنشر. / Pull the checkable claims.

    python3 tools/claims.py script.md
    python3 tools/claims.py script.md --md        # a markdown table you fill in
    python3 tools/claims.py script.md --json
    python3 tools/claims.py script.md --strict --sources script.sources.txt   # fails on a number with no source + locator

This does NOT check anything. It cannot. What it does is stop the one failure that is easy to miss:
a confident sentence with a number in it that nobody ever went back to confirm. It pulls out every
sentence carrying a number, a study, a superlative, a date, a quotation or an absolute, and prints
them numbered so you can go through them once, on purpose.

Three verdicts, and only three:
  متأكد      you have the source open, or you already know it cold
  محتاج مصدر  it sounds right; find the source or rewrite the line without the number
  يتشال      no source exists; the sentence goes, or it becomes "بيقولوا"

STRICT MODE (--strict): every number, percentage and date in the narration must map to a source AND a
locator inside that source (table, figure, page or results section). The map is a plain file, one line
per number, three fields separated by "|":

    <number as written> | <source URL or name> | <locator>
    70 ساعة | https://doi.org/10.1371/journal.pone.0120644 | Table 3
    2015 | https://doi.org/10.1371/journal.pone.0120644 | page 1, Methods

An abstract, a summary or a search snippet is not a locator. A fourth field "provisional" marks a
paywalled source that was not read in full; strict mode fails on it too. Without --strict nothing
changes: the tool prints the claims list exactly as before. Exit code 0 = every number is covered,
1 = something is missing (the message names the number and what is missing).

Nothing here calls the network. The checking is your job, and the sources go in the file.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402
from ytcommon import read_text            # noqa: E402

# Matching runs on text where Arabic-Indic and Persian digits become 0-9 and the Arabic decimal
# and thousands marks become . and , so one pattern covers ٣٫٥ and 3.5 alike.
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬٪", "01234567890123456789.,%")
MONTHS = ("يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|"
          "نوفمبر|ديسمبر|يونية|يوليه|محرم|رمضان|شوال|ذو الحجة|January|February|March|April|May|June|"
          "July|August|September|October|November|December")
UNITS = ("ألف|الف|آلاف|مليون|ملايين|مليار|مليارات|ترليون|دولار|جنيه|ريال|درهم|يورو|كيلو|كيلومتر|"
         "متر|سم|جرام|طن|لتر|درجة|ساعة|ساعات|دقيقة|دقايق|دقائق|ثانية|يوم|أيام|ايام|أسبوع|اسابيع|"
         "أسابيع|شهر|شهور|أشهر|سنة|سنين|سنوات|عام|أعوام|مرة|مرات|مرّة|مليون|شخص|حد|ناس|فيديو|"
         "مشاهدة|مشترك|بالمية|بالمائة|percent|million|billion|thousand|years?|days?|hours?|minutes?|"
         "dollars?")
PATTERNS = [
    ("رقم", r"\d+(\.\d+)?\s?(%|٪)|\d+(\.\d+)?\s?(" + UNITS + r")(?![\w])|\b\d{1,3}(,\d{3})+\b|\b\d+\s?x\b"),
    ("دراسة", r"دراس|أبحاث|بحث|باحث|علماء|وفقًا|وفقا|حسب|أثبت|اكتشف|بيقول|تقرير|إحصائ|احصائ|استطلاع|study|research"),
    ("أول/أكبر", r"أول (مرة|مره|حد|حاجة|من)|أكبر|أقدم|أطول|أسرع|أغلى|أخطر|الوحيد|أفضل|أشهر|أقوى|أصغر|أرخص|الأكتر|الاكتر|أكتر من"),
    ("تاريخ", r"\b(1[0-9]{3}|20[0-9]{2})\b|\d{1,4}\s?(ق\.?\s?م|م\b|هـ|هجري|ميلادي)|(سنة|عام|في|منذ|من|سنه)\s?\d{2,4}|القرن\s?\w+|(" + MONTHS + r")\s+\d{0,4}|\d{1,2}\s+(" + MONTHS + r")|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"),
    ("اقتباس", r"«[^»]+»|\"[^\"]{4,}\"|“[^”]{4,}”"),
    ("حكم مطلق", r"دائمًا|دائما|أبدًا|أبدا|مستحيل|كل الناس|محدش|لا أحد|معروف علميًا|مثبت علميًا|100\s?%|بنسبة مية"),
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

NUM = re.compile(r"\d+(?:[.,]\d+)*")
LOCATOR = re.compile(r"\b(table|tbl|fig|figure|page|pages|pp?\.?|section|sec|results|appendix|supplement|chapter)\b|"
                     r"جدول|شكل|صفحة|صفحه|ص\s?\d|قسم|نتائج|ملحق|فصل", re.I)
WEAK_LOCATOR = re.compile(r"abstract|summary|snippet|blog|ملخص|خلاصة", re.I)


def narration(text):
    """Script text that is spoken: no headings, no on-screen notes."""
    text = "\n".join(l for l in text.splitlines() if not l.strip().startswith("#"))
    return re.sub(r"\[(?:على الشاشة|ON SCREEN)\s*[:：][^\]]*\]", " ", text, flags=re.I)


def num_tokens(text):
    out = []
    for m in NUM.finditer(text.translate(DIGITS)):
        t = m.group(0).replace(",", "")
        t = t.rstrip(".")
        if t:
            out.append(t)
    return out


def load_sources(path):
    """Return ({number: [entries]}, problems). Entry = dict(key, source, locator, provisional, line)."""
    cover, problems = {}, []
    for i, line in enumerate(read_text(path).splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 2:
            problems.append(f"سطر {i} في ملف المصادر مش بالشكل المطلوب (رقم | مصدر | مكان) / line {i} is not 'number | source | locator': {line[:60]}")
            parts = parts + [""]
        key, src = parts[0], parts[1]
        loc = parts[2] if len(parts) > 2 else ""
        prov = len(parts) > 3 and parts[3].lower() in ("provisional", "مؤقت")
        toks = num_tokens(key)
        if not toks:
            problems.append(f"سطر {i}: مفيش رقم في «{key}» / line {i}: no number in the first field")
            continue
        for t in toks:
            cover.setdefault(t, []).append({"key": key, "source": src, "locator": loc, "provisional": prov, "line": i})
    return cover, problems


def strict_check(text, sources_path):
    """List of failure strings; empty means every number has a source and a locator."""
    if not sources_path or not os.path.exists(sources_path):
        return [f"ملف المصادر مش موجود / sources file not found: {sources_path or '(not given)'}"
                " — اعمل ملف بالشكل: رقم | مصدر | مكان الرقم (جدول/شكل/صفحة)"]
    cover, fails = load_sources(sources_path)
    seen = set()
    for s in sentences(narration(text)):
        for t in num_tokens(s):
            if t in seen:
                continue
            seen.add(t)
            ents = cover.get(t)
            ctx = s[:70] + ("…" if len(s) > 70 else "")
            if not ents:
                fails.append(f"الرقم {t} مالوش مصدر ولا مكان / number {t} has NO source and NO locator  («{ctx}»)")
                continue
            good = [e for e in ents if e["source"] and LOCATOR.search(e["locator"]) and not WEAK_LOCATOR.search(e["locator"])
                    and not e["provisional"]]
            if good:
                continue
            e = ents[0]
            if not e["source"]:
                fails.append(f"الرقم {t}: مفيش مصدر / number {t}: source is missing (line {e['line']} of the sources file)")
            elif e["provisional"]:
                fails.append(f"الرقم {t}: المصدر مؤقت (النص الكامل ما اتقراش) / number {t}: source is PROVISIONAL, full text not read")
            elif not e["locator"]:
                fails.append(f"الرقم {t}: المصدر موجود ({e['source'][:50]}) بس مفيش مكان جوه المصدر (جدول/شكل/صفحة) / "
                             f"number {t}: source given but LOCATOR missing (table, figure or page)")
            elif WEAK_LOCATOR.search(e["locator"]):
                fails.append(f"الرقم {t}: المكان «{e['locator']}» ملخص مش مصدر أصلي / number {t}: locator '{e['locator']}' is an abstract/summary, "
                             "not the primary text")
            else:
                fails.append(f"الرقم {t}: المكان «{e['locator']}» مش واضح، اكتب جدول/شكل/صفحة / "
                             f"number {t}: locator '{e['locator']}' is not a table, figure or page")
    return fails


def main():
    reject_unknown(sys.argv[1:], {"--json", "--md", "--strict", "--sources"})
    a = sys.argv[1:]
    as_json = "--json" in a
    as_md = "--md" in a
    strict = "--strict" in a
    sources_path = None
    if "--sources" in a:
        i = a.index("--sources")
        sources_path = a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith("--") else ""
        a = a[:i] + a[i + 2:]
    a = [x for x in a if x not in ("--json", "--md", "--strict")]
    files = [x for x in a if not x.startswith("--")]
    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)
    text = read_text(files[0])
    if strict:
        if sources_path is None:
            guess = os.path.splitext(files[0])[0] + ".sources.txt"
            sources_path = guess if os.path.exists(guess) else None
        fails = strict_check(text, sources_path)
        if fails:
            print(f"\n  ✗ فشل الفحص الصارم: {len(fails)} مشكلة / STRICT CHECK FAILED: {len(fails)} problem(s)\n")
            for f in fails:
                print(f"   - {f}")
            print("\n  كل رقم لازم ليه مصدر + مكانه جوه المصدر (جدول/شكل/صفحة). مش من الملخص.")
            print("  Every number needs a source AND a locator inside it. Not the abstract.\n")
            sys.exit(1)
        print(f"\n  ✓ الفحص الصارم عدّى: كل رقم ليه مصدر ومكان / STRICT CHECK PASSED: every number has a source and a locator\n")
        return
    rows, seen = [], set()
    for s in sentences(text):
        norm = s.translate(DIGITS)
        kinds = [k for k, p in PATTERNS if re.search(p, norm, re.I)]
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
