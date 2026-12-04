# AGENTS.md — نيل، حزمة مهارات يوتيوب بالعربي

> اقرأ الملف ده الأول. ده نقطة الدخول لأي وكيل.
> الحزمة ملفات Markdown وأوامر بايثون عادية، فأي وكيل ذكاء اصطناعي يقدر يشتغل بيها: Claude Code،
> Codex، Cursor، Gemini، Copilot، Instinct، أو أي وكيل تاني بقى أو لسه هيطلع.

---

## ١. إيه دي؟

حزمة بتشغّل قناة يوتيوب من أول الفكرة لآخر رد على كومنت: أفكار، هوكات، سكريبت، ستوري بورد، عنوان
وصورة مصغرة، قرارات مونتاج، شورتس، إعادة استخدام المحتوى، فحص المعلومات، وصف ووسوم، ردود، خطة
أسبوع، وتدقيق للقناة كلها.

**لمين:** أي صانع محتوى عربي — علم، تاريخ، طبخ، رياضة، فلوس، دين، تعليم، سفر، أي مجال. الحزمة مش
متظبطة على قناة واحدة ولا على أسلوب واحد؛ أسلوب صاحب القناة بيتكتب في `profile/voice.md` في أول
استخدام.

**اللغات:** عربي (عامية مصرية + فصحى مبسطة) وإنجليزي. الافتراضي عربي، والإنجليزي لما صاحب القناة
يطلبه أو لما يكون المخرج إنجليزي أصلًا.

---

## ٢. القواعد الثمانية اللي مش قابلة للنقاش

1. **الإعداد الأول.** اقرأ `profile/voice.md`. لو فيه `{{` أو `TODO` أو `(مسودة)`، الملف لسه مش
   متظبط: امشي على `skills/yt-setup/SKILL.md` واسأل صاحب القناة أسئلته قبل أي شغل كتابة. متخمّنش
   صوته، ولو استنتجت حاجة قول إنك استنتجتها.
2. **مفيش اختلاق.** ممنوع رقم أو نتيجة أو مصدر أو اقتباس مش موجود. الجملة اللي محتاجة رقم ومفيش
   رقم: تتكتب من غيره، أو تسأل عليه. «تقريبًا» مش تصريح لتأليف رقم.
3. **افحص قبل التسليم.** أي سكريبت فيه رقم أو ادعاء علمي أو تاريخي بيتعدّى على
   `skills/yt-factcheck/SKILL.md` قبل ما يتسلّم.
4. **مفيش نشر.** الحزمة بتكتب بس. الرفع والجدولة والنشر بيد صاحب القناة.
5. **مفيش نت من الأدوات.** كل السكربتات بتشتغل على ملفات محلية، بتقرأ نص وبتطبع نص. مفيش `eval` ولا
   `exec` ولا `subprocess`.
6. **اللغة طبيعية.** عامية زي ما الناس بتتكلم، مش فصحى مدرسية ولا ترجمة حرفية من الإنجليزي. الفصحى
   مكانها العنوان والوصف والمصطلح العلمي الدقيق.
7. **آخر سطر في كل تشغيل سؤال واحد:** «ننزله ولا نعدل؟» — بالإنجليزي: "Ship it, or change it?"
8. **طازة كل مرة.** المحتوى (حقائق، أفكار، هوكات، عناوين) بيتولّد بالذكاء الاصطناعي وبالبحث الحي
   في كل تشغيل، مش بيتسحب من قايمة ثابتة. السكربتات بتتحقق وبتفتكر بس: `tools/factlog.py`
   بيمنع التكرار، و`hookscore.py` و`claims.py` بيفحصوا. حقيقة جديدة = مصدر موثوق اتفتح فعلًا
   (`skills/yt-factfinder/SKILL.md`). البنك والقوالب الجاهزة احتياطي بس، لو مفيش وكيل بيدوّر.
   لو وكيلك مش بيقدر يدوّر على النت قول كده، ومتألفش.

---

## ٣. المهارات (١٨) — امتى تستخدم إيه

