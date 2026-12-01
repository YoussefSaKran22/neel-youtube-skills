#!/usr/bin/env python3
"""factlog.py - سجل الحقائق المستخدمة: يمنع التكرار. / Used-facts log: no repeats.

    python3 tools/factlog.py check --fact "الجملة" [--source URL]
    python3 tools/factlog.py add --fact "الجملة" --source URL [--source-name "اسم"] [--domain body]
                                 [--hook "الهوك"] [--assumption "الافتراض"]
    python3 tools/factlog.py check --kind idea --fact "فكرة فيديو"   # kinds: fact idea hook title
    python3 tools/factlog.py list [--json]
    python3 tools/factlog.py stats

This is the memory half of the fact-hunting skill (skills/yt-factfinder/SKILL.md). The agent finds
a fresh fact on the web and checks it here BEFORE showing it; after you accept it, it goes in
with `add`, so it can never be offered twice.

`check` compares a candidate against three things: the log (profile/used-facts.json), the shipped
bank (tools/wowfacts.json), and the source URL. Exit code 0 = new, 1 = repeat or too close,
2 = bad input. The log keeps four kinds apart (--kind fact|idea|hook|title, default fact): a hook is only compared with
earlier hooks, an idea with earlier ideas. A fact or idea also meets the shipped bank. A repeat means most of the meaningful words match (the same fact in other words).
"Close" (also exit 1 on check) means half match, or the same source page was already used: look
at it yourself. `add` refuses a repeat and records a close one with a warning.

The check is word-based. It catches a fact written again in Arabic with the same words. It cannot
know that an English sentence and an Arabic sentence say the same thing, so ALWAYS write the fact
in Arabic, in plain words, before checking. A repeat the tool misses is still a repeat: if it feels
familiar, treat it as one.

The log lives in profile/used-facts.json on your machine. It is created on the first `add`.
Nothing here calls the network, and nothing here publishes.
"""
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from ytcommon import reject_unknown, read_text, words, STOP, FILLER, norm  # noqa: E402

LOG = os.path.join(ROOT, "profile", "used-facts.json")
BANK = os.path.join(HERE, "wowfacts.json")
DUP = 0.60       # share of the smaller fact's words found in the other: same fact
CLOSE = 0.50     # worth a human look
KINDS = ("fact", "idea", "hook", "title")
FLAGS = {"--kind", "--fact", "--source", "--source-name", "--domain", "--hook", "--assumption", "--json",
         "--log"}


def keys(text):
    """Meaningful words of a fact: no stop words, no filler, no one-letter tokens."""
    out = set()
    for w in words(text):
        if w in STOP or w in FILLER or len(w) < 2:
            continue
        # drop the Arabic definite article so "المخ" and "مخ" match
        if w.startswith("ال") and len(w) > 4:
            w = w[2:]
        out.add(w)
    return out


