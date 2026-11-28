"""Video, image and posting specs for Glowud social content.

The scripts follow the Glowud TikTok & Instagram Playbook (codes J1, G1, ...).
Images are the supplier photos that live on the Glowud Shopify CDN.
"""

CDN = "https://cdn.shopify.com/s/files/1/0763/7300/0285/files/"

IMG = {
    "J": [
        "Gemini_Generated_Image_k6qvizk6qvizk6qv.jpg",
        "imgi_30_71SwwZ0kosL._AC_SL1500.png",
        "imgi_31_6162P-clEPL._AC_SL1500.png",
        "imgi_2_61qzTQZSj2L._AC_SL1500.png",
    ],
    "K": [
        "Gemini_Generated_Image_kyzebrkyzebrkyze.jpg",
        "Gemini_Generated_Image_9lo8p09lo8p09lo8.jpg",
        "Gemini_Generated_Image_bwcukebwcukebwcu.jpg",
        "Gemini_Generated_Image_vbo33lvbo33lvbo3.jpg",
        "Gemini_Generated_Image_wc07b1wc07b1wc07.jpg",
    ],
    "G": [
        "Gemini_Generated_Image_8g16c08g16c08g16.jpg",
        "Gemini_Generated_Image_h5b5c6h5b5c6h5b5.jpg",
        "Gemini_Generated_Image_ttvsn5ttvsn5ttvs.jpg",
        "Gemini_Generated_Image_u048qpu048qpu048.jpg",
    ],
    "Q": [
        "Gemini_Generated_Image_gl5qeigl5qeigl5q.jpg",
        "Gemini_Generated_Image_6ilkmf6ilkmf6ilk.jpg",
        "Gemini_Generated_Image_kzdoqpkzdoqpkzdo.jpg",
        "Gemini_Generated_Image_l354gwl354gwl354.jpg",
    ],
    "Z": [
        "imgi_102_image.png",
        "Gemini_Generated_Image_6khn6x6khn6x6khn.jpg",
        "Gemini_Generated_Image_cmvcsncmvcsncmvc.jpg",
        "Gemini_Generated_Image_hucvi0hucvi0hucv.jpg",
        "Gemini_Generated_Image_xsxwshxsxwshxsxw.jpg",
    ],
}

PRODUCTS = {
    "J": {"en": "Jellyfish Aroma Diffuser", "ar": "فواحة قنديل البحر", "price": 179, "was": 229, "handle": "jellyfish-aroma-diffuser"},
    "K": {"en": "Cloud Mist Car Diffuser", "ar": "فواحة الغيمة للسيارة", "price": 129, "was": 169, "handle": "cloud-mist-car-diffuser"},
    "G": {"en": "Galaxy Planetarium Projector", "ar": "جهاز عرض المجرة", "price": 169, "was": 219, "handle": "galaxy-planetarium-projector"},
    "Q": {"en": "Smart Quran Speaker", "ar": "سماعة القرآن الذكية", "price": 149, "was": 199, "handle": "smart-quran-speaker"},
    "Z": {"en": "Smart Zikr Ring", "ar": "خاتم الذكر الذكي", "price": 89, "was": 119, "handle": "smart-zikr-ring"},
    "R": {"en": "Ramadan Gift Set", "ar": "طقم هدية رمضان", "price": 199, "was": 238, "handle": "ramadan-home-set"},
}

