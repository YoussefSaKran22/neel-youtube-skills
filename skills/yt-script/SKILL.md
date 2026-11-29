---
name: yt-script
description: >-
  سكريبت فيديو يوتيوب من فكرة خام: خمس هوكات من ٢١ فورمة، متقيّمة بأداة hookscore،
  وبعدها السكريبت الكامل مع علامات الإيقاع. Write a YouTube video script from a
  raw idea: five scored hooks off 21 formulas, then the full spoken script with
  the retention beats marked. Use for "اكتبلي سكريبت", "عايز هوك", "هبدأ الفيديو
  إزاي", "write my next video".
---

# yt-script — من فكرة لسكريبت / Idea to script

## بالعربي

### قبل ما تبدأ

1. اقرأ `profile/voice.md`. ده صوت صاحب القناة: بيتكلم إزاي، لمين، كلمات مش بيقولها، وحاجات مش
   هيدّعيها. لو فيه `TODO`، امشي على `skills/yt-setup/SKILL.md` الأول، أو اسأله عن **ترانسكريبت
   فيديو واحد من عنده** واستنتج الصوت، وقول له إنك استنتجت.
2. ممنوع تختلق رقم أو نتيجة أو مصدر. لو رقم هيكبّر الجملة ومش موجود، اسأله عليه أو اكتب الجملة من غيره.

### شكل السكريبت

**أول ١٥ ثانية هي الشغل كله.** بتعمل تلات حاجات أو الفيديو بيسرّب: تأكّد الوعد اللي العنوان قاله،
وتفتح سؤال المشاهد مش قادر يقفله، وتوري إن المكافأة موجودة فعلًا.

1. **الهوك.** اكتب **خمس** هوكات من `tools/hooks.json`، شغّلهم على `hookscore.py`، سيب أفضل اتنين،
   واعرضهم الاتنين بنتايجهم. **متسلّمش هوك واحد أبدًا.**
2. **التحويلة (٠:١٥–٠:٤٥).** جملة واحدة تقول الفيديو هيعمل إيه، وتبدأ تنفّذ فورًا. ممنوع مقدمة
   قناة، ممنوع «قبل ما نبدأ»، ممنوع «اشترك في القناة». دي أكتر حاجة بتسبب هبوط عند التلاتين ثانية.
3. **الجسم.** فكرة واحدة لكل مقطع. وكل مقطع مكتوب جنبه **إيه اللي على الشاشة**، مش الكلام بس —
   راس بيتكلم من غير حاجة تتشاف يبقى بودكاست.
4. **المكافأة.** نفّذ اللي الهوك وعد بيه، بوضوح، وقول إنك بتديهوله دلوقتي.
5. **القفلة.** طلب واحد. مش تلاتة.

### أوامر

```bash
python3 tools/hookscore.py hooks.txt          # ترتيب كل الهوكات
python3 tools/hookscore.py --hook "هوك واحد"  # هوك واحد بالتفصيل
python3 tools/hookscore.py hooks.txt --json   # مخرج للماكينة
python3 tools/scriptcheck.py script.md --target 420 --profile profile/voice.md
```

`scriptcheck.py` بيفحص السكريبت قبل ما تسلّمه: الهوك، البداية المحرّمة، الطول على وقت الهدف، طول
الجمل، الحشو، الكلمات الأجنبية، الأرقام اللي محتاجة مصدر، القفلة، وملاحظات «على الشاشة». اللي
بيرجع `x` يتصلح قبل التسليم، واللي بيرجع `!` بص عليه وقرر.

### اللي تسلّمه

- أفضل هوكين، ونتيجة كل واحد (الخمس خصائص + الحكم + الفورمة)
- السكريبت مقطع بمقطع، وكل مقطع جنبه `[على الشاشة: ...]`
- تقدير المدة: **العامية المصرية ≈ ١٢٠–١٣٠ كلمة في الدقيقة**، والفصحى المقروءة ≈ ١٣٥–١٤٠،
  والإنجليزي ≈ ١٥٠. الرقم ده تقدير للقراءة الجهرية، مش مقياس على تسجيلك — قيسه من ترانسكريبت فيديو
  قديم لو عندك، وعدّل `--wpm` في `storyboard.py` على أساسه.
  قول الرقم ده بوضوح، ومتعدّلش كلامك عشان توصل لرقم معيّن.
- سطر واحد: أنهي فورمة كسبت، وليه مناسبة للفكرة دي تحديدًا.

### بعد السكريبت

- **قبل التسليم:** شغّل `python3 tools/claims.py script.md` على السكريبت، وعدّي على كل رقم وادعاء
  بـ`skills/yt-factcheck/SKILL.md`. السكريبت اللي فيه رقم من غير مصدر مش جاهز.
- **بعد التسليم:** `skills/yt-storyboard/SKILL.md` بيحوّل السكريبت لستوري بورد وقايمة أصول،
  و`skills/yt-package/SKILL.md` بيكتب العنوان والصورة المصغرة على نفس الوعد.

### قاعدة اللغة

- الحوار عامية مصرية طبيعية. الفصحى في العنوان والوصف والمصطلح العلمي الدقيق بس.
- جمل قصيرة. الجملة اللي بتتقالش في نفس واحد، تتقسم.
- متترجمش حرفيًا من الإنجليزي: «دعونا نتعمق» مش عربي، «تعالى نشوف» عربي.

## English

1. Read `profile/voice.md` first (who they talk to, how they talk, words they never use, claims they
   will not make). If it has TODOs, run `skills/yt-setup/SKILL.md` first, or ask for one of their
   transcripts and say you inferred.
2. Never invent a number, result or source. Ask, or write the line without it.
3. **Hook:** write FIVE against `tools/hooks.json`, score with `hookscore.py`, keep the top two, show
   both with their panels. Never hand over one hook.
4. **The turn (0:15-0:45):** one sentence saying what the video does, then start doing it. No channel
   intro, no "before we get started", no subscribe pitch.
5. **Body:** one idea per beat, each beat marked `[ON SCREEN: ...]`.
6. **Payoff:** deliver what the hook promised and say you are delivering it.
7. **Close:** one ask, not three.
8. Fact-check before delivery (`tools/claims.py`), then hand off to `yt-storyboard` and `yt-package`.
9. Hand back: the two hooks with panels, the script beat by beat, a runtime estimate (Egyptian Arabic
   ~120-130 wpm, English 150), and one line naming the winning formula and why it fits.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. المهارة بتكتب وإنت بتنشر. آخر سطر دايمًا: **ننزله ولا نعدل؟**
Nothing here publishes. This skill writes and you publish. **Ship it, or change it?**
