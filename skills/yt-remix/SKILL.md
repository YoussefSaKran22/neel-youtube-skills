---
name: yt-remix
description: >-
  فيديو واحد ← تلات شورتس + بوست + ثريد، كل واحد بأول سطر بتاعه. One video into three
  Shorts, a post and a thread, each with its own first line. Use for "حوّله بوست",
  "ثريد", "remix", "repurpose", "post this video".
---

# yt-remix — فيديو واحد، خمس حاجات

## بالعربي

الفيديو الطويل بيتعمل مرة، وبيتشاف مرة. الشورتس والبوست والثريد هي اللي بتوصل لناس مش هتفتح فيديو
٧ دقايق من حد ما سمعتش عنه.

```bash
python3 tools/social.py post.txt --platform x
python3 tools/social.py thread.txt --platform x --thread
python3 tools/social.py --list
```

### الفرق بين الخمسة

| الحاجة | وظيفتها | أول سطر |
| --- | --- | --- |
| شورت | لحظة بتعيش لوحدها | الهوك بتاعها، مش سطر الفيديو الطويل |
| بوست | فكرة واحدة + سياق + لينك | الجملة اللي تخلي حد يدوس |
| ثريد | الفكرة متقسّمة على ٥–٨ بوستات | البوست الأول هو الهوك |
| وصف يوتيوب | بحث + شابترز | أول سطرين |
| كابشن | سياق سريع | مش عنوان تاني |

### قواعد

1. **مفيش نسخ ولزق.** أول سطر الفيديو الطويل بيفترض سياق المشاهد الجديد مش عنده. كل فورمات بياخد
   أول سطر مكتوب له.
2. **البوست مش ملخص.** الملخص بيقول «الفيديو بيتكلم عن الطماطم». البوست بيقول «الطماطم كانت في
   الحدائق زينة لأن الناس كانت فاكرة إنها سامة» وبعدها اللينك.
3. **الثريد: كل بوست بيقف لوحده.** الناس بتشوف بوست واحد من الثريد في سكرين شوت. لو مش مفهوم لوحده،
   اتكتب غلط.
4. **الحدود بتتفحص، مش بتتخمّن.** X = ٢٨٠ حرف، Threads = ٥٠٠، تليجرام = ٤٠٩٦، إنستجرام = ٢٢٠٠.
   `social.py` بيعدها ويقولك الزيادة كام.
5. **مفيش رقم جديد.** كل رقم في البوست أو الثريد لازم يكون اتفحص في `yt-factcheck` الأول. البوست
   بيتشير أكتر من الفيديو، وبيتصوّر أكتر.

### العملية

1. اقرا الترانسكريبت، واختار **٣ لحظات** بتعيش لوحدها (٢٠–٥٥ ثانية). التفاصيل في
   `skills/yt-shorts/SKILL.md`.
2. لكل شورت: أول سطر جديد + تقييم بـ`hookscore.py`.
3. اكتب **بوست واحد**: فكرة واحدة، سطر سياق، لينك.
4. اكتب **ثريد ٥–٨ بوستات**: الأول هوك، كل واحد بيقف لوحده، وآخر واحد فيه اللينك.
5. شغّل `social.py` على كل حاجة، وصلّح الطويل.

### اللي تسلّمه

التلات شورتس (بأول سطر ودرجته)، البوست، الثريد، ونتيجة فحص الطول. وسطر: إيه اللي محتاج تصميم زيادة
(كابشن الشورت، الصورة المصغرة للبوست).

## English

One long video becomes three Shorts, one post and one thread, and each gets its own first line: a
long-video line assumes context a new viewer does not have. The post is not a summary, it is the one
sentence that makes someone click. In a thread every post must stand alone, because people meet it as
a single screenshot. Check lengths with `social.py` (X 280, Threads 500, Telegram 4096, Instagram
2200) and fact-check every number again before it leaves the video.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