# Each beat is (english, arabic). The hook is the first 2.5 seconds.
# music=False follows the playbook's respect rule for Quran and Zikr content.
VIDEOS = {
    "J1": {"p": "J", "imgs": ["J0", "J1", "J2", "J3"], "music": True,
           "hook": ("Wait for the ring...", "استنى الحلقة..."),
           "beats": [("Scented mist that floats", "عطر يطفو في الهوا"), ("4 or 8 hour timer", "مؤقت 4 أو 8 ساعات"), ("A few drops of oil. That's it.", "قطرات زيت وبس")]},
    "J2": {"p": "J", "imgs": ["J1", "J0", "J3", "J2"], "music": True,
           "hook": ("Oud... but it floats", "عود... بس يطفو"),
           "beats": [("No smoke", "بدون دخان"), ("No charcoal", "بدون فحم"), ("Just oud in the air", "بس ريحة العود في المجلس")]},
    "J3": {"p": "J", "imgs": ["J2", "J0", "J1", "J3"], "music": True,
           "hook": ("Ordered Monday. Here Wednesday.", "طلبت الاثنين. وصل الأربعاء."),
           "beats": [("Paid cash at the door", "دفعت عند الباب"), ("No card needed", "ما تحتاج بطاقة"), ("No 3-week wait", "بدون انتظار 3 أسابيع")]},
    "K1": {"p": "K", "imgs": ["K0", "K1", "K2", "K3"], "music": True,
           "hook": ("A little cloud for my car", "غيمة صغيرة لسيارتي"),
           "beats": [("Fits your cup holder", "تنحط في مكان الكوب"), ("RGB colour light", "إضاءة ملونة"), ("Starts when you get in", "تشتغل أول ما تركب")]},
    "K2": {"p": "K", "imgs": ["K4", "K1", "K0", "K3"], "music": True,
           "hook": ("Every passenger asks the same thing", "كل واحد يركب معي يسأل نفس السؤال"),
           "beats": [("\"What's that smell?\"", "\"شو هالريحة؟\""), ("Fits your cup holder", "تنحط في مكان الكوب"), ("Swap the scent anytime", "غيّر الريحة متى ما تبي")]},
    "G1": {"p": "G", "imgs": ["G0", "G1", "G2", "G3"], "music": True,
           "hook": ("My ceiling is space now", "سقف غرفتي صار فضاء"),
           "beats": [("12 HD discs", "12 قرص بدقة عالية"), ("Moon, Milky Way, Andromeda", "القمر ودرب التبانة وأندروميدا"), ("360° rotation", "دوران 360 درجة")]},
    "G1E": {"p": "G", "imgs": ["G1", "G0", "G3"], "music": True, "greeting": True,
            "hook": ("Happy Eid Al Etihad", "عيد اتحاد سعيد"),
            "beats": [("A sky full of stars for the UAE", "سماء مليانة نجوم لإماراتنا"), ("From all of us at Glowud", "من كل فريق Glowud")]},
    "G2": {"p": "G", "imgs": ["G2", "G0", "G3", "G1"], "music": True,
           "hook": ("How bedtime takes 5 minutes now", "وقت النوم صار 5 دقايق"),
           "beats": [("Pick a planet", "اختار كوكب"), ("Lights out", "طفّي الليت"), ("It switches itself off", "يطفي بروحه بعد ساعة أو ساعتين")]},
    "G3": {"p": "G", "imgs": ["G3", "G0", "G1", "G2"], "music": True,
           "hook": ("Forgot the gift? It's here in 2 days.", "نسيت الهدية؟ توصلك خلال يومين."),
           "beats": [("A gift for all ages", "هدية لكل الأعمار"), ("1-3 days, all 7 emirates", "1-3 أيام لكل الإمارات"), ("Pay when it arrives", "ادفع لما توصلك")]},
    "Q1": {"p": "Q", "imgs": ["Q1", "Q3", "Q2", "Q0"], "music": False,
           "hook": ("Her Ramadan gift this year", "هديتها لرمضان هالسنة"),
           "beats": [("Plugs into the wall", "ينحط في الفيش"), ("Clock display", "شاشة ساعة"), ("Easy buttons for parents", "أزرار سهلة للوالدين")]},
    "Q2": {"p": "Q", "imgs": ["Q2", "Q0", "Q3", "Q1"], "music": False,
           "hook": ("No more phone on the counter", "خلاص بدون تلفون على الطاولة"),
           "beats": [("No cables on the floor", "بدون أسلاك"), ("No phone needed", "ما تحتاج تلفون"), ("Quran while you prepare iftar", "القرآن معك وانت تجهز الفطور")]},
    "Q3": {"p": "Q", "imgs": ["Q3", "Q1", "Q2", "Q0"], "music": False,
           "hook": ("Your parents don't shop online? This is for them.", "أهلك ما يتسوقون أونلاين؟ هذا لهم."),
           "beats": [("No card", "بدون بطاقة"), ("They pay the courier", "يدفعون للمندوب"), ("1-3 days, all 7 emirates", "1-3 أيام لكل الإمارات")]},
    "Z1": {"p": "Z", "imgs": ["Z1", "Z2", "Z0", "Z3"], "music": False,
           "hook": ("Lost count again?", "ضاع العد مرة ثانية؟"),
           "beats": [("One tap per dhikr", "ضغطة لكل ذكر"), ("Buzzes at your target", "يهتز عند هدفك"), ("Every count saved in the app", "كل العد محفوظ في التطبيق")]},
    "Z2": {"p": "Z", "imgs": ["Z2", "Z1", "Z0", "Z4"], "music": False,
           "hook": ("Dhikr in traffic, at work, anywhere", "ذكر في الزحمة وفي الدوام وفي كل مكان"),
           "beats": [("Counts up to 99,999", "يعد حتى 99,999"), ("3 ring sizes in the box", "3 مقاسات في العلبة"), ("AED 89", "89 درهم")]},
    "R1": {"p": "R", "imgs": ["Q1", "Q3", "Z1", "Z2"], "music": False,
           "hook": ("The Ramadan gift parents actually use every day", "هدية رمضان اللي يستخدمها الوالدين كل يوم"),
           "beats": [("Quran Speaker + Zikr Ring", "سماعة قرآن + خاتم ذكر"), ("Save AED 39", "وفّر 39 درهم"), ("Free delivery", "توصيل مجاني")]},
    "R2-64": {"p": "R", "imgs": ["J0", "Q1", "Z1", "Q2"], "music": False, "big": "64",
              "hook": ("64 days to Ramadan. Gifts sorted?", "باقي 64 يوم على رمضان. جهزت الهدايا؟"),
              "beats": [("Get your home ready", "جهّز بيتك"), ("Delivered in 1-3 days", "توصيل خلال 1-3 أيام"), ("Pay cash on delivery", "الدفع عند الاستلام")]},
    "R2-58": {"p": "R", "imgs": ["Q1", "J1", "Z1", "Q3"], "music": False, "big": "58",
              "hook": ("58 days to Ramadan. Gifts sorted?", "باقي 58 يوم على رمضان. جهزت الهدايا؟"),
              "beats": [("Gifts for parents and family", "هدايا للوالدين والعائلة"), ("Delivered in 1-3 days", "توصيل خلال 1-3 أيام"), ("Pay cash on delivery", "الدفع عند الاستلام")]},
    "R3": {"p": "R", "imgs": ["Z1", "Q3", "Q1", "Z2"], "music": False,
           "hook": ("3 Ramadan gifts under AED 200", "3 هدايا رمضان تحت 200 درهم"),
           "beats": [("#3 Zikr Ring, AED 89", "#3 خاتم الذكر، 89 درهم"), ("#2 Quran Speaker, AED 149", "#2 سماعة القرآن، 149 درهم"), ("#1 Gift Set, AED 199", "#1 طقم الهدية، 199 درهم")]},
}

