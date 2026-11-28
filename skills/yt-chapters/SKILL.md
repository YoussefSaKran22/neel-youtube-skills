---
name: yt-chapters
description: >-
  شابترز من الترانسكريبت، متأكدة من قواعد يوتيوب اللي من غيرها مش بتظهر.
  Write YouTube chapters from a transcript, validated against YouTube's own
  rules so they actually render. Use for "شابترز", "توقيتات", "add chapters".
---

# yt-chapters — شابترز بتظهر فعلًا

## بالعربي

```bash
python3 tools/chapters.py transcript.srt --target 8
python3 tools/chapters.py transcript.srt --json
```

### القواعد، وهي مش اختيارية

قايمة شابترز بتكسر واحدة من دول **مش بتتحول شابترز خالص** — البلوك بيقعد في الوصف من غير ما يعمل
حاجة:

- أول مدخل لازم يكون **00:00**.
- لازم يكون فيه **٣ على الأقل**.
- كل واحد لازم يكون **١٠ ثواني** على الأقل.

الأداة بتفحص التلاتة وبتقولك لو القايمة غلط، بدل ما تسيبك تلزقها وتستنى.

### غيّر عنوان كل سطر

`chapters.py` بيلاقي **الحدود** كويس — بيقيّم الوقفات اللي إنت خدتها بقد إيه المفردات بتتغير عندها.
العناوين اللي بيطلعها هي كلمات الموضوع، وهي **مسودة**. شابتر اسمه «الصور العناوين التغليف» ده
placeholder. أعد كتابة كل واحد كوعد القسم ده، بصوت صاحب القناة، **٢–٤ كلمات عربي** (٤–٥ إنجليزي).

الشابترز كمان أداة تشخيص للاحتفاظ: القسم اللي مش قادر تسميه في ٤ كلمات، يا هو قسمين، يا هو حشو.

### عربي

- ابدأ الشابتر بفعل أو باسم واضح: «القلب بيفكر إزاي»، مش «مقدمة» و«الجزء التاني».
- متكتبش «مقدمة» كأول شابتر — أول ٠:٠٠ هو الهوك، فسمّيه بالوعد اللي فيه.

## English

Chapters from a transcript, validated against YouTube's rules: first entry 00:00, at least three,
each at least 10 seconds. The tool finds boundaries from your pauses scored by vocabulary shift; the
titles it emits are draft topic words, so rewrite every one as the promise of that section in the
creator's voice, 2-4 words (Arabic) or 3-5 (English).

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
