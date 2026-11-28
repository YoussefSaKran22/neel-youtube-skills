---
name: yt-edit
description: >-
  تحويل ترانسكريبت تسجيل خام لقائمة قرارات مونتاج: سكتة، حشو، وإعادة تصوير،
  بالتوقيتات. Turn a raw recording's transcript into an edit decision list —
  dead air, filler cues, retakes, with timecodes. Use for "نظّف الفيديو",
  "قص الفراغات", "edit this", "tighten this".
---

# yt-edit — قائمة قطع من الترانسكريبت

## بالعربي

قائمة قرارات مونتاج من ترانسكريبت موقّت. الأداة بتطبع القطعات، وإنت بتنفّذها في برنامجك.

```bash
python3 tools/deadair.py transcript.srt                  # srt أو vtt أو whisper json
python3 tools/deadair.py transcript.srt --floor 0.35     # حساسية أعلى
python3 tools/deadair.py transcript.srt --json
```

مفيش ترانسكريبت؟ اطلبه أو اعمله الأول: `whisper` أو `faster-whisper` أو تراك الترجمة اللي يوتيوب
بيعملها على رفعة غير معلنة. **متخمّنش التوقيتات.**

### بتلاقي إيه

- **DEAD** — فراغات أطول من الأرضية، وبتتقص من **النص** عشان الناحيتين يفضل فيهم نَفَس. القص
  ملزوق في الكلام هو اللي بيخلي التسجيل المضغوط يبان بيتنهّد.
- **FILLER** — مقاطع مش فيها غير حشو. بالعربي: امم، اه، إيه، يعني، طيب، خلاص، بصراحة، كده، تمام،
  أوكيه، يلا، «يعني إيه»، «زي ما قلت».
- **REPEAT** — جملة اتبدأت من جديد. بتتقارن بآخر مقطع فيه **كلام فعلي**، مش بالمقطع اللي قبله حرفيًا،
  لأن معظم الإعادات بينها «يعني» أو «امم».

### متعملش إيه

مش بتلمس الميديا. مش عندها رأي في البِكادر. «٤٠٪ قطع» يعني ٤٠٪ من **الكلام**؛ لو في الفيديو عرض
صامت طويل، الرقم ده غلط — راجع التقرير على الفوتاج قبل ما تثق في المدة اللي في الآخر.

### ملاحظات عربية

- الترانسكريبت العربي من Whisper كويس، بس بيتلخبط في الأسماء العلمية — راجعهم قبل ما تعتمد على القطع.
- لو الملف بصيغة SRT وفيه أسطر عربية معكوسة العرض، ده مش مشكلة في الملف؛ التوقيتات سليمة والأداة
  بتقرا النص زي ما هو.
- لو التسجيل فيه لهجة قوية، الفلتر ممكن ميعرفش بعض الحشو — ضيفه بنفسك في القايمة اللي فوق وابقى
  ابعته لصاحب الحزمة يتحدّث.

## English

An edit decision list from a timestamped transcript. It prints the cuts, you apply them. `DEAD` gaps
are trimmed from the middle so both sides keep a breath; `FILLER` cues are filler-only; `REPEAT` is a
restarted sentence compared against the last real speech cue. It never touches media, and a percentage
cut is a cut of SPEECH, so check the runtime against footage with long silent stretches.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