CTA_EN = "Delivered in 1-3 days across the UAE. Pay cash on delivery. Link in bio."
CTA_AR = "توصيل خلال 1-3 أيام لكل الإمارات. الدفع عند الاستلام. الرابط في البايو."

CAPTIONS = {
    "J1": ("عطر يطفو في الهوا. كل نفخة تطلع حلقة ناعمة مثل قنديل البحر، تحت إضاءة دافية.", "Scent that floats. Every puff rises in a soft ring, like a jellyfish, under a warm glow.", "#فواحة #معطر_جو #jellyfishdiffuser #Glowud #UAE"),
    "J2": ("المجلس ريحته عود ولا فيه حبة فحم. قطرات بسيطة من دهن العود المخفف تكفي.", "The majlis smells of oud, and there is not a single piece of charcoal. A few drops of diluted oud oil is all it takes.", "#عود #دهن_العود #مجلس #oud #Glowud"),
    "J3": ("لا تنتظر 3 أسابيع ولا تحتاج بطاقة. اطلب اليوم وادفع للمندوب لما يوصلك.", "No 3-week wait and no card needed. Order today, pay the courier when it arrives.", "#الدفع_عند_الاستلام #تسوق_اونلاين #فواحة #UAEshopping"),
    "K1": ("غيمة صغيرة لسيارتك. رذاذ معطر، إضاءة ملونة، وتشتغل بروحها أول ما تركب.", "A little cloud for your car. Scented mist, colour light, and it starts by itself when you get in.", "#اكسسوارات_سيارات #معطر_سيارة #caraccessories #carsoftiktok"),
    "K2": ("كل واحد يركب معي يسأل شو هالريحة. الجواب صغير وينحط في مكان الكوب.", "Every passenger asks what that smell is. The answer fits in your cup holder.", "#معطر_سيارة #سيارات #cardiffuser #Dubai"),
    "G1": ("خلّ سما الليل في غرفتك. 12 قرص من القمر إلى درب التبانة على سقف بيتك.", "Bring the night sky home. 12 discs, from the Moon to the Milky Way, on your own ceiling.", "#بروجكتر #ديكور_غرف #galaxyprojector #roomdecor #tiktokmademebuyit"),
    "G1E": ("عيد اتحاد سعيد يا إمارات. من كل فريق Glowud.", "Happy Eid Al Etihad, UAE. From all of us at Glowud.", "#عيد_الاتحاد #الامارات #EidAlEtihad #UAE"),
    "G2": ("وقت النوم كان معركة. الحين يختارون كوكب، والجهاز يطفي بروحه.", "Bedtime used to be a fight. Now they pick a planet, and the projector switches itself off.", "#امهات_الامارات #غرف_اطفال #bedtimeroutine #momlife"),
    "G3": ("هدية تناسب كل الأعمار، توصل خلال 1-3 أيام لكل الإمارات، وتدفع لما توصلك.", "A gift for any age, delivered in 1-3 days to all 7 emirates, and you pay when it arrives.", "#هدايا #افكار_هدايا #الدفع_عند_الاستلام #giftideas"),
    "Q1": ("خلّ القرآن يملأ بيتها هالرمضان. ينحط في الفيش، ويعرض الساعة، وأزراره سهلة للوالدين.", "Let the Quran fill her home this Ramadan. It plugs into the wall, shows the time, and the buttons are easy for parents.", "#سماعة_قرآن #هدايا_رمضان #هدية_للوالدين #رمضان"),
    "Q2": ("القرآن معك في المطبخ وانت تجهز الفطور، بدون تلفون ولا أسلاك.", "Quran in the kitchen while you prepare iftar, with no phone and no cables on the floor.", "#سماعة_قرآن #رمضان_كريم #مطبخ #Glowud"),
    "Q3": ("بدون بطاقة وبدون مخاطرة. اطلب لأهلك اليوم ويدفعون للمندوب لما يوصل خلال 1-3 أيام.", "No card, no risk. Order for your parents today and they pay the courier when it arrives in 1-3 days.", "#الدفع_عند_الاستلام #سماعة_قرآن #هدية_للوالدين"),
    "Z1": ("سبحتك دايماً في إصبعك. ضغطة لكل ذكر، اهتزاز خفيف لما توصل هدفك، وكل العد محفوظ في التطبيق.", "Your tasbeeh, always on your finger. Tap to count, feel a gentle buzz at your target, and keep every count in the app.", "#سبحة_الكترونية #ذكر #خاتم_التسبيح #tasbeeh"),
    "Z2": ("في الزحمة، في الدوام، في المول. ذكرك معك والخاتم يحسب عنك.", "Traffic, office, the mall. Your dhikr goes with you, and the ring keeps count.", "#ذكر #رمضان #الاذكار #zikrring"),
    "R1": ("هدية للبيت وهدية لكل يوم. سماعة القرآن مع خاتم الذكر بـ 199 درهم، وفّر 39 درهم، والتوصيل مجاني خلال 1-3 أيام.", "One gift for the home, one for every day. Quran Speaker plus Zikr Ring, AED 199, save AED 39, free delivery in 1-3 days.", "#هدايا_رمضان #هدية_للوالدين #سماعة_قرآن #ramadangift"),
    "R2-64": ("باقي 64 يوم على رمضان. جهّز بيتك وهداياك. التوصيل خلال 1-3 أيام والدفع عند الاستلام.", "64 days to go. Get your home and your gifts ready. Delivery takes 1-3 days and you pay when it arrives.", "#رمضان_يجمعنا #العد_التنازلي_لرمضان #ramadancountdown"),
    "R2-58": ("باقي 58 يوم على رمضان. جهّز بيتك وهداياك. التوصيل خلال 1-3 أيام والدفع عند الاستلام.", "58 days to go. Get your home and your gifts ready. Delivery takes 1-3 days and you pay when it arrives.", "#رمضان_يجمعنا #العد_التنازلي_لرمضان #ramadancountdown"),
    "R3": ("تدوّر هدية رمضان لأهلك أو للمعزّب أو لزملائك؟ هذي 3 هدايا تحت 200 درهم. أي وحدة تختار؟", "Still looking for a Ramadan gift for your parents, the host or your team? Here are 3 under AED 200. Which one would you pick?", "#هدايا_رمضان #افكار_هدايا #الدفع_عند_الاستلام #ramadangifts"),
}