def similarity(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def norm_url(u):
    u = (u or "").strip().lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    u = u.split("#")[0].rstrip("/")
    return u


def load_log(path):
    if not os.path.exists(path):
        return {"version": 1, "facts": []}
    data = json.loads(read_text(path))
    if not isinstance(data, dict) or not isinstance(data.get("facts"), list):
        raise ValueError(f"{path} مش بالشكل المتوقع (لازم يكون فيه قائمة facts)")
    return data


def bank_entries():
    data = json.loads(read_text(BANK))
    return [{"fact": f["fact_ar"], "source_name": f.get("source_ar", ""), "url": "",
             "where": "bank:" + f["id"]} for f in data.get("facts", [])]


def candidates(log, kind="fact"):
    out = bank_entries() if kind in ("fact", "idea") else []
    for f in log["facts"]:
        if f.get("kind", "fact") != kind:
            continue
        out.append({"fact": f.get("fact", ""), "source_name": f.get("source_name", ""),
                    "url": f.get("source_url", ""), "where": "log:" + str(f.get("id", "?")),
                    "date": f.get("date", "")})
    return out


def run_check(fact, source, log, kind="fact"):
    mine = keys(fact)
    if len(mine) < 3:
        raise ValueError("الجملة قصيرة قوي للمقارنة — اكتب الحقيقة كاملة (٣ كلمات مفيدة على الأقل)")
    hits = []
    for c in candidates(log, kind):
        score = similarity(mine, keys(c["fact"]))
        same_src = bool(source) and bool(c["url"]) and norm_url(source) == norm_url(c["url"])
        if score >= CLOSE or same_src:
            hits.append((score, same_src, c))
    hits.sort(key=lambda h: (-h[1], -h[0]))
    verdict = "new"
    for score, same_src, c in hits:
        if score >= DUP:
            verdict = "repeat"
            break
        verdict = "close"
    return verdict, hits


def show_hits(hits):
    for score, same_src, c in hits[:5]:
        why = "نفس المصدر" if same_src else f"تشابه {int(score * 100)}٪"
        print(f"    - ({why}) {c['fact']}   [{c['where']}]")


def parse(argv):
    opt, i = {}, 0
    while i < len(argv):
        x = argv[i]
        if x == "--json":
            opt["--json"] = True
            i += 1
        elif x.startswith("--"):
            if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                raise ValueError(f"الخيار {x} محتاج قيمة")
            opt[x] = argv[i + 1].strip()
            i += 2
        else:
            raise ValueError(f"كلمة زيادة: {x}")
    return opt


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd not in ("check", "add", "list", "stats"):
        print(f"\n  أمر مش معروف: {cmd}\n  Unknown command: {cmd}  (check | add | list | stats)\n")
        return 2
    reject_unknown(rest, FLAGS)
    opt = parse(rest)
    path = opt.get("--log", LOG)
    log = load_log(path)
    as_json = bool(opt.get("--json"))

    if cmd == "list":
        if as_json:
            print(json.dumps(log, ensure_ascii=False, indent=1))
            return 0
        print(f"\n  {len(log['facts'])} حقيقة في السجل")
        for f in log["facts"]:
            print(f"  {f['id']}  {f.get('date', '')}  [{f.get('kind', 'fact')}]  {f['fact']}")
        print()
        return 0

    if cmd == "stats":
        by = {}
        for f in log["facts"]:
            k = f.get("kind", "fact")
            by[k] = by.get(k, 0) + 1
        bank = len(bank_entries())
        print(f"\n  في السجل: {len(log['facts'])} حقيقة | في البنك الجاهز: {bank} (بيتقارن بيهم برضه)")
        for k, v in sorted(by.items()):
            print(f"    {k}: {v}")
        print()
        return 0

    fact = opt.get("--fact", "")
    if not fact:
        raise ValueError("لازم --fact \"الحقيقة بالعربي\"")
    source = opt.get("--source", "")
    kind = opt.get("--kind", "fact")
    if kind not in KINDS:
        raise ValueError(f"--kind لازم يبقى واحد من: {' '.join(KINDS)}")
    verdict, hits = run_check(fact, source, log, kind)

    if cmd == "check":
        if as_json:
            print(json.dumps({"verdict": verdict, "matches": [
                {"score": round(s, 2), "same_source": ss, "fact": c["fact"], "where": c["where"]}
                for s, ss, c in hits[:5]]}, ensure_ascii=False, indent=1))
        elif verdict == "new":
            print("\n  جديدة: مفيش حقيقة شبهها في السجل ولا في البنك.\n")
        elif verdict == "repeat":
            print("\n  مكررة — اطلع على غيرها:")
            show_hits(hits)
            print()
        else:
            print("\n  قريبة من حقيقة قبلها — بصّ كده، لو هي هي، دوّر على غيرها:")
            show_hits(hits)
            print()
        return 0 if verdict == "new" else 1

    # add
    if kind == "fact" and not source:
        raise ValueError("لازم --source برابط المصدر: حقيقة من غير مصدر مش بتتسجل")
    if source and not re.match(r"^https?://", source, re.I):
        raise ValueError("--source لازم يبقى رابط يبدأ بـ http:// أو https://")
    if verdict == "repeat":
        print("\n  مش هسجّلها: الحقيقة مكررة:")
        show_hits(hits)
        print()
        return 1
    if verdict == "close":
        print("\n  تنبيه: فيه حاجة قريبة (نفس المصدر أو كلمات متشابهة). اتسجلت، بس راجع:")
        show_hits(hits)
    n = 1 + max([int(re.sub(r"\D", "", str(f.get("id", "0"))) or 0) for f in log["facts"]] + [0])
    entry = {"id": f"f{n:03d}", "kind": kind, "date": date.today().isoformat(), "fact": fact,
             "assumption": opt.get("--assumption", ""), "hook": opt.get("--hook", ""),
             "domain": opt.get("--domain", ""), "source_name": opt.get("--source-name", ""),
             "source_url": source}
    log["facts"].append(entry)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(log, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    os.replace(tmp, path)
    if as_json:
        print(json.dumps(entry, ensure_ascii=False, indent=1))
    else:
        print(f"\n  اتسجلت {entry['id']}. السجل دلوقتي فيه {len(log['facts'])} حقيقة.\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n  تمام، وقفت. / Stopped.")
        sys.exit(1)
    except (OSError, ValueError, ZeroDivisionError) as e:
        print(f"\n  مش عارف أكمّل: {e}")
        print(f"  Could not continue: {e}")
        print("  راجع المسار أو الرقم اللي كتبته. / Check the path or the number you typed.\n")
        sys.exit(2)
