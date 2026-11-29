---
name: yt-shorts
description: >-
  الشورتس المستخبية جوه الفيديو الطويل، مع أول سطر جديد لكل واحد. Find the
  Shorts hiding inside a long video and write them from the transcript. Use for
  "شورتس", "قطّع الفيديو", "cut this into shorts", "repurpose".
---

# yt-shorts — الشورتس اللي جوه الفيديو

## بالعربي

الشورت اللي بيتقص من فيديو طويل **مش** أحسن لحظة فيه. هو لحظة **بتعيش من غير الفيديو اللي حواليها**،
وده مجموعة أصغر بكتير.

### الاختيار

ابدأ بالأداة: `python3 tools/shorts.py transcript.srt` بترتّب المقاطع بتوقيتاتها وسكور كل واحد،
وبتديها ليك بالأول سطر وآخر سطر عشان ترفض من غير ما تقرا الترانسكريبت كله. الأداة مش بتشوف الكادر،
فالقرار النهائي ليك.

وهي بتدوّر على مقاطع من **٢٠ لـ ٥٥ ثانية** فيهم التلاتة دول:

1. بيفتح على فكرة كاملة. لو أول جملة محتاجة الدقيقة اللي قبلها، ده مش شورت.
2. فيه تحويلة — ادعاء، وبعده حاجة بتعقّده أو بتثبته.
3. بينتهي بجملة، مش بكلام بيضيع.

رتّب المرشحين واعرض أفضل خمسة بتوقيتاتهم وأول سطر في كل واحد، عشان يقدر يرفض واحد من غير ما
يقرا الترانسكريبت كله.

### كتابة كل واحد

- **أول سطر جديد.** سطر الفيديو الطويل بيفترض سياق المشاهد الجديد مش عنده. اكتب البديل وشغّله على
  `tools/hookscore.py`.
- **نص على الشاشة أول ثانيتين**، بكلمات مختلفة عن السطر اللي بيتقال.
- **نقطة تكرار (loop):** آخر سطر بيجهّز إيه عشان أول سطر يجاوبه.
- **ملاحظة كادر رأسي:** إيه اللي بيتقص من إطار ١٦:٩، وهل ده يفرق.

### عربي — الفرق المهم

- الشورت العربي بيموت في أول ثانية لو بدأ بـ«النهارده هنتكلم عن». ابدأ بالسؤال أو بالمفاجأة.
- الكابشن في الشورت الرأسي بياخد مساحة أكبر بكتير من الفيديو الطويل: **متكتبش نص تفسيري في نفس
  المكان**. الكابشن كبير ومقروء، من غير خلفية سودا، ولونه مناسب للمشهد.
- آخر ثانية في الشورت العربي محتاجة جملة تقفل، مش «وكده نكون خلصنا».

### بعد الشورتس

- عايز البوست والثريد كمان؟ `skills/yt-remix/SKILL.md`.
- أي رقم في الشورت بيتفحص تاني قبل النشر: `skills/yt-factcheck/SKILL.md`.

## English

A Short cut from a long video is a moment that survives without the video around it. Run
`python3 tools/shorts.py transcript.srt` first: it ranks 20-55s spans on those three things and prints
each with its first and last line. It cannot see the frame, so the final call is yours. Show the top five with
timecodes and first lines. For each: write a NEW first line and score it with `hookscore.py`, give
on-screen text for the first two seconds in different words, name the loop point, and note the
vertical crop.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
