"""Photo carousel specs (1080x1350 slides) for Instagram, Facebook and TikTok photo mode.

Each product has a hook and two feature lines in English and Arabic.
The first image in "imgs" is the cover. Keep claims plain and true to the listing.
"""

G = "Gemini_Generated_Image_"

CAROUSELS = {
    "hot-air-styler": dict(
        en="5-in-1 Hot Air Styler", ar="مصفف الشعر 5 في 1", price=119, was=169,
        imgs=[G + "1aie061aie061aie-scaled.jpg", G + "uybaz7uybaz7uyba-scaled.jpg", G + "b8dk5rb8dk5rb8dk-scaled.jpg"],
        hook=("Salon blow-dry at home", "تسريحة الصالون في البيت"),
        lines=[("Dry, curl, smooth and volumise with one tool", "تجفيف وتمويج وتنعيم وكثافة بجهاز واحد"),
               ("Five heads, one handle", "خمس رؤوس بمقبض واحد")]),
    "curling-wand": dict(
        en="Automatic Curling Wand", ar="مموج الشعر الأوتوماتيكي", price=149, was=199,
        imgs=[G + "ze4zndze4zndze4z-scaled.jpg", G + "aksb2naksb2naksb-scaled.jpg"],
        hook=("Curls that wind themselves", "تمويج يلف الشعر بنفسه"),
        lines=[("Press a button and the wand turns the hair for you", "اضغط الزر والجهاز يلف الخصلة عنك"),
               ("Even curls in minutes", "تمويج متساوٍ خلال دقائق")]),
    "charging-station": dict(
        en="5-in-1 Magnetic Charging Station", ar="محطة شحن مغناطيسية 5 في 1", price=199, was=259,
        imgs=[G + "5yeeqz5yeeqz5yee.jpg", G + "itkjk1itkjk1itkj.jpg", G + "tdzdfxtdzdfxtdzd.jpg"],
        hook=("One stand for every device", "قاعدة واحدة لكل أجهزتك"),
        lines=[("Phone, watch and earbuds charge together", "الجوال والساعة والسماعات تشحن معاً"),
               ("A clean desk and a clock display", "مكتب مرتب مع شاشة ساعة")]),
    "fm-transmitter": dict(
        en="Bluetooth Car FM Transmitter", ar="جهاز بلوتوث FM للسيارة", price=59, was=89,
        imgs=[G + "fgkf1sfgkf1sfgkf-scaled.jpg", G + "k3uhc2k3uhc2k3uh-scaled.jpg"],
        hook=("Bluetooth for any car", "بلوتوث لأي سيارة"),
        lines=[("Play music and take calls through your car speakers", "شغّل الموسيقى واستقبل المكالمات من سماعات السيارة"),
               ("Charges your phone at the same time", "ويشحن جوالك في نفس الوقت")]),
    "hepu-holder": dict(
        en="Hepu Vacuum Suction Phone Holder", ar="حامل جوال هيبو بالشفط", price=79, was=109,
        imgs=[G + "eiqwipeiqwipeiqw-scaled.jpg", G + "l874z6l874z6l874-scaled.jpg", G + "6860uw6860uw6860-scaled.jpg"],
        hook=("Sticks anywhere, holds tight", "يثبت في أي مكان وبقوة"),
        lines=[("Vacuum suction grips glass, mirrors and tiles", "الشفط يثبت على الزجاج والمرايا والسيراميك"),
               ("Watch, call or cook hands-free", "شاهد وكلّم واطبخ بدون ما تمسك الجوال")]),
    "led-matrix": dict(
        en="LED Matrix Panel", ar="لوحة LED للسيارة", price=199, was=279,
        imgs=[G + "8j8gk38j8gk38j8g-1-scaled.jpg", G + "xb61tqxb61tqxb61-1-scaled.jpg", G + "qz8kryqz8kryqz8k-1-scaled.jpg"],
        hook=("Your rear window, your message", "زجاجك الخلفي يعرض رسالتك"),
        lines=[("Write text, emojis and animations from the app", "اكتب نصوص ورموز وحركات من التطبيق"),
               ("Bright, sharp pixels day and night", "إضاءة واضحة في الليل والنهار")]),
    "door-light": dict(
        en="Car Door Welcome Light", ar="إضاءة ترحيب لباب السيارة", price=59, was=89,
        imgs=[G + "jw66tcjw66tcjw66.jpg", G + "ujdw91ujdw91ujdw.jpg", G + "vy9t5svy9t5svy9t.jpg"],
        hook=("Open the door to a light show", "افتح الباب واستقبل الإضاءة"),
        lines=[("Projects a logo on the ground when the door opens", "يعرض شعار على الأرض عند فتح الباب"),
               ("Wireless, sticks on in minutes", "لاسلكي وتركيبه خلال دقائق")]),
    "fireplace-heater": dict(
        en="Portable Fireplace Heater", ar="دفاية بتصميم مدفأة", price=119, was=159,
        imgs=[G + "ofgrqtofgrqtofgr.jpg", G + "h8guvih8guvih8gu.jpg", G + "je25l9je25l9je25.jpg"],
        hook=("Fireplace mood, in any room", "أجواء المدفأة في أي غرفة"),
        lines=[("3D flame effect with fast fan heat", "تأثير لهب ثلاثي الأبعاد مع تدفئة سريعة"),
               ("Touch controls, timer and carry handle", "أزرار لمس ومؤقت ومقبض للحمل")]),
    "fitness-band": dict(
        en="Smart Bracelet Fitness Tracker", ar="سوار ذكي لتتبع اللياقة", price=149, was=199,
        imgs=[G + "44kiwq44kiwq44ki.jpg", G + "9aci579aci579aci.jpg", G + "ou9s94ou9s94ou9s.jpg"],
        hook=("Know how active your day was", "اعرف مدى نشاط يومك"),
        lines=[("Counts steps and daily activity", "يحسب الخطوات والنشاط اليومي"),
               ("Light enough to wear all day", "خفيف تلبسه طول اليوم")]),
    "magnetic-holder": dict(
        en="Foldable Magnetic Car Phone Holder", ar="حامل جوال مغناطيسي قابل للطي", price=79, was=109,
        imgs=[G + "9u1mr09u1mr09u1m.jpg", G + "8v8ygy8v8ygy8v8y.jpg", G + "9fbvuo9fbvuo9fbv.jpg"],
        hook=("Snap on. Drive. Lift off.", "ثبّت وسُق وارفع"),
        lines=[("Suction on the dash, magnet for the phone", "شفط على التابلوه ومغناطيس للجوال"),
               ("Folds and turns for maps or calls", "ينطوي ويدور للخرائط أو المكالمات")]),
    "cable-240w": dict(
        en="240W 4-in-1 Charging Cable", ar="كيبل شحن 4 في 1 بقوة 240 واط", price=59, was=89,
        imgs=[G + "oix899oix899oix8.jpg", G + "xrxrc4xrxrc4xrxr.jpg", G + "cwikrwcwikrwcwik.jpg"],
        hook=("One cable for everything", "كيبل واحد لكل شيء"),
        lines=[("USB-A or USB-C in, USB-C or Lightning out", "إدخال USB-A أو USB-C وإخراج USB-C أو لايتنينج"),
               ("Up to 240W, braided and tangle free", "حتى 240 واط، مجدول ولا يتشابك")]),
    "auto-eject": dict(
        en="USB-C Auto-Eject Adapter", ar="محوّل USB-C بفصل تلقائي", price=89, was=129,
        imgs=[G + "d5kct6d5kct6d5kc.jpg", G + "q98sk8q98sk8q98s.jpg", G + "dmqgoidmqgoidmqg.jpg"],
        hook=("Stops charging when the battery is full", "يوقف الشحن عند امتلاء البطارية"),
        lines=[("Disconnects by itself when full", "يفصل بنفسه عند اكتمال الشحن"),
               ("Touch to release at any time", "المسه للفصل في أي وقت")]),
    "drone-h31": dict(
        en="H31 Drone with Screen Remote", ar="درون H31 مع ريموت بشاشة", price=249, was=329,
        imgs=[G + "716z6k716z6k716z.jpg", G + "80ysxb80ysxb80ys.jpg", G + "ehen6eehen6eehen.jpg"],
        hook=("See what your drone sees", "شاهد ما تراه الدرون"),
        lines=[("Live camera view on the remote screen", "بث الكاميرا مباشرة على شاشة الريموت"),
               ("One-key take-off for beginners", "إقلاع بزر واحد للمبتدئين")]),
    "earbuds": dict(
        en="Earbuds with Touch Screen Case", ar="سماعات مع علبة بشاشة لمس", price=119, was=159,
        imgs=[G + "eeptq4eeptq4eept.jpg", G + "cx5toycx5toycx5t.jpg", G + "ft92u9ft92u9ft92.jpg"],
        hook=("Control your music from the case", "تحكم بالموسيقى من العلبة"),
        lines=[("Touch screen for songs, volume and settings", "شاشة لمس للأغاني والصوت والإعدادات"),
               ("Wireless Bluetooth for music and calls", "بلوتوث لاسلكي للموسيقى والمكالمات")]),
    "roof-star-light": dict(
        en="Car Roof Star Light", ar="إضاءة نجوم لسقف السيارة", price=49, was=79,
        imgs=[G + "cxpgnqcxpgnqcxpg.jpg", G + "f7ble4f7ble4f7bl.jpg", G + "xigk4jxigk4jxigk.jpg"],
        hook=("A starry sky on your car roof", "سماء نجوم على سقف سيارتك"),
        lines=[("Plugs into USB, no wiring", "يركّب في منفذ USB بدون أسلاك"),
               ("Several light modes for night drives", "عدة أوضاع إضاءة لمشاوير الليل")]),
    "power-bank": dict(
        en="Airmez 30000mAh Power Bank", ar="باور بانك Airmez سعة 30000", price=119, was=159,
        imgs=[G + "dr67kndr67kndr67.jpg", G + "ivmnv0ivmnv0ivmn.jpg", G + "nky4upnky4upnky4.jpg"],
        hook=("Charge your phone for days", "اشحن جوالك لأيام"),
        lines=[("30000mAh with 22.5W fast charging", "سعة 30000 مع شحن سريع 22.5 واط"),
               ("LED display shows what is left", "شاشة LED توضح الشحن المتبقي")]),
    "car-fridge": dict(
        en="7.5L Car Fridge, Cool and Warm", ar="ثلاجة سيارة 7.5 لتر تبريد وتسخين", price=199, was=269,
        imgs=[G + "f8pk90f8pk90f8pk.jpg", G + "2mu35p2mu35p2mu3.jpg", G + "firdn8firdn8fird.jpg"],
        hook=("Cold drinks on every road trip", "مشروبات باردة في كل مشوار"),
        lines=[("Cools in summer, warms food in winter", "تبرّد صيفاً وتسخّن شتاءً"),
               ("Works in the car and at home", "تعمل في السيارة وفي البيت")]),
    "sunshade": dict(
        en="Foldable Windshield Sunshade", ar="عازل شمس قابل للطي", price=59, was=89,
        imgs=[G + "6a06a06a06a06a06.jpg", G + "fz1sltfz1sltfz1s.jpg", G + "boz9czboz9czboz9.jpg"],
        hook=("Get into a cooler car", "اركب سيارة أبرد"),
        lines=[("Blocks the sun off the wheel and seats", "يحجب الشمس عن السكان والمقاعد"),
               ("Opens in seconds, folds small", "يفتح في ثوانٍ وينطوي صغير")]),
    "retractable-charger": dict(
        en="Retractable Car Charger", ar="شاحن سيارة بكيبل قابل للسحب", price=79, was=109,
        imgs=[G + "dprrbwdprrbwdprr.jpg", G + "5pb8dt5pb8dt5pb8.jpg", G + "ych8f4ych8f4ych8.jpg"],
        hook=("No more cables on the floor", "لا أسلاك على الأرض بعد اليوم"),
        lines=[("Pull the cable out, it winds back in", "اسحب الكيبل ويرجع لمكانه"),
               ("Charges up to four devices", "يشحن حتى 4 أجهزة")]),
    "car-kettle": dict(
        en="Car Electric Kettle 12V/24V", ar="غلاية ماء للسيارة", price=219, was=289,
        imgs=[G + "iwmyheiwmyheiwmy-scaled.jpg", G + "o0jxbpo0jxbpo0jx-scaled.jpg", G + "bw66fkbw66fkbw66-scaled.jpg"],
        hook=("Karak on the road", "كرك في الطريق"),
        lines=[("Hot water from your car socket", "ماء ساخن من منفذ السيارة"),
               ("Stainless steel, for desert trips and camping", "ستانلس ستيل لرحلات البر والتخييم")]),
    "car-bed": dict(
        en="Car Bed Air Mattress", ar="سرير هوائي للسيارة", price=149, was=199,
        imgs=[G + "bqkpeybqkpeybqkp-scaled.jpg", G + "w14k4mw14k4mw14k-scaled.jpg", G + "xw49suxw49suxw49-scaled.jpg"],
        hook=("Turn the back seat into a bed", "حوّل المقعد الخلفي إلى سرير"),
        lines=[("12V pump fills it in about 3 minutes", "منفاخ 12 فولت يعبيه في 3 دقائق تقريباً"),
               ("Pillows included, folds small", "مع وسائد وينطوي صغير")]),
    "scratch-remover": dict(
        en="Car Scratch Remover", ar="مزيل خدوش السيارة", price=49, was=69,
        imgs=[G + "two88itwo88itwo8-scaled.jpg", G + "75obda75obda75ob-scaled.jpg"],
        hook=("Light scratches, less visible", "خدوش خفيفة أقل ظهوراً"),
        lines=[("Rub in with a soft cloth, then wipe", "افركه بقطعة قماش ناعمة ثم امسح"),
               ("For light marks and swirls", "للخدوش الخفيفة وآثار الدوائر")]),
    "seat-organizer": dict(
        en="Car Seat Back Organizer", ar="منظّم خلفية مقعد السيارة", price=45, was=69,
        imgs=[G + "vv5dmnvv5dmnvv5d.jpg", G + "4g3bsi4g3bsi4g3b.jpg", G + "56mxiw56mxiw56mx.jpg"],
        hook=("A tidy car for family trips", "سيارة مرتبة لمشاوير العائلة"),
        lines=[("Pockets for bottles, tablets and snacks", "جيوب للقناني والتابلت والسناكات"),
               ("Straps on in seconds", "يتركب في ثوانٍ")]),
    "heli-perfume": dict(
        en="Solar Helicopter Car Perfume", ar="معطّر سيارة هليكوبتر شمسي", price=59, was=89,
        imgs=[G + "qn94tiqn94tiqn94.jpg", G + "q75wzcq75wzcq75w.jpg", G + "srbadrsrbadrsrba.jpg"],
        hook=("It spins in the sun", "يدور مع الشمس"),
        lines=[("Solar powered, no charging", "يعمل بالطاقة الشمسية بدون شحن"),
               ("Spreads a fresh scent as it turns", "ينشر ريحة منعشة وهو يدور")]),
    "starry-sky-car-diffuser": dict(
        en="Starry Sky Car Diffuser", ar="معطر السيارة بإضاءة النجوم", price=149, was=189,
        imgs=[G + "gikej1gikej1gike-scaled.jpg", G + "aylj2laylj2laylj-scaled.jpg", G + "hh00aohh00aohh00-scaled.jpg"],
        hook=("A starry sky on every drive", "سماء نجوم في كل مشوار"),
        lines=[("Starry light in 7 colours with a light scented mist", "إضاءة نجوم بـ 7 ألوان مع رذاذ معطر خفيف"),
               ("Fits your cup holder", "يناسب حامل الأكواب")]),
}
