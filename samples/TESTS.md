# TESTS

كل الأوامر دي اتشغّلت فعلًا على ملفات `samples/`، والمكتوب هنا هو المخرج الحقيقي زي ما طلع.
بايثون ٣، من غير أي مكتبة خارجية. الأرقام والأسماء في الأمثلة متألّفة — أمثلة على الشكل، مش
بيانات قناة حد.

## الإعداد: الملف ناقص قبل ما يتظبط

```bash
python3 tools/setup.py --check
```

exit code 1 معناه الملف لسه ناقص — وده صح في نسخة الحزمة اللي بتتسلّم.

```

  profile/voice.md
    لسه ناقص: 1 حقل لسه { }، 8 حقل لسه TODO
    شغّل: python3 tools/setup.py   (أو عدّل الملف بإيدك)
```

## الإعداد: سبع إجابات ← ملف صوت القناة

```bash
python3 tools/setup.py --answers samples/sample_answers.txt --out /tmp/voice_demo.md
```

إجابات `samples/sample_answers.txt` بتكتب ملف كامل في مكان تاني، عشان `profile/voice.md` بتاع صاحب القناة ما يتلمسش.

```

  اكتبت /tmp/voice_demo.md
  7 من 7 سؤال اتجاوبوا.
  الخطوة اللي بعدها: python3 tools/setup.py --check
  وبعدها: python3 tools/hookgen.py --topic "..." --fact "..."
```

لو شغّلته تاني والملف مليان، بيرفض وما بيكتبش حاجة، وبيرجع exit 1:

```

  /tmp/voice_demo.md مليان أصلًا. لو عايز تكتبه من الأول: --force
```

## الإعداد: الملف بعد ما يتملا

```bash
python3 tools/setup.py --check --out /tmp/voice_demo.md
```

exit code 0 معناه جاهز.

```

  /tmp/voice_demo.md
    جاهز. صوت القناة متظبط، وكل المهارات هتشتغل بيه.
```

## هوكات من القوالب

```bash
python3 tools/hookgen.py --topic "الطماطم" --fact "الطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة" --limit 6
```

الحقيقة دي مفيهاش رقم، فالقالب اللي بيحتاج رقم بيتخطى بدل ما يطلع جملة عن «الرقم» ومفيش رقم.

```

  هوكات عن «الطماطم» — 6 من 37 قالب
  ------------------------------------------------------------

   1. [السؤال]
      ليه الطماطم؟ الطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة. والإجابة مش اللي متوقعة.

   2. [العكس]
      كل اللي قالوه لك عن الطماطم ناقص، والطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة.

   3. [الكشف]
      هوريك حاجة عن الطماطم في أول ٢٠ ثانية: الطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة.

   4. [الساعة]
      في ٤٥ ثانية هتفهم الطماطم، والطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة.

   5. [الغلطة]
      لو لسه فاكر إن الطماطم كده، خد بالك: الطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة.

   6. [الأقوى]
      أغرب حاجة في الطماطم مش اللي في الصورة: الطماطم كانت بتتزرع زينة لأن الناس كانت فاكرة إنها سامة.
  2 قالب محتاج رقم في الحقيقة، واتخطى (مفيش رقم في اللي كتبته).

  دي خام، مش هوكات جاهزة. اقراها بصوت عالي، سيب اتنين، وأعد كتابتهم بكلامك.
  أي رقم في الحقيقة دي لازم يبقى معاه مصدر — شغّل tools/claims.py على السكريبت بعد كده.
```

## تقييم الهوكات

```bash
python3 tools/hookscore.py samples/sample_hooks.txt
```

