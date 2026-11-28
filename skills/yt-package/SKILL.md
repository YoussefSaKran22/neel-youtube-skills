---
name: yt-package
description: >-
  كتابة وفحص العنوان والصورة المصغرة كوحدة واحدة: الطول، التكرار، والغموض.
  Write and lint the title and thumbnail as one pairing, checking truncation,
  duplication and vagueness before publish. Use for "عايز عنوان", "الصورة
  المصغرة", "الـ CTR واطي", "title ideas", "thumbnail text".
---

# yt-package — العنوان والصورة المصغرة كوحدة واحدة

## بالعربي

العنوان والصورة المصغرة **حاجة واحدة**. كتابتهم كل واحد لوحده هي سبب معظم فشل التغليف: الصورة
بتكرر العنوان، ونص مساحة الكليك بتقول نفس الحاجة مرتين.

```bash
python3 tools/title.py --title "..." --thumb "..."
python3 tools/title.py titles.txt              # عنوان في كل سطر، مرتب
python3 tools/title.py --title "..." --json
```

### قبل ما تبدأ

1. اقرأ `profile/voice.md` (بيتكلم إزاي، لمين، كلمات مش بيقولها، حاجات مش هيدّعيها). لو فيه
   `TODO`، امشي على `skills/yt-setup/SKILL.md` الأول.
2. ممنوع رقم أو نتيجة أو مصدر مش موجود.

### القواعد اللي الأداة بتفحصها، وليه

- **٦٠ حرف** هو مكان ما بحث الديسكتوب بيقطع، و**٤٠** في فيد الموبايل. الاتنين بيتقالوا لأنهم بيفشلوا
  بشكل مختلف: قطع الديسكتوب بيضيّع الآخر، وقطع الموبايل ممكن يضيّع الموضوع نفسه.
  **للعربي:** الحرف العربي أطول شوية من اللاتيني في المتوسط، فخلي هدفك ٤٥–٥٥ حرف للديسكتوب و٢٥–٣٠
  للموبايل، وجرّب تقرا العنوان على موبايل حقيقي قبل ما تنزّل.
- **الصورة المصغرة ممنوع تكرر العنوان.** كلمات مختلفة، نفس الوعد.
- **٣ كلمات بالكتير على الصورة.** في حجم الفيد كلمة رابعة بتبقى بقعة رمادية. بالعربي ٢–٣ كلمات
  كفاية، لأن الكلمة العربية أطول.
- **رقم أو اسم أو تاريخ** بيكسب كل الصفات المتاحة.
- **كلمتين كابيتال** سقف قبل ما العنوان يبقى سبام (بالإنجليزي). بالعربي مفيش كابيتال، فعلامة الصداع
  هي الكشيدة «ـ» والتكرار «؟؟؟» و«!!!» — الأداة بتفحصهم برضه.

### اكتب عشرة، سيب اتنين

ولّد عشرة عناوين، شغّلهم كلهم على `title.py`، اعرض أفضل تلاتة بنتايجهم والمشكلة المحددة في كل واحد.
وللفايز، اكتب بريف الصورة: التعبير، الكادر، التلات كلمات، والخلفية لازم تعمل إيه عشان التباين يفضل
واضح في حجم الفيد.

### بالعربي كمان

- العنوان العربي بيقرأ أحسن لو الفعل في الأول: «إزاي جسمك بيشتغل من غيرك» أقوى من «جسمك: إزاي بيشتغل».
- الأرقام العربية (١٢٣) مقروءة أكتر من اللاتينية (123) في العنوان العربي — بس خليك ثابت في الاختيار.
- متكتبش العنوان بفصحى ثقيلة والكلام في الفيديو عامية؛ خلي العنوان بنفس نبرة الفيديو.

## English

Title and thumbnail are ONE unit. Writing them separately is why packaging fails: the thumbnail
repeats the title and half the click surface says the same thing twice. Read `profile/voice.md`
first; never invent a figure. Limits: 60 chars desktop, 40 mobile (Arabic: aim 45-55 / 25-30). The
thumbnail must not repeat the title, three words max, a number/name/date beats any adjective, two
all-caps words is the ceiling (in Arabic: no kashida stretching, no repeated ؟؟ or !!). Generate ten
titles, run them all, show the top three with their specific issue, then write the thumbnail brief.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
