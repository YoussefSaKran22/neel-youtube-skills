#!/usr/bin/env python3
"""setup.py - الإعداد: سبع أسئلة داخلة، profile/voice.md خارج. / Seven questions in, a voice profile out.

    python3 tools/setup.py                     # interactive, Arabic prompts
    python3 tools/setup.py --answers a.txt     # non-interactive: key=value lines
    python3 tools/setup.py --check             # is profile/voice.md filled in?
    python3 tools/setup.py --check --json

Why this exists: a voice profile that ships pre-filled is one creator's style, not a template. This
asks the few things only the creator knows and writes them into profile/voice.md, which every
writing skill in the pack reads first.

Answer file format (one per line, `#` starts a comment):

    channel=حكايات المطبخ
    niche=تاريخ الأكل
    audience=...
    dialect=...
    never=...
    always=...
    format=...
    hours=4 ساعات في الأسبوع      (optional)
    claims=مش بقول إن أكلة معينة أول حاجة اتطبخت (optional)

Nothing here calls the network. It reads one template file and writes one Markdown file.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "profile", "voice.template.md")
DEFAULT_OUT = os.path.join(ROOT, "profile", "voice.md")

QUESTIONS = [
    ("channel", "١. اسم القناة (أو الاسم اللي بتفكر فيه)؟",
     "مثال: حكايات المطبخ"),
    ("niche", "٢. القناة عن إيه في سطر واحد؟",
     "مثال: تاريخ الأكل: أكلة عادية من كل بلد والحكاية اللي وراها"),
    ("audience", "٣. مين المشاهد؟ سنه، اهتمامه، وبيشوف من فين؟",
     "مثال: ناس بتحب الأكل من ٢٠ لـ٤٥، من الموبايل، أغلبهم جايين من الشورتس"),
    ("dialect", "٤. بتتكلم إزاي؟ عامية ولا فصحى، وإيه الجمل اللي بتتكرر عندك؟",
     "مثال: عامية مصرية، حكي مش قراءة، ببدأ بسؤال، جمل قصيرة"),
    ("never", "٥. إيه الكلمات أو الحاجات اللي مش بتقولها؟",
     "مثال: «في عالم اليوم»، «دعونا نغوص»، أي كلمة أجنبية ليها مقابل عربي"),
    ("always", "٦. إيه الجمل أو العادات اللي بتتكرر في كلامك؟",
     "مثال: «تعالى نشوف»، «بس استنى»، «الحكاية فيها حاجة تانية»"),
    ("format", "٧. شكل الفيديوهات: الطول، شورتس، موشن، كابشن، صورة مصغرة؟",
     "مثال: فيديو ٦ دقايق + شورت أسبوعي، موشن جرافيك، كابشن كبير من غير خلفية سودا"),
]

OPTIONAL = [
    ("hours", "وقتك: كام ساعة فعلًا في الأسبوع؟", "مثال: ٤ ساعات تصوير ومونتاج + ساعة كتابة"),
    ("claims", "حاجة زيادة مش هتقولها؟ (اختياري)", "مثال: مش بقول إن أكلة معينة أول حاجة اتطبخت"),
]

KEYS = [q[0] for q in QUESTIONS] + [q[0] for q in OPTIONAL]
MARK = re.compile(r"\{\{|\bTODO\b|\(مسودة\)")
# The banner the shipped profile carries before anyone has configured it.
PRISTINE = "الملف ده لسه مش متظبط"


def read_answers(path):
    out = {}
    for raw in open(path, encoding="utf-8-sig", errors="replace").read().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
        elif ":" in line:
            k, v = line.split(":", 1)
        else:
            continue
        k = k.strip().lower()
        if k in KEYS:
            out[k] = v.strip()
    return out


def ask():
    print("\n  إعداد صوت القناة — سبع أسئلة.\n")
    print("  إجابة قصيرة كفاية. سيب أي سؤال فاضي لو مش عايز تجاوب دلوقتي (هيتسجل TODO).\n")
    out = {}
    for key, q, hint in QUESTIONS + OPTIONAL:
        print(f"  {q}")
        print(f"     {hint}")
        try:
            v = input("     > ").strip()
        except EOFError:
            v = ""
        print()
        if v:
            out[key] = v
    return out


def render(answers):
    tpl = open(TEMPLATE, encoding="utf-8-sig").read()
    out = tpl
    missing = []
    for key, q, _ in QUESTIONS + OPTIONAL:
        val = answers.get(key, "").strip()
        token = "{{%s}}" % key
        if val:
            out = out.replace(token, val)
        elif key == "claims":
            out = out.replace(token, "")
        elif key == "hours":
            out = out.replace(token, "**TODO:** كام ساعة فعلًا في الأسبوع للكتابة والتصوير والمونتاج؟")
            missing.append(key)
        else:
            short = q.split("؟")[0]
            short = re.sub(r"^[\d٠-٩]+\.\s*", "", short).strip()
            out = out.replace(token, "**TODO:** " + short)
            missing.append(key)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out, missing


def check(path):
    if not os.path.exists(path):
        return {"path": path, "exists": False, "complete": False, "placeholders": 0,
                "todos": 0, "drafts": 0, "problems": ["الملف مش موجود"]}
    text = open(path, encoding="utf-8-sig", errors="replace").read()
    res = {"path": path, "exists": True,
           "placeholders": len(re.findall(r"\{\{", text)),
           "todos": len(re.findall(r"\bTODO\b", text)),
           "drafts": len(re.findall(r"\(مسودة\)", text))}
    res["complete"] = res["placeholders"] == 0 and res["todos"] == 0
    res["problems"] = []
    if res["placeholders"]:
        res["problems"].append(f"{res['placeholders']} حقل لسه {{ }}")
    if res["todos"]:
        res["problems"].append(f"{res['todos']} حقل لسه TODO")
    return res


def main():
    reject_unknown(sys.argv[1:], {"--answers", "--check", "--force", "--json", "--out"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    out_path = DEFAULT_OUT
    if "--out" in a:
        out_path = a[a.index("--out") + 1]
    if "--check" in a:
        path = out_path
        rest = [x for x in a if not x.startswith("--") and x != out_path]
        if rest:
            path = rest[0]
        r = check(path)
        if as_json:
            print(json.dumps(r, indent=1, ensure_ascii=False))
        else:
            name = os.path.relpath(r["path"], ROOT) if r["path"].startswith(ROOT) else r["path"]
            print(f"\n  {name}")
            if not r["exists"]:
                print("    الملف مش موجود. شغّل: python3 tools/setup.py")
            elif r["complete"]:
                print("    جاهز. صوت القناة متظبط، وكل المهارات هتشتغل بيه.")
            else:
                print("    لسه ناقص: " + "، ".join(r["problems"]))
                print("    شغّل: python3 tools/setup.py   (أو عدّل الملف بإيدك)")
            print()
        sys.exit(0 if r.get("complete") else 1)
    if not os.path.exists(TEMPLATE):
        print(f"template not found: {TEMPLATE}")
        sys.exit(1)
    if os.path.exists(out_path) and "--force" not in a:
        # An existing profile is never overwritten by accident: not a filled one, and not one that
        # has already been written once. The shipped file carries the "not configured yet" banner,
        # and that banner is the only version this tool is allowed to replace on its own.
        cur = check(out_path)
        current = open(out_path, encoding="utf-8-sig", errors="replace").read()
        if cur["complete"]:
            print(f"\n  {out_path} مليان أصلًا. لو عايز تكتبه من الأول: --force\n")
            sys.exit(1)
        if PRISTINE not in current:
            print(f"\n  {out_path} اتكتب قبل كده وفيه إجابات.")
            print("  الإعداد بيكتب الملف من الأول، فلو كملت هتمسح اللي اتكتب.")
            print("  عايز تكمل برضه؟ زوّد --force. عايز تعرف ناقص إيه؟ python3 tools/setup.py --check\n")
            sys.exit(1)
    if "--answers" in a:
        i = a.index("--answers")
        if i + 1 >= len(a) or not os.path.exists(a[i + 1]):
            print("--answers needs a readable file")
            sys.exit(1)
        answers = read_answers(a[i + 1])
    else:
        answers = ask()
    if not answers:
        print("\n  مفيش ولا إجابة، فمفيش حاجة اتكتبت. الملف زي ما هو.\n")
        sys.exit(0)
    text, missing = render(answers)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    filled = len(QUESTIONS) - len([m for m in missing if m in [q[0] for q in QUESTIONS]])
    if as_json:
        print(json.dumps({"written": out_path, "answered": filled, "of": len(QUESTIONS),
                          "missing": missing}, indent=1, ensure_ascii=False))
    else:
        print(f"\n  اكتبت {out_path}")
        print(f"  {filled} من {len(QUESTIONS)} سؤال اتجاوبوا.")
        if missing:
            print("  لسه ناقص: " + "، ".join(missing) + " — عدّلهم في الملف بإيدك، أو شغّل --force.")
        print("  الخطوة اللي بعدها: python3 tools/setup.py --check")
        print("  وبعدها: python3 tools/hookgen.py --topic \"...\" --fact \"...\"\n")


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