```

  ٩٧٪ من الناس بتسيب الفيديو قبل الدقيقة ٣٠، والـ٣٪ الباقيين بيعملوا حاجة واحدة
  ------------------------------------------------------------------------
    SPECIFICITY  التحديد    95  ###################
    ADDRESS      المخاطبة   26  #####
    STAKES       الخسارة    36  #######
    CURIOSITY    الفضول     24  ####
    BREVITY      الاختصار  100  ####################
    VERDICT      الحكم      43  WEAK / ضعيف
    formula      الإحصائية / The Statistic  (1 pattern matched)
    weakest      CURIOSITY - اشيل النص اللي بيجاوب السؤال بنفسه / cut the half that answers itself

  هل عمرك فكرت إن الطماطم كانت بتتاكل زي التفاحة؟
  -----------------------------------------------
    SPECIFICITY  التحديد    34  ######
    ADDRESS      المخاطبة   26  #####
    STAKES       الخسارة    48  #########
    CURIOSITY    الفضول     59  ###########
    BREVITY      الاختصار  100  ####################
    VERDICT      الحكم      42  WEAK / ضعيف
    formula      السؤال / The Question  (2 patterns matched)
    weakest      ADDRESS - قول «انت» في أول ست كلمات / say "you" in the first six words

  في ٤٥ ثانية هتفهم ليه الطماطم كانت بتخوّف الناس
  -----------------------------------------------
    SPECIFICITY  التحديد    56  ###########
    ADDRESS      المخاطبة   26  #####
    STAKES       الخسارة    36  #######
    CURIOSITY    الفضول     41  ########
    BREVITY      الاختصار  100  ####################
    VERDICT      الحكم      41  WEAK / ضعيف
    formula      الساعة / The Clock  (1 pattern matched)
    weakest      ADDRESS - قول «انت» في أول ست كلمات / say "you" in the first six words

  محدش بيتكلم عن الحاجة دي، مع إنها في كل مطبخ، ومكتوبة في كتب من سنة ١٩٠٧
  ------------------------------------------------------------------------
    SPECIFICITY  التحديد    56  ###########
    ADDRESS      المخاطبة   26  #####
    STAKES       الخسارة    36  #######
    CURIOSITY    الفضول     41  ########
    BREVITY      الاختصار  100  ####################
    VERDICT      الحكم      41  WEAK / ضعيف
    formula      العكس / Contrarian Flip  (1 pattern matched)
    weakest      ADDRESS - قول «انت» في أول ست كلمات / say "you" in the first six words

  الطماطم مش خضار، وده مش كلام فاضي خالص
  --------------------------------------
    SPECIFICITY  التحديد    34  ######
    ADDRESS      المخاطبة   26  #####
    STAKES       الخسارة    22  ####
    CURIOSITY    الفضول     24  ####
    BREVITY      الاختصار  100  ####################
    VERDICT      الحكم      34  WEAK / ضعيف
    formula      Unclassified / غير مصنّف  (no formula matched - that is usually a summary, not a hook)
    weakest      STAKES - قول هيخسر إيه لو فضل زي ما هو / name what it costs them to keep doing it this way

  winner / الأفضل: ٩٧٪ من الناس بتسيب الفيديو قبل الدقيقة ٣٠، والـ٣٪ الباقيين بيعملوا حاجة واحدة  (43, WEAK)
```

## العنوان والصورة المصغرة

```bash
python3 tools/title.py samples/sample_titles.txt
```

```

  "٤٠ كيلو طماطم في السنة لكل مصري، وده اللي بيحصل"
  47 chars   score 94/100   [ar]
    x  mobile       a mobile feed shows about "٤٠ كيلو طماطم في السنة لكل مصري، وده..." - check the subject survives
    ok              47 characters, inside the 60-character desktop cut
    ok              carries a concrete figure (40)

  "ليه الطماطم كانت زينة في الجنينة مش أكل؟"
  40 chars   score 94/100   [ar]
    x  no-number    no number, date or name - the most reliable single fix
    ok              40 characters, inside the 60-character desktop cut
    ok              open question in the title

  "أغرب حاجة في مطبخك، ومحدش بيسأل عنها"
  36 chars   score 90/100   [ar]
    x  no-number    no number, date or name - the most reliable single fix
    ok              36 characters, inside the 60-character desktop cut

  "الطماطم كانت سامة في أوروبا؟ الحكاية أطول من كده"
  48 chars   score 76/100   [ar]
    x  mobile       a mobile feed shows about "الطماطم كانت سامة في أوروبا؟ الحكاية..." - check the subject survives
    x  no-number    no number, date or name - the most reliable single fix
    ok              48 characters, inside the 60-character desktop cut

  "الحكاية اللي محدش قالهالك عن صلصة المكرونة"
  42 chars   score 76/100   [ar]
    x  mobile       a mobile feed shows about "الحكاية اللي محدش قالهالك عن صلصة..." - check the subject survives
    x  no-number    no number, date or name - the most reliable single fix
    ok              42 characters, inside the 60-character desktop cut
```

## الستوري بورد

```bash
python3 tools/storyboard.py samples/sample_script.md --target 180
```