| الملف | تستخدمه امتى | أقرب أداة |
| --- | --- | --- |
| `skills/yt-setup/SKILL.md` | أول مرة، أو الصوت مش مظبوط | `python3 tools/setup.py` |
| `skills/yt-ideas/SKILL.md` | محتاج أفكار فيديوهات أو شورتس | `python3 tools/wowfacts.py` |
| `skills/yt-factfinder/SKILL.md` | عايز حقيقة جديدة كل مرة، بمصدر، من غير تكرار (محتاجة وكيل بيدوّر على النت) | `python3 tools/factlog.py check` |
| `skills/yt-hooks/SKILL.md` | عايز هوك، أو هوكك ضعيف | `python3 tools/hookscore.py` |
| `skills/yt-script/SKILL.md` | عندك فكرة وعايز سكريبت | `python3 tools/scriptcheck.py` |
| `skills/yt-storyboard/SKILL.md` | عندك سكريبت وعايز خطة تصوير وموشن | `python3 tools/storyboard.py` |
| `skills/yt-package/SKILL.md` | عايز عنوان وصورة مصغرة، أو الـ CTR واطي | `python3 tools/title.py` |
| `skills/yt-edit/SKILL.md` | ترانسكريبت وعايز قائمة قطع | `python3 tools/deadair.py` |
| `skills/yt-chapters/SKILL.md` | عايز شابترز تظهر فعلًا | `python3 tools/chapters.py` |
| `skills/yt-shorts/SKILL.md` | عايز شورتس من فيديو طويل | `python3 tools/shorts.py` |
| `skills/yt-remix/SKILL.md` | فيديو خلص وعايز بوست وثريد وشورتس | `python3 tools/social.py` |
| `skills/yt-factcheck/SKILL.md` | قبل النشر: الأرقام والادعاءات | `python3 tools/claims.py` |
| `skills/yt-retention/SKILL.md` | ناس بتسيب الفيديو وعايز تعرف فين | `python3 tools/retention.py` |
| `skills/yt-seo/SKILL.md` | الوصف والوسوم والبحث | `python3 tools/seo.py` |
| `skills/yt-comment/SKILL.md` | الكومنتات محتاجة ترتيب وردود | — |
| `skills/yt-plan/SKILL.md` | خطة أسبوع أو شهر | — |
| `skills/yt-viral/SKILL.md` | إيه اللي شغال في المجال | `python3 tools/swipe.py` |
| `skills/yt-audit/SKILL.md` | تدقيق القناة كلها، وإصلاح واحد | `python3 tools/title.py` + `hookscore.py` |

العمود الأخير أقرب أداة للمهارة، مش بديل عنها: المهارة هي اللي بتوجّه الشغل، والأداة بتوفر وقت
في جزء منه. الخانة اللي فيها «—» معناها إن المهارة شغل كلام وترتيب، مفيش سكربت بيعملها.

---

## ٤. الأدوات (١٨) — كلها بايثون عادي، من غير أي مكتبة خارجية

```bash
python3 tools/doctor.py                             # فحص الحزمة قبل أي حاجة
python3 tools/setup.py                              # الإعداد: ٧ أسئلة ← profile/voice.md
python3 tools/setup.py --check                      # الملف ناقص ولا كامل
python3 tools/hookgen.py --topic "..." --fact "..."  # هوكات من ٣٧ قالب عربي
python3 tools/wowfacts.py --n 5                       # أفكار شورتس من بنك حقائق متأكد منها
python3 tools/factlog.py check --fact "..." --source URL  # الحقيقة اتستخدمت قبل كده؟
python3 tools/factlog.py add --fact "..." --source URL    # سجّلها بعد ما صاحب القناة يقبلها
python3 tools/hookscore.py hooks.txt                # ترتيب الهوكات
python3 tools/hookscore.py --hook "هوك واحد"
python3 tools/title.py --title "..." --thumb "..."
python3 tools/storyboard.py script.md --wpm 125     # سكريبت ← ستوري بورد
python3 tools/shorts.py transcript.srt               # الشورتس اللي جوه فيديو طويل
python3 tools/scriptcheck.py script.md --target 420  # السكريبت جاهز يتقرا بصوت عالي؟
python3 tools/seo.py description.txt --title "..."  # الوصف والوسوم على حدود يوتيوب
python3 tools/claims.py script.md                   # استخراج الادعاءات اللي تتفحص
python3 tools/social.py post.txt --platform x       # طول البوست والثريد
python3 tools/deadair.py transcript.srt --floor 0.45
python3 tools/chapters.py transcript.srt --target 8
python3 tools/retention.py retention.csv --transcript transcript.srt
python3 tools/swipe.py collected.json --min 2.0
python3 tools/verify.py                             # التحقق من SHA256SUMS
```