# 30 Nov - 13 Dec 2026 calendar (UAE time). The Instagram Reel is the evening
# TikTok, 30 minutes later. "Best of week" slots reuse the strongest early video.
CALENDAR = [
    ("2026-11-30", "13:00", "J1", "20:30", "G1"),
    ("2026-12-01", "13:00", "K1", "20:30", "Q1"),
    ("2026-12-02", "13:00", "G1E", "20:30", "J3"),
    ("2026-12-03", "13:00", "Z1", "20:30", "G2"),
    ("2026-12-04", "16:00", "K2", "21:00", "Q3"),
    ("2026-12-05", "12:00", "J2", "21:00", "R3"),
    ("2026-12-06", "12:00", "R2-64", "21:00", "J1"),
    ("2026-12-07", "13:00", "Z2", "20:30", "R1"),
    ("2026-12-08", "13:00", "G3", "20:30", "Q2"),
    ("2026-12-09", "13:00", "J2", "20:30", "G1"),
    ("2026-12-10", "13:00", "K1", "20:30", "Q1"),
    ("2026-12-11", "16:00", "G2", "21:00", "R3"),
    ("2026-12-12", "12:00", "J3", "21:00", "R2-58"),
    ("2026-12-13", "12:00", "K2", "21:00", "R1"),
]