```

  samples/sample_script.md   9 مقطع   تقدير 1:19   على 125 كلمة/دقيقة
  التوقيت تقدير من عدد الكلمات، مش من التسجيل. صحّحه بعد التصوير.

   1. 0:00 → 0:06  (6.7 ثانية، 14 كلمة)
      كلام: إنت عارف إن الطماطم كانت بتتاكل زي التفاحة؟ في ناس كانت فاكرة إنها سامة.
      على الشاشة: صورة طماطم مقطوعة نصين على ترابيزة خشب
      لقطة مقترحة: لقطة تعريف (wide)   |   حركة: حركة مطلوبة: العنصر الأساسي بيدخل أو بيتحرك
      كابشن: كابشن تحت، بعيد عن نص الشرح
   2. 0:06 → 0:12  (6.2 ثانية، 13 كلمة)
      كلام: الحكاية بدأت في أمريكا الجنوبية، وبالظبط في جبال الأنديز، من حوالي ٧٠٠ سنة.
      على الشاشة: خريطة بتتحرك من أمريكا الجنوبية لأوروبا
      لقطة مقترحة: نص على الشاشة + لقطة تعريف   |   حركة: زووم أو بان بطيء
      كابشن: كابشن تحت، بعيد عن نص الشرح
   3. 0:12 → 0:19  (6.7 ثانية، 14 كلمة)
      كلام: الأوروبيين أول ما شافوها سموها «تفاحة الحب»، وكانوا بيستخدموها زينة في الحدائق، مش أكل.
      على الشاشة: رسمة نباتية قديمة للطماطم، موشن جرافيك بيحوّلها لطبق مكرونة
      لقطة مقترحة: موشن جرافيك   |   حركة: زووم أو بان بطيء
      كابشن: كابشن تحت، بعيد عن نص الشرح
   4. 0:19 → 0:27  (7.7 ثانية، 16 كلمة)
      كلام: وفي القرن التاسع عشر، ناس في نابولي لقوا إنها بتحلي الصلصة، وده اللي غيّر كل حاجة.
      على الشاشة: صور أرشيف لمطبخ نابولي
      لقطة مقترحة: موشن جرافيك   |   حركة: حركة مطلوبة: العنصر الأساسي بيدخل أو بيتحرك
      كابشن: كابشن تحت، بعيد عن نص الشرح
   5. 0:27 → 0:34  (6.7 ثانية، 14 كلمة)
      كلام: وفي مصر، الطماطم دخلت مع الحملة الفرنسية، وبقت بعد كده أساس المطبخ المصري كله.
      على الشاشة: لقطة تعريف لمطبخ مصري
      لقطة مقترحة: شاشة/رسم بياني   |   حركة: زووم أو بان بطيء
      كابشن: كابشن تحت، بعيد عن نص الشرح
   6. 0:34 → 0:40  (6.7 ثانية، 14 كلمة)
      كلام: دراسة من ٢٠١٩ قالت إن المصريين بياكلوا حوالي ٤٠ كيلو طماطم للفرد في السنة.
      على الشاشة: نص على الشاشة: «٤٠ كيلو في السنة»
      لقطة مقترحة: نص على الشاشة + لقطة تعريف   |   حركة: زووم أو بان بطيء
      كابشن: كابشن تحت، بعيد عن نص الشرح
   7. 0:40 → 1:04  (24 ثانية، 50 كلمة)
      كلام: وفي نفس الفترة، الصلصة اللي بنسميها النهارده «ساس» كانت في الأصل حاجة تانية خالص: ناس في ن…
      على الشاشة: موشن جرافيك: خريطة نابولي ← باريس ← القاهرة
      لقطة مقترحة: موشن جرافيك   |   حركة: حركة مطلوبة: العنصر الأساسي بيدخل أو بيتحرك
      كابشن: كابشن تحت، بعيد عن نص الشرح
   8. 1:04 → 1:11  (6.7 ثانية، 14 كلمة)
      كلام: وده مش رقم صغير لو افتكرت إن الطماطم كانت زمان حاجة الناس بتخاف منها.
      على الشاشة: موشن جرافيك: الطماطم بتتحول من تحذير لطبق
      لقطة مقترحة: موشن جرافيك   |   حركة: زووم أو بان بطيء
      كابشن: كابشن تحت، بعيد عن نص الشرح
   9. 1:11 → 1:19  (7.7 ثانية، 16 كلمة)
      كلام: الحكاية مش عن الطماطم، الحكاية عن إن كل حاجة بنخاف منها غالبًا بنفهمها غلط في الأول.
      على الشاشة: لقطة ختامية، طبق مكرونة
      لقطة مقترحة: موشن جرافيك   |   حركة: زووم أو بان بطيء
      كابشن: كابشن تحت، بعيد عن نص الشرح

  قايمة الأصول اللي تتجمع قبل المونتاج
    - صورة طماطم مقطوعة نصين على ترابيزة خشب
    - خريطة بتتحرك من أمريكا الجنوبية لأوروبا
    - رسمة نباتية قديمة للطماطم، موشن جرافيك بيحوّلها لطبق مكرونة
    - صور أرشيف لمطبخ نابولي
    - لقطة تعريف لمطبخ مصري
    - نص على الشاشة: «٤٠ كيلو في السنة»
    - موشن جرافيك: خريطة نابولي ← باريس ← القاهرة
    - موشن جرافيك: الطماطم بتتحول من تحذير لطبق
    - لقطة ختامية، طبق مكرونة

  1 ملاحظة
    ! مقطع 7: 50 كلمة على لقطة واحدة — قسّمه أو غيّر الكادر في النص.
```

