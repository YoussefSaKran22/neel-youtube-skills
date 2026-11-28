---
name: yt-viral
description: >-
  إيه الشغال فعلًا في المجال، مرتب بمضاعف فوق متوسط كل قناة نفسها، وبعدها اسم
  الفورمة. Find what is working in the niche ranked by multiple over each
  channel's own median. Use for "إيه الشغال دلوقتي", "فيديوهات ناجحة في مجالي".
---

# yt-viral — المضاعف، مش عدد المشاهدات

## بالعربي

عدد المشاهدات الخام بيرتب حجم القناة، مش الفكرة. الأداة دي بترتب بـ**المضاعف فوق متوسط القناة
نفسها**، وهي النسخة الوحيدة من السؤال اللي بتتكلم عن الفيديو.

```bash
python3 tools/swipe.py collected.json --min 2.0
python3 tools/swipe.py collected.json --json
```

### تجميع المدخلات

محتاج **٤ فيديوهات على الأقل لكل قناة**، وإلا المتوسط مش معناه حاجة، والأداة هتسيب القناة وتقولك
إنها سيبتها. جمّعهم بالطريقة اللي تريح صاحب القناة: `yt-dlp --flat-playlist -J` على رابط القناة أسرع
طريقة، الصفحة العامة شغالة، وقايمة يدوية شغالة.

```json
[{"channel":"...","title":"...","views":412000,"url":"...","duration":613}]
```

**اقرا، متسحبش.** قوايم عامة بس، مفيش جلسة مسجّل فيها دخول، مفيش بيانات حساب حد.

### قراءة المخرج

المضاعف هو الإشارة. سطر الفورمة حكم على **العنوان**، متطابق على `tools/hooks.json` — وهو مش ادعاء
إن ده سبب نجاح الفيديو، وقول كده لما تعرض النتايج.

اللي تسلّمه: أفضل خمسة بمضاعفاتهم، الفورمة اللي كل واحد استخدمها، والحاجة البنيوية الواحدة المشتركة.
وبعدها السطر الأصعب: مين فيهم صاحب القناة يقدر يعمله الأسبوع ده، بصوته، وباللي عنده.

### عربي

- في المجال العربي، القناة الكبيرة بتبقى ٥–١٠ أضعاف الصغيرة، فالمضاعف بيبان أوضح. فيديو ٢٠٠ ألف على
  قناة متوسطها ٢٠ ألف = ١٠×، وده اللي يستاهل دراسة.
- العنوان العربي اللي فيه سؤال أو رقم بيكسب أكتر في العادة — بس ده حكم على الكلام اللي على الشاشة،
  مش على سبب المشاهدات.

## English

Raw views rank channel size. This ranks by multiple over each channel's own median, which needs at
least four videos per channel (the tool skips thin channels and says so). Collect from public
listings only, never a logged-in session. The formula line is a judgement about the title, not a
claim about why the video worked - say so when you present it. Hand back the top five with multiples,
their formulas, and the ONE structural thing they share, then which of those the creator could
actually make this week in their own voice.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
