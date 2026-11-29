#!/usr/bin/env python3
"""ytcommon.py - shared Arabic/English text helpers for this pack.

Standard library only. No network, no eval, no exec, no subprocess, no obfuscation. Every function
here is a pure text transform: give it a string, get a string or a list back.

What "Arabic support" means here, concretely:
  * tashkeel (harakat) and tatweel are stripped before any comparison
  * alef variants are unified to bare alef  (أ إ آ ٱ -> ا)
  * alef maqsura becomes ya                 (ى -> ي)
  * ta marbuta becomes ha                   (ة -> ه)
  * hamza carriers are folded               (ؤ -> و , ئ -> ي)
  * Arabic-Indic digits are converted       (٠١٢٣٤٥٦٧٨٩ -> 0123456789)
So "الحقيقة", "الحقيقه", "حقيقة" and "حقيقه" all compare equal, which is what Arabic text needs
before you can count or match anything.
"""
import re

def reject_unknown(argv, allowed):
    """Stop on a flag this tool does not take, instead of quietly ignoring it.

    A typo like --facts instead of --fact would otherwise be dropped on the floor: the tool runs,
    prints a full report, and the value the user thought they passed was never used.
    """
    for x in argv:
        if x.startswith("--") and x not in allowed:
            print(f"\n  خيار مش معروف: {x}")
            print(f"  Unknown option: {x}")
            print(f"  الخيارات المتاحة / options: {' '.join(sorted(allowed))}\n")
            raise SystemExit(2)


TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
AR_CHARS = re.compile(r"[\u0600-\u06FF]")
WORD = re.compile(r"[^\W_]+(?:['\u2019][^\W_]+)*", re.UNICODE)
AR_DIGITS = str.maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669", "0123456789")

# Words that carry no meaning for scoring. Stored already normalised.
FILLER = {
    # English
    "basically", "actually", "literally", "just", "really", "very", "so", "kind", "sort", "like",
    "guys", "hey", "welcome", "today", "video", "subscribe", "channel",
    # Egyptian / MSA
    "يعني", "طبعا", "بصراحه", "خلاص", "كده", "تمام", "اوكيه", "اوكي", "امم", "اه", "اها",
    "بقي", "دلوقتي", "ماشي", "يلا", "حاجات", "حاجه",
}

VAGUE = {
    "amazing", "incredible", "insane", "crazy", "huge", "massive", "game", "changer", "secret",
    "powerful", "ultimate", "best", "revolutionary", "mind", "blowing", "unbelievable",
    "epic", "perfect", "complete", "everything",
    "جامد", "جامده", "خطير", "خطيره", "مذهل", "رهيب", "ضخم", "كبير", "اقوي", "احسن", "افضل",
    "غريب", "عجيب", "مستحيل", "خارق", "اسطوري", "وحش", "مبهر", "رهيبه",
}

STOP = {
    "the", "a", "an", "of", "for", "to", "in", "on", "and", "or", "is", "are", "was", "were", "be",
    "been", "with", "this", "that", "it", "as", "at", "by", "from", "you", "your", "i", "my", "we",
    "our", "they", "them", "he", "she", "but", "so", "if", "then", "than", "there", "here", "what",
    "which", "who", "how", "when", "where", "why", "not", "no", "yes", "do", "does", "did", "just",
    "really", "very", "like", "about", "into", "over", "out", "up", "down", "can", "could", "will",
    "would", "should", "have", "has", "had", "get", "got", "make", "made", "go", "going", "went",
    "one", "two",
    "في", "من", "علي", "الي", "عن", "مع", "ده", "دي", "دا", "هو", "هي", "انا", "انت", "احنا",
    "هم", "كان", "كانت", "يكون", "اللي", "التي", "الذي", "و", "او", "لكن", "بس", "لما", "لو",
    "كل", "بعد", "قبل", "بين", "حتي", "عشان", "علشان", "لان", "هنا", "هناك", "ايه", "ازاي",
    "ليه", "امتي", "فين", "مين", "هل", "لا", "نعم", "يا", "قد", "ما", "به", "بها", "له", "لها",
    "فيه", "فيها", "عند", "عندي", "بي", "كتير", "شويه", "برضه", "كمان",
}

YOU = {"you", "your", "youre", "yourself", "u",
       "انت", "انتي", "حضرتك", "لك", "عندك", "بتاعك", "بتاعتك", "معاك", "بيك", "فيك", "ليك",
       "لكم", "عندكم"}

STAKE = {"lose", "lost", "losing", "wasting", "waste", "quit", "fail", "failed", "broke", "cost",
         "risk", "before", "stop", "never", "die", "dying", "dead", "wrong", "mistake",
         "تخسر", "خسرت", "خساره", "خساير", "ضايع", "ضاعت", "ضيعت", "بتضيع", "فشل", "فشلت",
         "توقف", "وقفت", "خطر", "مخاطر", "تموت", "موت", "عمرك", "تعبك", "هتندم", "غلط", "غلطه"}

CURIOSITY = {"why", "how", "what", "which", "until", "before", "but", "nobody", "almost", "except",
             "reason", "actually", "who", "when", "where",
             "ليه", "ازاي", "ايه", "مين", "امتي", "فين", "بس", "محدش", "سبب", "الحقيقه", "سر",
             "السر", "علميا", "هل", "ازاى"}

CONCRETE = re.compile(
    r"(\d[\d,.]*\s?(%|k|m|x|b)?"
    r"|\d+\s?(ثانيه|ثواني|دقيقه|دقايق|ساعه|ساعات|يوم|ايام|اسبوع|اسابيع|شهر|شهور|سنه|سنين"
    r"|الف|مليون|مليار|ترليون"
    r"|second|minute|hour|day|week|month|year)s?)", re.I)

CLOSED = re.compile(r"(because|so that|which means|لان|علشان|عشان|يعني ان|وده لان)", re.I)


def norm_ar(s):
    """Normalise Arabic text for comparison. Safe on English and mixed text."""
    s = TASHKEEL.sub("", s)
    s = re.sub("[\u0625\u0623\u0622\u0671]", "\u0627", s)
    for a, b in (("\u0649", "\u064a"), ("\u0629", "\u0647"), ("\u0624", "\u0648"), ("\u0626", "\u064a")):
        s = s.replace(a, b)
    return s


def norm(s):
    """Normalise, convert Arabic-Indic digits and the Arabic percent sign."""
    return norm_ar(s).translate(AR_DIGITS).replace("\u066a", "%")


def words(s):
    """Word tokens, normalised and lowercased. Works for Arabic, English and mixed text."""
    return WORD.findall(norm(s).lower())


def word_count(s):
    return len(words(s))


def has_ar(s):
    return bool(AR_CHARS.search(s))


def lang(s):
    ar = len(AR_CHARS.findall(s))
    la = len(re.findall(r"[A-Za-z]", s))
    if ar and la:
        return "mixed" if min(ar, la) * 3 > max(ar, la) else ("ar" if ar > la else "en")
    return "ar" if ar else "en"


def mmss(t):
    t = int(t)
    h, m, s = t // 3600, (t % 3600) // 60, t % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def strip_markup(text):
    """Drop markdown headings, bold markers and screen-note-only lines: none of them are spoken."""
    keep = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("[") and s.endswith("]"):
            continue
        keep.append(re.sub(r"\*\*|__|`", "", s))
    return "\n".join(keep)


def read_text(path):
    """Read a text file as UTF-8, tolerating a BOM and bad bytes."""
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()