## الشورتس جوه فيديو طويل

```bash
python3 tools/shorts.py samples/sample_transcript.srt
```

المقطع لازم يفتح على فكرة كاملة، وفيه تحويلة، وبينتهي بجملة — مش على «أشوفك في الحلقة الجاية».
الملف ده قصير (١:٤٩) فطلع تلات مرشحين؛ في فيديو عادي بيطلع خمسة.

```

  samples/sample_transcript.srt   20 مقطع   المدة 1:49   89 مرشح بين 20 و 55 ثانية
  SHORTS CANDIDATES / مرشحين الشورتس — أفضل 3

  1. 0:00 → 0:23  (23 ثانية، 59 كلمة)   سكور 57
     أول سطر: إنت عارف إن الطماطم كانت بتتاكل زي التفاحة؟ في ناس كانت فاكرة إنها سامة
     آخر سطر: الحكاية بدأت في أمريكا الجنوبية، وبالظبط في جبال الأنديز، من حوالي سبعمية سنة
     فيه: بيفتح على فكرة كاملة / opens clean + بينتهي بجملة / ends on a line

  2. 0:38 → 1:06  (28 ثانية، 57 كلمة)   سكور 55
     أول سطر: وفي القرن التسعتاشر، ناس في نابولي لقوا إنها بتحلي الصلصة، وده اللي غيّر كل حاجة
     آخر سطر: ناس في نابولي كانوا بيطبخوا الطماطم مع زيت وثوم وبصل، وسموها صلصة الحب
     فيه: بيفتح على فكرة كاملة / opens clean + بينتهي بجملة / ends on a line


  التوقيت من الترانسكريبت، مش من التسجيل النهائي. راجع الكادر الرأسي بإيدك:
  اللي بيتقص من إطار ١٦:٩، ونص على الشاشة متكرر، ووش مقصوص.
  واكتب أول سطر جديد لكل واحد — سطر الفيديو الطويل بيفترض سياق مش موجود.
```

## فحص السكريبت قبل التسليم

```bash
python3 tools/scriptcheck.py samples/sample_script.md --target 180
```

كل فحص بيطلع بحالة: `ok` تمام، `!` بص عليه، `x` يتصلح قبل التسليم. الملف اللي تحت سكريبت المثال،
وفيه تحذير واحد حقيقي: أطول جملة فيه ٥٠ كلمة.

```
  samples/sample_script.md   165 كلمة   ≈ 1:19 على 125 كلمة/دقيقة
  SCRIPT CHECK / فحص السكريبت

  x   الهوك / HOOK       42 WEAK / ضعيف — «إنت عارف إن الطماطم كانت بتتاكل زي التفاحة؟»
       ← STAKES: قول هيخسر إيه لو فضل زي ما هو / name what it costs them to keep doing it this way
  ok  البداية / OPENING    مفيش مقدمة قناة ولا طلب اشتراك في الأول
  ok  التحويلة / TURN       في سطر بيقول الفيديو بيعمل إيه
  !   الطول / LENGTH     165 كلمة ≈ 1:19 على 125 كلمة/دقيقة، والهدف 3:00
       ← قصير بحوالي 100 ثانية
  !   الجمل / SENTENCES  متوسط 16.5 كلمة، وأطول جملة 50 كلمة (الحد 25)
       ← اقسم أطول جملة. الجملة اللي مش بتتقال في نفس واحد بتتقص في المونتاج.
  ok  الحشو / FILLER     0 كلمة حشو (0.0 لكل ١٠٠ كلمة)
  ok  كلمات أجنبية / FOREIGN    0 كلمة لاتينية
  !   الأرقام / NUMBERS    3 رقم في السكريبت: ٢٠١٩، ٤٠، ٧٠٠
       ← شغّل tools/claims.py وحدد مصدر كل رقم قبل التسليم.
  ok  القفلة / CLOSING    «الحكاية مش عن الطماطم، الحكاية عن إن كل حاجة بنخاف منها غالبًا بنفهمها غلط في ال»
  ok  على الشاشة / SCREEN     9 ملاحظة على الشاشة

  1 حاجة تتصلح قبل التسليم، و3 بص عليهم.
  الأداة بتقرا القواعد، مش بتقرا الفكرة. الحكم النهائي لصاحب القناة.
```

