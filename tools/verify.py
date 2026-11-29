#!/usr/bin/env python3
"""verify.py - check every file in this pack against SHA256SUMS.

    python3 tools/verify.py
    python3 tools/verify.py --quiet        # only failures and the summary

This is the honest stand-in for a code-signing certificate. A real Authenticode signature needs a
paid certificate and only applies to executable files; this pack ships no executables, only readable
text. What a manifest gives you instead: if any byte of any file changed after the pack was sealed,
the hash will not match and you will see it here.

Run it from the pack root. It reads SHA256SUMS (hash, two spaces, path) and prints OK / FAILED /
MISSING per file, then the SHA-256 of SHA256SUMS itself - that last number is the one to compare if
you ever receive a second copy of this pack from somewhere else.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytcommon import reject_unknown  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "SHA256SUMS")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    reject_unknown(sys.argv[1:], {"--quiet"})
    quiet = "--quiet" in sys.argv[1:]
    if not os.path.exists(MANIFEST):
        print("SHA256SUMS not found - run this from inside the pack")
        sys.exit(1)
    ok = bad = missing = 0
    with open(MANIFEST, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("  ", 1)
            if len(parts) != 2:
                continue
            want, rel = parts
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                missing += 1
                print(f"  MISSING  {rel}")
                continue
            got = sha256(path)
            if got == want:
                ok += 1
                if not quiet:
                    print(f"  OK       {rel}")
            else:
                bad += 1
                print(f"  FAILED   {rel}")
                print(f"           expected {want}")
                print(f"           found    {got}")
    print(f"\n  {ok} OK, {bad} changed, {missing} missing")
    print(f"  SHA256SUMS sha256: {sha256(MANIFEST)}")
    sys.exit(0 if bad == 0 and missing == 0 else 1)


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