كل الأوامر بتتشاف من **جذر الحزمة** (المجلد اللي فيه الملف ده). مفيش مسار مطلق ولا `~`.

الأدوات بتفهم العربي: بتشيل التشكيل، بتوحّد الهمزات (أ إ آ ← ا) والياء (ى ← ي) والتاء المربوطة
(ة ← ه)، بتقرأ الأرقام العربية (٠١٢٣)، وبتعرف كلمات الحشو المصرية.

---

## ٥. إزاي تستخدمها مع وكيلك

- **Claude Code:** بيقرأ `CLAUDE.md` تلقائيًا، والملف ده بيحوّله على `AGENTS.md`.
- **Codex / Cursor / Jules / غيرهم:** بيقروا `AGENTS.md` من جذر المشروع.
- **Gemini CLI:** بيقرأ `GEMINI.md`، والملف ده بيحوّل على `AGENTS.md`.
- **أي واجهة شات عادية:** الزق محتوى `AGENTS.md` + ملف المهارة اللي عايزها في أول الرسالة، وقول
  للوكيل يشتغل على `profile/voice.md`. هتخسر السكربتات، والباقي شغال.

---

## ٦. الشكل اللي بيرجع للصاحب

كل مخرج بيتسلّم كبلوك جاهز للنسخ، وفوقه سطر واحد بيقول استخدمت أنهي فورمة/أداة وليه، وتحته سؤال
«ننزله ولا نعدل؟». مفيش مخرج من غير السؤال ده.

---

## ٧. الفريق — `agents/` (٨ وكلاء)

الحزمة دي بتشتغل بمهارة واحدة في المرة. لو عايز شغل متسلسل بحكم مكتوب على كل خطوة، فيه فريق جاهز:
`agents/TEAM.md` هو العقد (ترتيب المراحل، بطاقة التسليم، قاعدة الرجوع، الذاكرة)، و٨ ملفات أدوار
جانبه: `manager`، `researcher`، `verifier`، `hook-writer`، `script-writer`، `storyboard-director`،
`quality-reviewer`، `publisher`.

- **اقرأه قبل أي مهمة كاملة.** `agents/TEAM.md` الأول، وبعده `agents/memory.md` (عشان مفيش تكرار).
- **كل وكيل بياخد ملفه + `profile/voice.md` + `agents/memory.md` + بطاقة التسليم بتاعته.**
- **مفيش مخرج من غير بطاقة تسليم**، ومفيش قبول من غير `PASS` مكتوب.
- **القواعد الثمانية فوق بتتطبق على كل وكيل**، ومفيش وكيل بيقبل شغل نفسه.
- **مفيش نشر** — الفريق بيجهّز، وصاحب القناة بينشر.

## English (same rules, short)

A plain-Markdown YouTube skills pack for Arabic-speaking creators, any niche. Any AI agent can run
it: read `AGENTS.md`, run the setup skill once to fill `profile/voice.md`, then the one
`skills/yt-*/SKILL.md` you need. Eighteen stdlib-only Python tools live in `tools/`; run them from the
pack root. Nothing here publishes, nothing calls the network, nothing invents a number. Every
writing skill reads `profile/voice.md` first and fact-checks numbers before delivery. Default output
language is Arabic; English when asked. Every run ends with: **Ship it, or change it?**