`--profile profile/voice.md` بيزوّد فحص لكلمات «مش بتقولها» من ملف الصوت، و`--strict` بيخلي الأمر
يرجع exit 1 لو فيه حاجة `x`، عشان تقدر تحطه في سكربت.

## الوصف والوسوم

```bash
python3 tools/seo.py --title "ليه الطماطم كانت بتتاكل زي التفاحة؟" --script samples/sample_script.md --transcript samples/sample_transcript.srt
```

بيكتب مسودة وصف من السكريبت والترانسكريبت (أول سطر، فقرتين، الفصول، سطر هاشتاجات)، وبعدها بفحصها
على الحدود اللي يوتيوب بيوثّقها. المسودة دي تتعدل — الأداة مش بتعرف لينكات حد ولا بتخترع مصادر.

```
  مسودة وصف — عدّلها قبل ما تلزقها / Draft description, edit before pasting:

  إنت عارف إن الطماطم كانت بتتاكل زي التفاحة؟
  
  في ناس كانت فاكرة إنها سامة. الحكاية بدأت في أمريكا الجنوبية، وبالظبط في جبال الأنديز، من حوالي ٧٠٠ سنة.
  
  الفصول / Chapters
  0:00 عارف الطماطم بتتاكل
  0:11 فاكر وبالظبط حوالي
  0:32 الطماطم نابولي وثوم
  1:06 وحطوا تاني العشرين
  1:17 بياكلوا حوالي للفرد
  1:28 الطماطم زمان منها
  
  🔗 روابط / Links:
  
  #الطماطم #بتتاكل #التفاحه

  SEO CHECK / فحص الوصف — draft   360 حرف

  ok  الطول / LENGTH     360 من 5000 حرف
  ok  أول سطور / FIRST      «إنت عارف إن الطماطم كانت بتتاكل زي التفاحة؟  في ناس كانت فاكرة إنها سامة. الحكاية بدأت في »
  ok  الهاشتاجات / HASHTAGS   3 هاشتاج: #الطماطم #بتتاكل #التفاحه
  ok  الفصول / CHAPTERS   6 فصل
  ok  العنوان / TITLE      35 من 100 حرف
  ok  كلمات العنوان / KEYWORDS   كل كلمات العنوان موجودة في الوصف

  الوصف نضيف.
  الحدود دي من توثيق يوتيوب نفسه. الوسوم إشارة ضعيفة — يوتيوب بيقول كده.
  YouTube's own docs: tags play a minimal role; the title, thumbnail and description matter more.
```

وفي وضع الفحص بتديها وصف مكتوب: `python3 tools/seo.py description.txt --title "..."`.

## الادعاءات اللي تتفحص

```bash
python3 tools/claims.py samples/sample_script.md
```

```

  samples/sample_script.md   5 ادعاء محتاج مراجعة

   1. [رقم]
      الحكاية بدأت في أمريكا الجنوبية، وبالظبط في جبال الأنديز، من حوالي ٧٠٠ سنة.

   2. [اقتباس]
      الأوروبيين أول ما شافوها سموها «تفاحة الحب»، وكانوا بيستخدموها زينة في الحدائق، مش أكل.

   3. [تاريخ]
      وفي القرن التاسع عشر، ناس في نابولي لقوا إنها بتحلي الصلصة، وده اللي غيّر كل حاجة.

   4. [رقم، دراسة، تاريخ]
      دراسة من ٢٠١٩ قالت إن المصريين بياكلوا حوالي ٤٠ كيلو طماطم للفرد في السنة.

   5. [تاريخ، اقتباس]
      وفي نفس الفترة، الصلصة اللي بنسميها النهارده «ساس» كانت في الأصل حاجة تانية خالص: ناس في نابولي كانوا بيطبخوا الطماطم مع زيت وثوم وبصل، وسموها «صلصة ا…

  الحكم على كل واحد واحد من تلاتة: متأكد / محتاج مصدر / يتشال.
  اللي مالوش مصدر ومش هتقدر تجيبه: الجملة تتكتب من غير الرقم، أو تتقال بصيغة «بيقولوا».
  عايز جدول تملأه؟ زوّد --md
```

