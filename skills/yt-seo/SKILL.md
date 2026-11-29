---
name: yt-seo
description: >-
  كتابة الوصف والوسوم والنص الموجّه للبحث، على الاستعلام اللي حد بيكتبه فعلًا.
  Write the description, tags and search-facing text aimed at the query a real
  person types. Use for "الوصف", "وسوم", "SEO", "الفيديو مش بيتشاف".
---

# yt-seo — الوصف والبحث

## بالعربي

البحث أداة أصغر من التغليف، وأكبر مما الناس فاكرة، للفيديوهات اللي بتفضل تتشاف بمرور الوقت. لو
الفيديو موجّه لفيد المشتركين، قول كده، واصرف المجهود على `yt-package` بدلًا منه.

### قبل ما تبدأ

1. اقرأ `profile/voice.md`. لو فيه `TODO`، امشي على `skills/yt-setup/SKILL.md` الأول — متخمّنش الأسلوب.
2. ممنوع رقم أو نتيجة أو مصدر مش موجود.

### الوصف

- **أول سطرين هما اللي بيتقروا.** بيظهروا قبل «...المزيد» وهما مقتطف البحث. قول الفيديو بيدي إيه،
  بنفس الكلمات اللي المشاهد كان هيكتبها.
- بعدهم اللينك أو المصدر، لو فيه، عشان يبقى فوق الطية.
- بعدهم الشابترز (`yt-chapters` بيكتبهم).
- بعدهم النسخة الطويلة: بيتكلم عن إيه، لمين، وبيعتمد على إيه.

### الوسوم، بصراحة

الوسوم إشارة ضعيفة ويوتيوب نفسه قال كده. استخدمها للتمييز — الإملاءات المختلفة، أسماء الأدوات،
الاختصارات اللي الناس بتكتبها — وخلاص. حيطة وسوم مش استراتيجية، وحشر وسوم مش ليها علاقة مخالف للشروط.

الأرقام الرسمية (توثيق يوتيوب، نوفمبر ٢٠٢٦): **الوسوم** مفيش حد لعددها، بس القايمة كلها ٥٠٠ حرف،
والفاصلة بين الوسوم والاقتباسين اللي يوتيوب بيحطهم حوالين أي وسم فيه مسافة بيتحسبوا من الـ٥٠٠.
**الهاشتاجات** تلاتة بس بتظهر فوق العنوان، وأكتر من ٦٠ في الفيديو معناها إن يوتيوب بيتجاهلهم كلهم
(رقم ١٥ اللي منتشر في المواقع قديم). **الوصف** ٥٠٠٠ حرف، و**العنوان** ١٠٠.

**بالعربي الوسوم بتفرق أكتر شوية** بسبب تعدد الإملاءات: اكتب «القلب» و«القلب العضلي» و«heart» مع بعض
لو الفيديو عن القلب، واكتب الإملاءات البديلة (ه/ة، ي/ى، أ/ا) للأسماء المهمة.

### الأداة

```bash
python3 tools/seo.py --title "..." --script script.md --transcript transcript.srt
python3 tools/seo.py description.txt --title "..."
python3 tools/seo.py --title "..." --tags "طماطم, تاريخ الأكل, مطبخ"
```

الأول بيكتب مسودة وصف: أول سطر من السكريبت، فقرتين، الفصول من الترانسكريبت، وسطر هاشتاجات — وبتعدّلها
إنت. التاني بيفحص اللي إنت كتبته على الحدود اللي فوق. `--tags` بيحسب ميزانية الوسوم بالطريقة اللي
يوتيوب بيحسب بيها، مش بطريقة عدد الكلمات.

### اختبار الاستعلام

قبل ما تسلّم أي حاجة، اكتب التلات استعلامات اللي الفيديو المفروض يكسبها، واتأكد إن العنوان وأول
سطرين في الوصف فيهم كلمات الاستعلامات دي. لو مش فيهم، المشكلة في العنوان، مش في الوصف.

## English

The first two description lines are the only ones anyone reads: they show above "...more" and they
are the search snippet. Then the link, then chapters, then the long version. Tags are a weak signal
(YouTube says so): use them for disambiguation, spellings, tool names. The documented numbers: tags
have no count limit but the whole list is 500 characters, commas and the quotes around a multi-word
tag included; three hashtags show above the title and more than 60 means all of them are ignored; the
description is 5,000 characters and the title 100. `tools/seo.py` builds a draft and checks all of it.
Before handing anything over, write the three queries this video should win and check the title and
first two lines contain those words. In Arabic, spelling variants (ه/ة, ي/ى, أ/ا) matter more.

## البوابة / The gate

مفيش حاجة بتتنشر من هنا. آخر سطر دايمًا: **ننزله ولا نعدل؟** — Ship it, or change it?
