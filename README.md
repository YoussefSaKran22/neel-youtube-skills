# نيل — حزمة مهارات يوتيوب بالعربي

الإصدار ٢٫٣ — ٥ ديسمبر ٢٠٢٦

ملفات نصية بتخلي أي وكيل ذكاء اصطناعي يشتغل معاك على قناتك: أفكار، هوكات، سكريبت، ستوري بورد،
عنوان وصورة مصغرة، شورتس، بوست وثريد، وصف ووسوم، ردود على الكومنتات، خطة، وتدقيق للقناة.

الحزمة دي عربية ومعدّلة من مشروع مفتوح المصدر اسمه
[youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) (MIT — Jake Schincariol).
الأصل واللي اتغير مكتوب في `NOTICE.md` بالتفصيل.

مش متظبطة على قناة حد. أول ما تفتحها، بتسألك ٧ أسئلة بسيطة، وبتكتب ملف أسلوبك إنت.

**بتكتب، ومبتنشرش.** كل مخرج بينتهي ببلوك جاهز للنسخ وسؤال: ننزله ولا نعدل؟

**فيه كمان فريق.** ٨ وكلاء بملفاتهم في `agents/`: مدير، صائد حقائق، مدقق، كاتب هوك، كاتب سكريبت،
مخرج ستوري بورد، مراجع جودة، خبير نشر — بينهم بطاقة تسليم مكتوبة، وذاكرة مشتركة، وقاعدة رجوع لما
الشغل يبقى ضعيف. التفاصيل في قسم «الفريق» تحت.

---

## لو مش بتعرف برمجة، اقرأ الجزء ده بس

محتاج حاجتين:

1. **وكيل ذكاء اصطناعي.** Claude، ChatGPT، Gemini، Cursor، أو أي وكيل بيقرأ ملفات.
2. **بايثون ٣.٨ أو أحدث** — بس لو عايز تشغّل الأدوات. الحزمة كلها شغالة من غيرها، بس الأدوات
   بتوفر وقت.

مفيش `pip install`. مفيش مفتاح API. مفيش تسجيل دخول. مفيش حساب يوتيوب.