## أفكار شورتس من بنك الحقائق

```bash
python3 tools/wowfacts.py --domain history --n 2
python3 tools/wowfacts.py --list
```

```
  body       جسم الإنسان  10 حقيقة
  space      الفضاء       10 حقيقة
  history    التاريخ      10 حقيقة

  30 حقيقة في البنك كله.


  2 فكرة شورت من بنك الحقائق الصادمة
  ------------------------------------------------------------

  1. [التاريخ]
     الحقيقة:  أقدم جامعة لسه شغالة في العالم عربية: جامعة القرويين في فاس بالمغرب، أسستها امرأة اسمها فاطمة الفهرية سنة ٨٥٩ ميلادي — قبل أكسفورد بأكتر من ٢٠٠ سنة.
     بتكسر:    الناس فاكرة إن أقدم جامعات العالم أوروبية، وإن التعليم العالي بدأ في أوروبا.
     هوك خام:  أقدم جامعة في العالم لسه شغالة لحد النهارده، أسستها ست عربية قبل أكسفورد بقرنين.
     المصدر:   UNESCO و Guinness World Records — جامعة القرويين
     الفورمات: شورت

  2. [التاريخ]
     الحقيقة:  لما الهرم الأكبر اتبنى حوالي ٢٥٦٠ قبل الميلاد، كان لسه فيه ماموث عايش على جزيرة في سيبيريا — آخر ماموث مات حوالي ١٦٥٠ قبل الميلاد، يعني بعد الأهرامات.
     بتكسر:    الناس فاكرة إن الماموث من عصر الديناصورات القديم، بعيد عن أي حضارة.
     هوك خام:  الأهرامات اتبنت والماموث لسه بيجرى في الأرض — التاريخ اللي إنت فاكره مترتب غلط.
     المصدر:   أبحاث جزيرة Wrangel — انقراض الماموث الأخير (Nature)
     الفورمات: شورت

  المصدر مكتوب عشان تفتحه قبل النشر — مصدر مكتوب مش مصدر متفحص.
  الهوك خام: اقراه بصوت عالي وأعد كتابته بكلامك. وجربه على:
    python3 tools/hookscore.py --hook "..."
  وبعد ما تكتب السكريبت: python3 tools/claims.py script.md
```

مجال غلط بيطلع رسالة واضحة وexit 1، وخيار غلط بيطلع exit 2 زي باقي الأدوات.

## طول البوست

```bash
python3 tools/social.py samples/sample_post.txt --platform x
```

```

  samples/sample_post.txt   x (بوست واحد على X)   بوست واحد   الحد 280 حرف

   ok  1.   271 / 280   الطماطم كانت بتتزرع في الحدائق زينة، ومحدش كان بيجرؤ ياكلها.

  1 سليم، 0 محتاج قص
```

## طول الثريد

```bash
python3 tools/social.py samples/sample_thread.txt --platform x --thread
```

```

  samples/sample_thread.txt   x (بوست واحد على X)   4 بوست   الحد 280 حرف

   ok  1.    74 / 280   الطماطم كانت في الحدائق زينة، ومحدش كان بيجرؤ ياكلها. الحكاي
   ok  2.    82 / 280   الأوروبيين سموها «تفاحة الحب» لأنهم كانوا فاكرين إنها سامة. 
   ok  3.    76 / 280   اللي غيّر كل حاجة مطبخ نابولي في القرن التاسع عشر: حد لقى إن
   ok  4.    84 / 280   في مصر دخلت مع الحملة الفرنسية، وبقت بعدها أساس المطبخ كله. 

  4 سليم، 0 محتاج قص
```

## قائمة قطع المونتاج

```bash
python3 tools/deadair.py samples/sample_transcript.srt
```

```

  samples/sample_transcript.srt   109.00s in, 20 cues, dead-air floor 0.45s
  109.00 ثانية دخل، 20 مقطع، أرضية السكتة 0.45 ثانية

    REPEAT      0.00 ->     4.60    4.60s   restart of "انت عارف ان الطماطم كانت"
    FILLER      4.80 ->     7.00    2.20s   امم
    DEAD       28.82 ->    32.67    3.85s   4.30s gap
    FILLER     43.80 ->    48.00    4.20s   تمام
    FILLER     77.20 ->    82.00    4.80s   طيب

  5 cuts, 19.65s removed, 89.35s out (18.0% shorter)
  5 قطع، 19.65 ثانية اتشالت، الباقي 89.35 ثانية (18.0% أقصر)
```

