#!/usr/bin/env python3
"""wowfacts.py - أفكار شورتس من بنك حقائق صادمة متأكد منها. / Shocking-fact Short ideas.

    python3 tools/wowfacts.py                        # 5 ideas, mixed domains
    python3 tools/wowfacts.py --domain body --n 5    # one domain only
    python3 tools/wowfacts.py --random 5 --seed 7    # a reproducible shuffle
    python3 tools/wowfacts.py --list                 # domains and counts
    python3 tools/wowfacts.py --json

Every card comes from tools/wowfacts.json: the fact, the assumption it breaks, a ready Egyptian
hook line, and the name of the source. The hook is raw material: read it out loud and rewrite it
in your own voice before recording.

A named source is not a checked source. Open the source before you publish, and run
tools/claims.py on any script built from this bank. An idea whose source you could not confirm
stays out of the script, or goes in without the number.

Nothing here calls the network.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402
from ytcommon import read_text       # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.loads(read_text(os.path.join(HERE, "wowfacts.json")))
FACTS = DATA.get("facts", [])
DOMAINS = DATA.get("domains", {})


def pick(domain, n, seed):
    pool = [f for f in FACTS if not domain or f["domain"] == domain]
    if seed is not None:
        random.Random(seed).shuffle(pool)
    return pool[:n]


def main():
    reject_unknown(sys.argv[1:], {"--domain", "--json", "--list", "--n", "--random", "--seed"})
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--list" in a:
        print()
        for key, name in DOMAINS.items():
            n = len([f for f in FACTS if f["domain"] == key])
            print(f"  {key:<10} {name:<12} {n} حقيقة")
        print(f"\n  {len(FACTS)} حقيقة في البنك كله.\n")
        return
    opt = {}
    for flag in ("--domain", "--n", "--random", "--seed"):
        if flag in a:
            i = a.index(flag)
            if i + 1 >= len(a):
                print(__doc__)
                sys.exit(1)
            opt[flag] = a[i + 1]
    domain = opt.get("--domain", "").strip() or None
    if domain and domain not in DOMAINS:
        print(f"مجال غير معروف: {domain}. شوف: python3 tools/wowfacts.py --list")
        sys.exit(1)
    if "--random" in opt:
        seed = int(opt["--seed"]) if "--seed" in opt else None
        emit(pick(domain, int(opt["--random"]), seed), as_json, domain)
        return
    n = int(opt.get("--n", 5))
    if domain:
        emit(pick(domain, n, None), as_json, domain)
        return
    # Mixed default: rotate across domains so one run never returns five facts from one domain.
    cards, seen = [], set()
    pools = {key: [f for f in FACTS if f["domain"] == key] for key in DOMAINS}
    i = 0
    while len(cards) < n and any(pools.values()):
        for key in DOMAINS:
            if i < len(pools[key]) and pools[key][i]["id"] not in seen:
                seen.add(pools[key][i]["id"])
                cards.append(pools[key][i])
                if len(cards) == n:
                    break
        i += 1
    emit(cards, as_json, domain)


def emit(cards, as_json, domain):
    if not cards:
        print("مفيش حقائق في الاختيار ده.")
        sys.exit(1)
    if as_json:
        print(json.dumps({"count": len(cards), "domain": domain, "ideas": cards},
                         indent=1, ensure_ascii=False))
        return
    print(f"\n  {len(cards)} فكرة شورت من بنك الحقائق الصادمة")
    print("  " + "-" * 60)
    for n, c in enumerate(cards, 1):
        print(f"\n  {n}. [{DOMAINS.get(c['domain'], c['domain'])}]")
        print(f"     الحقيقة:  {c['fact_ar']}")
        print(f"     بتكسر:    {c['assumption_ar']}")
        print(f"     هوك خام:  {c['hook_ar']}")
        print(f"     المصدر:   {c['source_ar']}")
        print(f"     الفورمات: {c.get('format', 'شورت')}")
    print("\n  المصدر مكتوب عشان تفتحه قبل النشر — مصدر مكتوب مش مصدر متفحص.")
    print("  الهوك خام: اقراه بصوت عالي وأعد كتابته بكلامك. وجربه على:")
    print("    python3 tools/hookscore.py --hook \"...\"")
    print("  وبعد ما تكتب السكريبت: python3 tools/claims.py script.md\n")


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
