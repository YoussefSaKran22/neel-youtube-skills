#!/usr/bin/env python3
"""doctor.py - check that this pack is whole before you blame your own work. Arabic + English.

    python3 tools/doctor.py
    python3 tools/doctor.py --json

Run this first when something feels broken. It answers six questions and nothing else:

  PYTHON    is this Python 3.8 or newer
  FILES     is every file the pack ships still the file it shipped - every hash in SHA256SUMS
  PROFILE   is profile/voice.md filled in, or still the shipped placeholder
  CODE      does every tool import cleanly, with no missing file and no syntax error
  TEAM      are all eight agent role files and the team contract still in agents/
  DATA      does tools/hooks.json parse, and does it still hold 21 formulas and 19 Arabic templates

It does not run the tools on your files, and it does not judge your channel. When it says something
is wrong it prints the one command that fixes it.

No network, no eval, no exec, no subprocess: this checks the pack by reading it.
"""
import hashlib
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from ytcommon import read_text, reject_unknown   # noqa: E402

MIN_PY = (3, 8)
SKIP_IMPORT = {"verify.py", "doctor.py"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_python():
    ok = sys.version_info >= MIN_PY
    v = ".".join(str(n) for n in sys.version_info[:3])
    return ("ok" if ok else "fail"), f"بايثون {v}", "" if ok else \
        "نزّل بايثون ٣.٨ أو أحدث من python.org وعلّم «Add Python to PATH»."


def check_files():
    manifest = os.path.join(ROOT, "SHA256SUMS")
    if not os.path.exists(manifest):
        return "fail", "مفيش SHA256SUMS", "الحزمة مش كاملة: نزّلها تاني من المستودع."
    bad, missing, ok_count = [], [], 0
    for line in read_text(manifest).splitlines():
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            continue
        want, rel = parts
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            missing.append(rel)
            continue
        if sha256(path) == want:
            ok_count += 1
        else:
            bad.append(rel)
    if missing or bad:
        detail = f"{len(bad)} ملف اتغير، {len(missing)} ناقص"
        fix = "لو إنت اللي عدّلت الملفات: شغّل python3 tools/verify.py وشوف الأسماء. " \
              "لو مش إنت: نزّل الحزمة تاني."
        return "fail", detail, fix
    return "ok", f"{ok_count} ملف سليم، ولا واحد اتغير", ""


TEAM_FILES = ("TEAM.md", "memory.md", "manager.md", "researcher.md", "verifier.md",
              "hook-writer.md", "script-writer.md", "storyboard-director.md",
              "quality-reviewer.md", "publisher.md")


def check_team():
    """The team is plain text. A missing role file leaves a hole in the pipeline."""
    d = os.path.join(ROOT, "agents")
    if not os.path.isdir(d):
        return "fail", "مفيش فولدر agents", "نزّل الحزمة تاني من المستودع."
    missing = [f for f in TEAM_FILES if not os.path.exists(os.path.join(d, f))]
    if missing:
        return "fail", "ناقص: " + "، ".join(missing), "نزّل الحزمة تاني — ملف اتشال."
    thin = [f for f in TEAM_FILES if os.path.getsize(os.path.join(d, f)) < 200]
    if thin:
        return "fail", "ملفات فاضية: " + "، ".join(thin), "نزّل الحزمة تاني — ملف اتفضّى."
    return "ok", f"{len(TEAM_FILES)} ملف فريق، كلهم موجودين", ""


def check_profile():
    """A placeholder profile is not a broken pack: it is a pack nobody has set up yet."""
    try:
        import setup as setup_mod
    except Exception as e:                                   # noqa: BLE001
        return "fail", f"مش عارف أقرا setup.py: {e}", "الحزمة ناقصة ملف."
    path = os.path.join(ROOT, "profile", "voice.md")
    if not os.path.exists(path):
        return "fail", "مفيش profile/voice.md", "شغّل: python3 tools/setup.py"
    r = setup_mod.check(path)
    if r.get("complete"):
        return "ok", "صوت القناة مظبوط", ""
    return "todo", "لسه placeholder — الإعداد لسه ما اتشغّلش", "شغّل: python3 tools/setup.py"


def check_code():
    broken = []
    names = sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".py") and f not in SKIP_IMPORT)
    for name in names:
        try:
            importlib.import_module(name)
        except Exception as e:                               # noqa: BLE001
            broken.append(f"{name}.py ({type(e).__name__})")
    if broken:
        return "fail", "مش شغال: " + "، ".join(broken), "نزّل الحزمة تاني — ملف اتعدّل أو اتشال."
    return "ok", f"{len(names)} ملف بايثون بيتقرا من غير مشاكل", ""


def check_data():
    path = os.path.join(HERE, "hooks.json")
    if not os.path.exists(path):
        return "fail", "مفيش tools/hooks.json", "نزّل الحزمة تاني."
    try:
        d = json.loads(read_text(path))
    except Exception as e:                                   # noqa: BLE001
        return "fail", f"hooks.json مش JSON سليم: {e}", "نزّل الحزمة تاني."
    formulas = len(d.get("hooks") or [])
    templates = len(d.get("templates_ar") or [])
    ok = formulas >= 21 and templates >= 19
    return ("ok" if ok else "fail"), f"{formulas} فورمة، {templates} قالب عربي", \
        "" if ok else "الملف ناقص قوالب."


def main():
    reject_unknown(sys.argv[1:], {"--json"})
    as_json = "--json" in sys.argv[1:]
    checks = []
    for key, ar, fn in (("PYTHON", "بايثون", check_python), ("FILES", "الملفات", check_files),
                        ("TEAM", "الفريق", check_team),
                        ("PROFILE", "صوت القناة", check_profile), ("CODE", "الأدوات", check_code),
                        ("DATA", "القوالب", check_data)):
        try:
            state, detail, fix = fn()
        except Exception as e:                               # noqa: BLE001
            state, detail, fix = "fail", f"{type(e).__name__}: {e}", "شغّل python3 tools/verify.py"
        checks.append({"check": key, "ar": ar, "state": state, "detail": detail, "fix": fix})
    bad = [c for c in checks if c["state"] == "fail"]
    todo = [c for c in checks if c["state"] == "todo"]
    if as_json:
        print(json.dumps({"root": ROOT, "python": ".".join(str(n) for n in sys.version_info[:3]),
                          "checks": checks, "problems": len(bad), "setup_pending": len(todo)},
                         indent=1, ensure_ascii=False))
        return
    print(f"\n  {ROOT}")
    print("  DOCTOR / فحص الحزمة\n")
    mark = {"ok": "  ok ", "todo": "  .. ", "fail": "  x  "}
    for c in checks:
        print(f"{mark[c['state']]} {c['ar']} / {c['check']:<8} {c['detail']}")
        if c["fix"]:
            print(f"       ← {c['fix']}")
    print()
    if bad:
        print(f"  {len(bad)} حاجة محتاجة تظبيط. اللي فوق فيه الأمر اللي بيظبطها.")
    elif todo:
        print("  الحزمة سليمة، ولسه محتاجة الإعداد: الأسئلة السبعة بتكتب صوت القناة.")
    else:
        print("  الحزمة سليمة. ابدأ من skills/yt-setup/SKILL.md لو الملف لسه placeholder،")
        print("  أو من skills/yt-script/SKILL.md لو صوت القناة جاهز.")
    print("  The pack is whole when every line above says ok. Nothing here touches your channel.\n")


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