## الشابترز

```bash
python3 tools/chapters.py samples/sample_transcript.srt
```

```

  0:00 عارف الطماطم بتتاكل
  0:11 فاكر وبالظبط حوالي
  0:32 تتاكل التسعتاشر لقوا
  0:48 الطماطم خالص وثوم
  1:06 وحطوا تاني العشرين
  1:17 بياكلوا حوالي للفرد
  1:28 الطماطم زمان منها

  7 chapters
  Retitle every line before pasting. These are the topic words, not your words.
  غيّر عنوان كل سطر قبل ما تلزق. دي كلمات الموضوع، مش كلامك.
```

## الاحتفاظ

```bash
python3 tools/retention.py samples/sample_retention.csv
```

```

  samples/sample_retention.csv   21 points   100.0% -> 38.0%

  HOOK LEAK / تسريب البداية   28.0% lost in the opening   [leaking / بيسرّب]
              under 25 is healthy for this length. Fix the first line before anything else.

  CLIFFS / المنحدرات          the moments people actually left
    - 22.0%  at      0.0
    - 15.0%  at     35.0
    -  6.0%  at      5.0
    -  2.0%  at     25.0
    -  2.0%  at     10.0

  SLIDE / الانزلاق            1.882% per unit across the middle
              a flat slide is pacing, not content. Cut the middle, do not rewrite it.
```

عمود الموضع في تصدير Studio بيتقرا في التلات أشكال اللي بيطلع بيها: نسبة من ٠ لـ١
(`Elapsed video time ratio`)، نسبة مئوية من ٠ لـ١٠٠، أو ثواني. نسبة ٠–١ وحدها من غير `--duration`
بتديك المنحدرات، لكن التوقيت بالثواني محتاج طول الفيديو.

## المضاعف فوق متوسط القناة

```bash
python3 tools/swipe.py samples/sample_collected.json
```

```

  10 videos across 2 channels, outliers at 1.5x or better
  10 فيديو على 2 قناة، الخارجين عن المألوف من 1.5x وطالع

    15.90x    620,000  vs    39,000 median   قناة المثال الأولى     ليه الطماطم كانت بتتاكل زي التفاحة؟
            السؤال / The Question
     3.32x    730,000  vs   220,000 median   قناة المثال الثانية    الوقت مش موجود؟
            السؤال / The Question

  formulas among the outliers / الفورمة في الخارجين عن المألوف
     2x  السؤال
```

## كل أداة بـ`--json`

كل أداة بتطبع JSON صالح، عشان أي حد يبني عليها من غير ما يقرا الكلام:

```bash
python3 tools/setup.py --check --out /tmp/voice_demo.md --json
python3 tools/hookgen.py --topic "الطماطم" --json
python3 tools/hookscore.py samples/sample_hooks.txt --json
python3 tools/title.py samples/sample_titles.txt --json
python3 tools/storyboard.py samples/sample_script.md --json
python3 tools/claims.py samples/sample_script.md --json
python3 tools/wowfacts.py --json
python3 tools/social.py samples/sample_post.txt --platform x --json
python3 tools/deadair.py samples/sample_transcript.srt --json
python3 tools/chapters.py samples/sample_transcript.srt --json
python3 tools/retention.py samples/sample_retention.csv --json
python3 tools/swipe.py samples/sample_collected.json --json
```