**لو على ويندوز:** نزّل بايثون من [python.org](https://www.python.org/downloads/) وعلّم على
«Add Python to PATH» وإنت بتسطّبه. وبعدها الأوامر بتتكتب بـ`python` بدل `python3`:

```powershell
python tools\setup.py
```

وعشان تفتح الطرفية جوه فولدر الحزمة من غير أي أوامر: افتح الفولدر، اكتب `powershell` في شريط
العنوان فوق، واضغط Enter.

### البداية في ٤ خطوات

**١. نزّل الحزمة وفكّها** في فولدر على جهازك. اسم الفولدر مش مهم.

من صفحة المستودع على GitHub: الزرار الأخضر **Code** ← **Download ZIP**، وبعدها فك الضغط. (أو
`git clone` لو إنت عارفها.)

**٢. الإعداد — ٧ أسئلة.** قول لوكيلك:

> اقرأ `skills/yt-setup/SKILL.md` وشغّل الإعداد.

هيسألك سبع أسئلة: اسم القناة، القناة عن إيه، مين المشاهد، بتتكلم إزاي، كلمات مش بتقولها، الجمل اللي
بتتكرر عندك، وشكل الفيديوهات — وسؤالين اختياريين عن وقتك وحاجة زيادة. إجاباتك بتتكتب في
`profile/voice.md`، وده الملف اللي كل مهارة بتقراه الأول.

أو لو بتحب تعملها بإيدك:

```bash
python3 tools/setup.py
```

**٣. أول فيديو.** قول لوكيلك:

> اقرأ `AGENTS.md`، وبعدين `skills/yt-script/SKILL.md`، وعايز سكريبت عن …

**٤. عدّل اللي يعجبك.** كل حاجة ملف نصي. افتحه بأي محرر وغيّره. مفيش كود مخفي.

---

## الشكل

```
neel-youtube-skills/
├── AGENTS.md                 نقطة الدخول — أي وكيل يقرأ ده الأول
├── CLAUDE.md  GEMINI.md      إشارة لـ AGENTS.md (ملفات توجيه بس)
├── README.md                 الملف ده
├── NOTICE.md                 الأصل، الترخيص، اللي اتغير
├── LICENSE                   MIT — إشعار حقوق الأصل محفوظ زي ما هو
├── SHA256SUMS                بصمة كل ملف (اقرأ «التحقق» تحت)
├── profile/
│   ├── voice.md              صوت قناتك — بيتكتب في الإعداد
│   ├── voice.template.md     القالب اللي الإعداد بيستخدمه
│   └── voice.example.md      مثال مليان، عشان تشوف الشكل
├── agents/                   الفريق: ٨ وكلاء + TEAM.md + memory.md + work/
├── skills/                   ١٨ مهارة، كل واحدة SKILL.md
├── tools/                    ١٨ سكربت + hooks.json + wowfacts.json + ytcommon.py
└── samples/                  أمثلة عربية + سجل الاختبارات
```

---

## الفريق — ٨ وكلاء على نفس الحزمة

مهارة واحدة بتعمل حاجة واحدة. الفريق بيشغّل المهارات ورا بعض بنظام: كل وكيل بياخد شغل اللي قبله
ببطاقة مكتوبة، وبيسلّمه ببطاقة، واللي بعده بيقبله أو يرفضه بأسباب مرقّمة. المكسب مش «وكلاء أكتر» —
المكسب إن الغلط بيتقفل قبل ما يوصلك، مش بعد ما تنشر.

| الملف | الدور | بيعمل إيه |
| --- | --- | --- |
| `agents/TEAM.md` | العقد | ترتيب المراحل، شكل بطاقة التسليم، قاعدة الرجوع، الذاكرة، ملف المهمة |
| `agents/manager.md` | المدير | يستقبل طلبك، يتأكد إن الصوت متظبط والموضوع جديد، يكتب البريف، يوزّع، ويقفل |
| `agents/researcher.md` | صائد الحقائق | حقيقة جديدة كل مرة، بمصدر اتفتح، ومن غير تكرار |
| `agents/verifier.md` | المدقق | بوابة المصادر: كل رقم وراه مصدر يطابقه، وإلا يرجع |
| `agents/hook-writer.md` | كاتب الهوك | ٥ هوكات من ٢١ فورمة، متقيّمين، واتنين مختارين |
| `agents/script-writer.md` | كاتب السكريبت | سكريبت بصوت القناة، بعلامات إيقاع، من غير حقيقة جديدة |
| `agents/storyboard-director.md` | مخرج الستوري بورد | لقطة لكل بيت: صورة، موشن، نص على الشاشة، أصل، توقيت |
| `agents/quality-reviewer.md` | مراجع الجودة | ٦ محاور بدرجات، ويرجّع الشغل لوكيل واحد بالاسم |
| `agents/publisher.md` | خبير النشر | عنوان، صورة مصغرة، وصف، وسوم، هاشتاجات، شابترز |
| `agents/memory.md` | الذاكرة | حقائق اتستخدمت، هوكات اشتغلت، مواضيع اتعملت، زوايا اترفضت |
| `agents/work/TEMPLATE.md` | ملف المهمة | انسخه لكل فيديو، وكل مرحلة بتكتب مخرجها فيه |

### تشغيله في ٥ خطوات (لغير المبرمجين)

1. نزّل الحزمة وفكّها، زي ما فوق.
2. اتأكد إن صوت القناة متظبط: `python3 tools/setup.py --check` (لازم يقول «جاهز»).
3. افتح وكيلك، والزق في أول رسالة: `AGENTS.md` + `agents/TEAM.md` + `agents/memory.md` +
   الملفات الثمانية اللي في `agents/` + `profile/voice.md`.
   (لو وكيلك بيقرا الفولدر بنفسه، قوله: «اقرا `AGENTS.md` و`agents/TEAM.md` وامشي عليهم».)
4. اكتب طلبك عادي: «اعمل فيديو عن …» أو «شورت عن …».
5. اقرا اللي رجع. آخر سطر دايمًا: **ننزله ولا نعدل؟**

### لو عندك أكتر من وكيل

كل وكيل بياخد ملفه + `profile/voice.md` + `agents/memory.md` + بطاقة التسليم بتاعته، مش محتاج
أكتر. اللي يتوازى: خبير النشر مع مخرج الستوري بورد بعد ما السكريبت يتقفل. اللي مينفعش يتوازى:
كاتب الهوك مش بيبدأ قبل ما الحقائق تعدّي المدقق.

### الفريق مش بيعمل إيه

مش بيصوّر، مش بيمنتج، ومش بينشر. بيكتب، وبيدقّق، وبيسلّم، وسؤال النشر ليك.

## لازم الوكيل يقدر يتصفح النت

الفريق مبني على إن الباحث والمدقق **يفتحوا المصدر فعلًا** ويقروا منه الرقم ومكانه (جدول/شكل/صفحة).
ده معناه إن الوكيل اللي بتشغّل بيه الفريق لازم يقدر يفتح روابط.

- **بيتصفح (غالبًا، لو ميزة البحث أو الإنترنت مفعّلة عندك):** وكلاء الذكاء الاصطناعي اللي معاهم بحث
  ويب أو أداة فتح صفحات، زي Claude و ChatGPT و Gemini و Perplexity، ووكلاء البرمجة اللي بيشتغلوا
  بإنترنت (Claude Code و Codex و Cursor)، وInstinct. اتأكد إن الميزة شغالة في إعدادك.
- **مبيتصفحش:** نموذج بيشتغل على جهازك من غير نت، أو شات بحث الويب فيه مقفول، أو وكيل بيشتغل
  في صندوق من غير إنترنت.

أول حاجة المدير بيعملها في كل مهمة إنه **يفتح رابط حقيقي** عشان يتأكد. لو مقدرش، الفريق بيشتغل في
**وضع من غير تصفح**: الباحث **مبيألفش** حقيقة ولا رقم ولا رابط. بيطلب منك الرابط أو النص، أو بيسلّم
الحقيقة بعلامة `NEEDS_SOURCE`، وهي مبتدخلش السكريبت. يعني الوضع ده بيوقف، مش بيخمّن.

## المهارات الـ ١٨

| الملف | بيعمل إيه | تقوله إيه |
| --- | --- | --- |
| `yt-setup` | ٧ أسئلة ← ملف أسلوبك | «ظبّط الحزمة» |
| `yt-ideas` | ١٠ أفكار فيديو/شورت، منها «حقائق صادمة»، وبنك ٣٠ حقيقة متأكد منها | «عايز أفكار» |
| `yt-factfinder` | حقيقة جديدة كل مرة من مصدر موثوق، من غير تكرار، وبتتسجل (لوكيل بيدوّر على النت) | «هات حقيقة جديدة» |
| `yt-hooks` | ٥ هوكات من ٢١ فورمة، بقوالب عربية | «عايز هوك» |
| `yt-script` | سكريبت كامل بعلامات الإيقاع | «اكتبلي سكريبت» |
| `yt-storyboard` | سكريبت ← ستوري بورد: لقطة، موشن، نص على الشاشة | «اعملي ستوري بورد» |
| `yt-package` | العنوان والصورة المصغرة كوحدة واحدة | «عايز عنوان وصورة» |
| `yt-edit` | ترانسكريبت ← قائمة قطع: سكتة، حشو، إعادة | «نظّف الفيديو» |
| `yt-chapters` | شابترز متأكدة من قواعد يوتيوب | «عايز شابترز» |
| `yt-shorts` | الشورتس المستخبية جوه الفيديو الطويل | «قطّع الفيديو شورتس» |
| `yt-remix` | فيديو ← شورتس + بوست + ثريد | «حوّله بوست وثريد» |
| `yt-factcheck` | كل رقم وادعاء في السكريبت، ومصدره | «افحص المعلومات» |
| `yt-retention` | تصدير الاحتفاظ: الناس سابت فين | «ليه الناس بتسيب» |
| `yt-seo` | الوصف والوسوم والاستعلامات | «اكتب الوصف» |
| `yt-comment` | ترتيب الكومنتات وردود بصوتك | «رد على الكومنتات» |
| `yt-plan` | خطة أسبوع على قد وقتك | «خطة الأسبوع» |
| `yt-viral` | إيه الشغال في مجالك | «إيه الشغال دلوقتي» |
| `yt-audit` | تدقيق القناة، بينتهي بإصلاح واحد | «دقّق قناتي» |

كل مهارة ملف واحد. افتحه واقرأه لو عايز تعرف بالظبط هي هتعمل إيه.

---

## الأدوات الـ ١٨

كلها بايثون قياسي، من غير أي مكتبة خارجية، من غير اتصال بالنت، من غير `eval` ولا `exec`، ومن غير
أي تشفير أو ضغط للكود. تقدر تقراها سطر سطر.

```bash
python3 tools/doctor.py                              # الحزمة سليمة ولا فيها مشكلة
python3 tools/setup.py                               # الإعداد
python3 tools/setup.py --check                       # ملف الأسلوب كامل ولا ناقص
python3 tools/hookgen.py --topic "النوم" --fact "المخ بيغسل نفسه وأنت نايم"
python3 tools/wowfacts.py --n 5                        # أفكار شورتس من بنك حقائق متأكد منها
python3 tools/factlog.py check --fact "..." --source URL  # الحقيقة اتستخدمت قبل كده؟ (add بعد القبول)
python3 tools/hookscore.py hooks.txt                 # ٥ خصائص لكل هوك + حكم
python3 tools/title.py --title "..." --thumb "..."   # فحص العنوان والصورة مع بعض
python3 tools/storyboard.py script.md                # سكريبت ← ستوري بورد
python3 tools/shorts.py transcript.srt               # مرشحين الشورتس بتوقيتاتهم
python3 tools/scriptcheck.py script.md               # السكريبت جاهز يتقرا بصوت عالي؟
python3 tools/seo.py --title "..." --script script.md # مسودة وصف + فحص الحدود
python3 tools/claims.py script.md                    # الادعاءات اللي محتاجة مصدر
python3 tools/social.py post.txt --platform x        # طول البوست/الثريد
python3 tools/deadair.py transcript.srt              # قائمة قطع
python3 tools/chapters.py transcript.srt --target 8  # شابترز متأكدة
python3 tools/retention.py retention.csv --duration 600
python3 tools/swipe.py collected.json --min 2.0      # مضاعفات فوق متوسط القناة
```

`--json` شغال في كل الأدوات ماعدا `verify.py`، لو عايز مخرج للماكينة. في `setup.py` بيشتغل مع
`--check` أو `--answers`، والوضع التفاعلي لوحده مش بيطلع مخرج للماكينة.

### العربي جوه الأدوات

- بتشيل التشكيل والتطويل قبل المقارنة.
- بتوحّد الهمزات (أ إ آ ٱ ← ا) والياء (ى ← ي) والتاء المربوطة (ة ← ه)، فـ«حقيقة» و«حقيقه» و«الحقيقه» كلمة واحدة.
- بتقرأ الأرقام العربية-الهندية (٠١٢٣٤٥٦٧٨٩) و«٪» زي الأرقام اللاتينية.
- كلمات الحشو المصرية معروفة: امم، اه، يعني، طيب، خلاص، بصراحة، كده، تمام، أوكيه، يلا.
- ٢١ فورمة الهوك: كل واحدة ليها أنماط عربية في `tools/hooks.json` جانب الأنماط الإنجليزية.

---

## التحقق من الملفات

مفيش ملفات تنفيذية في الحزمة، ومفيش حاجة بتتنفّذ من النت، فمفيش حاجة تستاهل «توقيع رقمي» بالمعنى
التقني (ده شهادة مدفوعة، وبتنفعش غير مع ملفات `.exe` التنفيذية).

البديل الصادق: `SHA256SUMS` فيه بصمة SHA-256 لكل ملف، و`tools/verify.py` بيتأكد إن ولا بايت اتغير.

```bash
python3 tools/verify.py
```

بيطبع `OK` لكل ملف، وفي الآخر بصمة ملف `SHA256SUMS` نفسه — دي اللي تقارنها لو حد بعتلك نسخة تانية.

**اللي ده مش بيعمله:** مش بيثبت مين اللي كتب الملفات، وبيعتمد على إنك جبت الحزمة من مصدر إنت واثق
فيه. أي حد يقدر يعدّل ملف ويعيد توليد `SHA256SUMS`. الفرق إن التعديل مش بيعدي بالسكوت لو إنت بصّيت
على البصمة.

---

## حدود لازم تعرفها

- **`hookscore` تقييم بقواعد، مش تنبؤ.** الأصل اتظبط على ٧٤ هوك إنجليزي، وساب نفسه صريح: بيفرّق
  بين الهوك الوحش والهوك الحقيقي كويس، وبيفرّق بين هيتات صانع واحد وميساته بالعافية. النسخة
  العربية زوّدت قواعد للعامية المصرية، **بسها مش متظبطة على بيانات عربية**، فخدها كإشارة تراجع
  بيها، مش كحكم. النتيجة الواطية سبب تبص تاني، والعالية مش وعد.
- **تصنيف الفورمة حكم على الكلمات**، مش سبب إن الفيديو نجح.
- **الوسوم إشارة ضعيفة** ويوتيوب نفسه قال كده. الحزمة بتقولك كده بدل ما تبيعلك مولّد وسوم.
- **`swipe.py` بيقرأ، مش بيسحب بيانات من حسابك.** قوائم عامة بس، ومحتاج ٤ فيديوهات على الأقل لكل
  قناة عشان المتوسط يبقى له معنى.
- **`claims.py` بيلاقي الادعاءات، مش بيتحقق منها.** التحقق شغل الوكيل معاك، والمصدر بيتكتب جنب كل
  ادعاء.
- **مفيش حاجة بتتنشر.** ولا رفع، ولا جدولة، ولا اتصال بحساب يوتيوب.

---

## الترخيص

MIT. استخدم وعدّل وانشر — بشرط تفضل شايل إشعار حقوق الأصل في `LICENSE`، وهو محفوظ زي ما هو.

---

## English

An Arabic (Egyptian colloquial + simplified MSA) and English YouTube skills pack for any
Arabic-speaking creator, any niche. Plain Markdown plus eighteen stdlib-only Python tools, so any AI
agent can run it. Start with `skills/yt-setup/SKILL.md`: seven questions write your own
`profile/voice.md`. Then ask your agent for the skill you need. It writes; you publish. Nothing
calls the network, nothing invents a number, and every run ends with "Ship it, or change it?".
MIT, with the original project's notice preserved in `LICENSE` and `NOTICE.md`.

It also ships a team: eight role prompts in `agents/` (manager, researcher, verifier, hook writer,
script writer, storyboard director, quality reviewer, publisher) with a written contract in
`agents/TEAM.md` - stage order, a handoff card every agent returns, a review verdict that sends work
back to one named agent with numbered fixes, a shared `agents/memory.md` so nothing repeats, and one
task file per video. One agent can play all eight roles in order; several agents can run the parallel
stages. Nothing in the team publishes.

### Browsing

The team needs an AI that can really open web pages: it reads the number and its location (table, figure,
page) in the primary source. Agents with web search or page fetching turned on (Claude, ChatGPT, Gemini,
Perplexity, coding agents with internet access such as Claude Code, Codex and Cursor, and Instinct) work.
An offline local model, a chat with web search off, or an agent in a sandbox without internet does not. The
manager's first step in every run is to open one real URL to prove it. If that fails the run switches to
no-browse mode: the researcher never invents a fact, number or source. It asks you for the link or the
text, or returns the fact marked NEEDS_SOURCE, which never reaches the script. It stops instead of guessing.
