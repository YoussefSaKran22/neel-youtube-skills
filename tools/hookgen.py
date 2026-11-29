#!/usr/bin/env python3
"""hookgen.py - هوكات من قوالب عربية، مليانة بالموضوع والحقيقة بتاعتك. / Arabic hook templates, filled.

    python3 tools/hookgen.py --topic "النوم" --fact "المخ بيغسل نفسه وأنت نايم"
    python3 tools/hookgen.py --topic "النوم" --fact "..." --score      # rank them with hookscore
    python3 tools/hookgen.py --topic "النوم" --json

The templates live in tools/hooks.json under "templates_ar", each tied to one of the 21 formulas. A
template is raw material, not a finished hook: it puts your topic and your fact in a shape that
already has a turn in it. Read them out loud, keep the two that sound like you, and rewrite them in
your own words before recording.

Keep --fact to one short clause: the reveal itself, not the whole explanation. A long fact
turns every template into a run-on that takes ten seconds to say.

The fact has to be true and has to be yours. This tool cannot check it, and a template will happily
make a false number sound confident. Run tools/claims.py on the script afterwards.

Nothing here calls the network.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ytcommon import read_text            # noqa: E402

DATA = json.loads(read_text(os.path.join(HERE, "hooks.json")))
TEMPLATES = DATA.get("templates_ar", [])
NAMES = {h["id"]: h.get("name_ar", h.get("name", h["id"])) for h in DATA["hooks"]}


def fill(tpl, topic, fact):
    return tpl.replace("{topic}", topic).replace("{fact}", fact).strip()


def main():
    reject_unknown(sys.argv[1:], {"--fact", "--json", "--limit", "--score", "--topic"})
    a = sys.argv[1:]
    as_json = "--json" in a
    do_score = "--score" in a
    a = [x for x in a if x not in ("--json", "--score")]
    opt = {}
    for flag in ("--topic", "--fact", "--limit"):
        if flag in a:
            i = a.index(flag)
            if i + 1 >= len(a):
                print(__doc__)
                sys.exit(1)
            opt[flag] = a[i + 1]
    topic = opt.get("--topic", "").strip()
    fact = opt.get("--fact", "").strip()
    if not topic:
        print(__doc__)
        sys.exit(1)
    if not TEMPLATES:
        print("no templates_ar in tools/hooks.json")
        sys.exit(1)
    rows, skipped, skipped_num = [], 0, 0
    has_digit = re.search(r"[\d\u0660-\u0669]", fact) is not None
    for t in TEMPLATES:
        if "{fact}" in t["tpl"] and not fact:
            skipped += 1
            continue
        # A template that needs a figure reads like nonsense without one: "the number is not the
        # shocking part" has no number in it.
        if t.get("needs") == "number" and not has_digit:
            skipped_num += 1
            continue
        line = fill(t["tpl"], topic, fact)
        rows.append({"hook": line, "formula": NAMES.get(t["formula"], t["formula"]),
                     "formula_id": t["formula"]})
    if do_score:
        from hookscore import score
        for r in rows:
            parts, verdict, f, hits = score(r["hook"])
            r["verdict"] = verdict
            r["weakest"] = min(parts, key=parts.get)
            r["properties"] = parts
        rows.sort(key=lambda r: -r["verdict"])
    if "--limit" in opt:
        rows = rows[:int(opt["--limit"])]
    if as_json:
        print(json.dumps({"topic": topic, "fact": fact, "skipped_without_fact": skipped,
                          "skipped_without_number": skipped_num,
                          "hooks": rows}, indent=1, ensure_ascii=False))
        return
    print(f"\n  هوكات عن «{topic}» — {len(rows)} من {len(TEMPLATES)} قالب")
    print("  " + "-" * 60)
    for n, r in enumerate(rows, 1):
        pre = f"{r['verdict']:>3}  " if do_score else ""
        print(f"\n  {n:2d}. {pre}[{r['formula']}]")
        print(f"      {r['hook']}")
        if do_score:
            print(f"      أضعف حاجة: {r['weakest']}")
    if skipped:
        print(f"\n  {skipped} قالب محتاج --fact، واتخطى.")
    if skipped_num:
        print(f"  {skipped_num} قالب محتاج رقم في الحقيقة، واتخطى (مفيش رقم في اللي كتبته).")
    if do_score:
        print("\n  الحكم ده إشارة للمراجعة، مش حكم على الهوك: الأدوات مش متظبطة على بيانات عربية،")
        print("  والقالب الخام بياخد درجة واطية لأنه لسه مفيهوش اللي إنت عارفه عن موضوعك.")
    print("\n  دي خام، مش هوكات جاهزة. اقراها بصوت عالي، سيب اتنين، وأعد كتابتهم بكلامك.")
    print("  أي رقم في الحقيقة دي لازم يبقى معاه مصدر — شغّل tools/claims.py على السكريبت بعد كده.\n")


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