| الأمر | النتيجة |
| --- | --- |
| `python3 tools/setup.py --check --out /tmp/voice_demo.md --json` | json ok (7 مفتاح/عنصر) |
| `python3 tools/hookgen.py --topic "الطماطم" --json` | json ok (5 مفتاح/عنصر) |
| `python3 tools/hookscore.py samples/sample_hooks.txt --json` | json ok (5 مفتاح/عنصر) |
| `python3 tools/title.py samples/sample_titles.txt --json` | json ok (5 مفتاح/عنصر) |
| `python3 tools/storyboard.py samples/sample_script.md --json` | json ok (6 مفتاح/عنصر) |
| `python3 tools/shorts.py samples/sample_transcript.srt --json` | json ok (7 مفتاح/عنصر) |
| `python3 tools/scriptcheck.py samples/sample_script.md --json` | json ok (8 مفتاح/عنصر) |
| `python3 tools/seo.py samples/sample_post.txt --json` | json ok (9 مفتاح/عنصر) |
| `python3 tools/claims.py samples/sample_script.md --json` | json ok (2 مفتاح/عنصر) |
| `python3 tools/wowfacts.py --json` | json ok (3 مفتاح/عنصر) |
| `python3 tools/social.py samples/sample_post.txt --platform x --json` | json ok (5 مفتاح/عنصر) |
| `python3 tools/deadair.py samples/sample_transcript.srt --json` | json ok (5 مفتاح/عنصر) |
| `python3 tools/chapters.py samples/sample_transcript.srt --json` | json ok (2 مفتاح/عنصر) |
| `python3 tools/retention.py samples/sample_retention.csv --json` | json ok (7 مفتاح/عنصر) |
| `python3 tools/swipe.py samples/sample_collected.json --json` | json ok (2 مفتاح/عنصر) |

## الأخطاء

الأدوات بتقول إيه لما الملف غلط أو ناقص، بدل ما تطلع مخرج فاضي وتفضل ساكتة:

`python3 tools/storyboard.py /tmp/does-not-exist.md` → exit 1

```
storyboard.py - سكريبت ← ستوري بورد: لقطة، حركة، نص على الشاشة، وتوقيت. / Script to shot list.
```

`python3 tools/claims.py /tmp/does-not-exist.md` → exit 1

```
claims.py - استخرج الادعاءات اللي محتاجة مصدر من سكريبت، قبل ما تنشر. / Pull the checkable claims.
```

`python3 tools/social.py samples/sample_post.txt --platform myspace` → exit 1

```
منصة غير معروفة. شوف: python3 tools/social.py --list
```

`python3 tools/retention.py samples/sample_hooks.txt` → exit 1

```
could not read at least 8 data points from that csv
```

`python3 tools/social.py /tmp/empty.txt` → exit 1

```
الملف فاضي
```

مسار فولدر بدل ملف، أو رقم متكتب بالحروف، بيتقال في سطر بدل ما يطلع traceback.
`python3 tools/title.py samples` → exit 1

```
  مش عارف أكمّل: [Errno 21] Is a directory: 'samples'
  Could not continue: [Errno 21] Is a directory: 'samples'
  راجع المسار أو الرقم اللي كتبته. / Check the path or the number you typed.
```

نفس الرسالة مع `--duration abc` أو `--min abc` أو `--target abc`.

خيار غلط أو متكتب غلط بيتوقف بدل ما يتجاهل بهدوء. `--facts` بدل `--fact` → exit 2

```
  خيار مش معروف: --facts
  Unknown option: --facts
  الخيارات المتاحة / options: --fact --json --limit --score --topic
```

## اللي بيتأكد منه كل إصدار

- `python3 tools/verify.py` لازم يطلع `0 changed, 0 missing`، وبصمة `SHA256SUMS` تتقارن بالبصمة
  اللي في الإصدار.
- `python3 tools/setup.py --check` على `profile/voice.md` في نسخة الحزمة لازم يقول «لسه ناقص» —
  لو قال جاهز، يبقى فيه صوت قناة حد جوه الحزمة، وده غلط.
- مفيش اسم قناة حقيقية ولا رابط حساب ولا رقم أداء في أي ملف: الأمثلة كلها متألّفة ومكتوب إنها أمثلة.

## فحص الحزمة (doctor)

`python3 tools/doctor.py` على نسخة الحزمة الأصلية: exit 0، وسطر «لسه placeholder» معناه إن الإعداد
لسه مش متعمل (مش خطأ). `--json` بيطلع نفس النتيجة للمكنة. خيار غلط → exit 2.

## سجل الحقائق (factlog) — منع التكرار

```bash
python3 tools/factlog.py check --fact "المخ بياخد ٢٠٪ من طاقة الجسم"
```

الحقيقة دي في البنك الجاهز، فالأداة بترجع exit 1 وتقول «مكررة» وتطبع الحقيقة اللي شبهها.
حقيقة جديدة بترجع exit 0 وتقول «جديدة». `add` من غير `--source` رابط بيرفض الحقيقة (exit 2)،
و`--kind` بيفصل الحقائق عن الأفكار والهوكات والعناوين، و`--kind` غلط → exit 2. التسجيل بيتكتب في
`profile/used-facts.json` وبيتعمله إنشاء عند أول `add` (وهو في `.gitignore` في النسخة العامة).
