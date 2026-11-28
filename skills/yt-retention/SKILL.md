---
name: yt-retention
description: >-
  قراءة تصدير الاحتفاظ بالمشاهدين من يوتيوب ستوديو، وتحديد اللحظة اللي الناس
  سابت عندها، واللي يتغير. Read a YouTube Studio audience-retention export and
  find where viewers actually leave. Use for "ليه الناس بتسيب", "retention".
---

# yt-retention — الناس سابت فين وليه

## بالعربي

جراف الاحتفاظ هو أحسن فيدباك صادق بيديه يوتيوب. تقريبًا محدش بيصدّره.

```bash
python3 tools/retention.py retention.csv --duration 600
python3 tools/retention.py retention.csv --transcript transcript.srt
```

إزاي تجيب الملف: Studio ← فيديو ← Analytics ← Engagement ← جراف الاحتفاظ ← أيقونة التنزيل ←
"Audience retention". عمودين: الموضع (نسبة أو ثواني) والنسبة اللي لسه بتتفرج.

### تلات مشاكل مختلفة، وتلات حلول مختلفة

- **HOOK LEAK — تسريب البداية.** اللي راح في أول ٣٠ ثانية. أقل من ٢٥٪ يبقى صحي. ده دايمًا أول حاجة
  تتصلح، ودايمًا في أول ١٥ ثانية من **السكريبت**، مش في المونتاج.
- **CLIFFS — منحدرات.** هبوط واحد حاد. المنحدر لحظة: تغيير موضوع من غير إشارة، قراءة رعاية، تمهيد
  طويل. مع `--transcript` الأداة بتطبع اللي كان بيتقال عندها، وده اللي بيخلي التقرير قابل للتنفيذ
  بدل ما يكون معلومة لطيفة.
- **SLIDE — انزلاق.** النزيف الثابت في النص. انزلاق ثابت = إيقاع. علاجه قص، مش إعادة كتابة.

### اللي تسلّمه

سمّي أكبر تسريب واحد، وعلاج واحد. مش قايمة خمسة. وبعدين، لو طلب، الباقي. ولو تسريب البداية صحي
والانزلاق ثابت، قول إن الفيديو كويس والمشكلة في التغليف — وحوّله لـ `yt-package`.

### عربي

- جراف الاحتفاظ العربي بيتأثر بالكابشن: لو الكابشن صغير أو بيتعارض مع النص التفسيري، الناس بتمشي في
  نفس اللحظة اللي الكابشن بيتلخبط فيها. لو المنحدر عند لحظة كابشن، ده مش مشكلة كلام.
- قارن فيديوهاتك ببعض، مش بقناة تانية: طول الفيديو وجمهوره بيغيّروا شكل الجراف أكتر من أي حاجة تانية.

## English

Three different problems with three different fixes: HOOK LEAK (first 30 seconds, healthy under 25%,
always a script fix), CLIFFS (single steep drops, a moment; with `--transcript` it prints what was
being said there), and SLIDE (steady middle bleed, a pacing fix by cutting). Hand back the single
biggest leak and one change for it, not a list of five.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
