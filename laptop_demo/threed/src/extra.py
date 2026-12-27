"""Marathi content that the Class 3-5 pack does not have: four science topics and area.

DRAFT: written by an AI assistant for this 3D app, NOT checked by a teacher and not matched to any textbook's chapters.
"""

# skill, subject, class, Marathi name, English name, prerequisites, hint, card body (mr, en), activity (mr, en),
# keywords, then "question|right|wrong|wrong|wrong" rows
TOPICS = [
    ("d3_living", "science", 3, "सजीव आणि निर्जीव", "Living and non-living", [],
     "विचार कर: ते वाढते का? त्याला अन्न आणि पाणी लागते का?",
     ("सजीव वाढतात. त्यांना अन्न आणि पाणी लागते. ते श्वास घेतात. ते आपल्यासारखे नवीन जीव तयार करतात. झाड आणि गाय सजीव आहेत. दगड आणि खुर्ची निर्जीव आहेत.",
      "Living things grow, need food and water, breathe and make new ones. A tree and a cow are living. A stone and a chair are not."),
     ("वर्गातल्या पाच वस्तूंची नावे सांगा. प्रत्येक वस्तू सजीव की निर्जीव ते विचारा आणि का ते विचारा.",
      "Name five things in the room. Ask whether each is living, and why."),
     ["सजीव", "निर्जीव", "जिवंत", "living", "alive", "nonliving", "sajiv", "nirjiv"],
     ["यांपैकी सजीव कोणते?|झाड|दगड|खुर्ची|चमचा", "यांपैकी निर्जीव कोणते?|टेबल|मासा|मुंगी|गवत",
      "स्वतः कोण वाढते?|कुत्र्याचे पिल्लू|चेंडू|पेन्सिल|बूट", "अन्न कोणाला लागते?|गाय|घड्याळ|बाटली|वीट",
      "श्वास कोण घेते?|चिमणी|पतंग|खेळण्यातली गाडी|कप"]),
    ("d3_plant", "science", 3, "वनस्पतीचे भाग", "Parts of a plant", ["d3_living"],
     "प्रत्येक भाग झाडासाठी कोणते काम करतो ते आठव.",
     ("वनस्पतीला मूळ, खोड, पान, फूल आणि फळ असते. मूळ मातीतून पाणी घेते. खोड पाणी वर नेते. पान अन्न तयार करते. फुलापासून फळ होते. फळात बी असते.",
      "A plant has roots, a stem, leaves, flowers and fruit. The root takes water from the soil, the stem carries it up, the leaf makes food, the flower becomes a fruit, and the fruit holds seeds."),
     ("एक लहान रोप आणा. मुलांना प्रत्येक भाग दाखवायला आणि त्याचे काम सांगायला सांगा.",
      "Bring a small plant. Ask children to point to each part and say what it does."),
     ["वनस्पती", "वनस्पतीचे", "झाड", "झाडाचे", "रोप", "मूळ", "खोड", "पान", "फूल", "फळ", "plant", "root", "stem", "leaf", "flower", "vanaspati", "jhad", "mul", "khod"],
     ["मातीतून पाणी कोणता भाग घेतो?|मूळ|पान|फूल|फळ", "झाडाचे बहुतेक अन्न कोठे तयार होते?|पानात|मुळात|बीमध्ये|सालीत",
      "पाणी पानांपर्यंत कोण नेते?|खोड|फूल|फळ|बी", "फळ कशापासून तयार होते?|फूल|मूळ|पान|काटा",
      "नवीन रोप कशापासून उगवते?|बी|पाकळी|काटा|साल"]),
    ("d3_daynight", "science", 3, "दिवस आणि रात्र", "Day and night", [],
     "सगळीकडे एकाच वेळी उजेड पडतो का, आणि आपली जागा कधी हलते का, याचा विचार कर.",
     ("पृथ्वी गोल आहे आणि ती स्वतःभोवती फिरते. सूर्यासमोरच्या भागावर उजेड पडतो. तिथे दिवस असतो. मागच्या भागावर उजेड पडत नाही. तिथे रात्र असते. एक फेरी पूर्ण व्हायला सुमारे २४ तास लागतात.",
      "The Earth is round and turns on itself. The side facing the Sun has day, the other side has night. One turn takes about 24 hours."),
     ("अंधाऱ्या खोलीत विजेरी आणि चेंडू घ्या. चेंडू हळू फिरवा आणि कोणत्या भागावर उजेड आहे ते विचारा.",
      "In a dim room, shine a torch on a ball. Turn it slowly and ask which part is lit."),
     ["दिवस", "रात्र", "पृथ्वी", "सूर्य", "उजेड", "अंधार", "day", "night", "earth", "sun", "divas", "ratra", "prithvi", "surya"],
     ["दिवस आणि रात्र कशामुळे होतात?|पृथ्वी स्वतःभोवती फिरते|सूर्य विझतो|ढग येतात|चंद्र सूर्याला झाकतो",
      "आपल्याला उजेड कोणाकडून मिळतो?|सूर्य|पृथ्वी|ढग|डोंगर", "सूर्यासमोरच्या भागावर काय असते?|दिवस|रात्र|पाऊस|हिवाळा",
      "पृथ्वीला स्वतःभोवती एक फेरी मारायला सुमारे किती वेळ लागतो?|२४ तास|१ तास|७ दिवस|१ वर्ष", "सूर्य कोणत्या दिशेला उगवतो?|पूर्व|पश्चिम|उत्तर|दक्षिण"]),
    ("d3_matter", "science", 4, "पदार्थाच्या अवस्था", "States of matter", [],
     "विचार कर: त्याचा आकार तसाच राहतो, ते वाहते, की सगळीकडे पसरते?",
     ("पदार्थाच्या तीन अवस्था आहेत: स्थायू, द्रव आणि वायू. स्थायूचा आकार ठरलेला असतो. द्रव भांड्याचा आकार घेतो. वायू सगळीकडे पसरतो. बर्फ तापवला की पाणी होते. पाणी तापवले की वाफ होते.",
      "Matter is solid, liquid or gas. A solid keeps its shape, a liquid takes the shape of its pot, a gas spreads everywhere. Ice heats into water, and water into vapour."),
     ("बर्फाचा खडा ताटलीत ठेवा. काय बदल होतो ते मुलांना पाहायला आणि सांगायला सांगा.",
      "Put an ice cube on a plate. Ask children to watch and describe the change."),
     ["पदार्थ", "अवस्था", "स्थायू", "द्रव", "वायू", "बर्फ", "वाफ", "matter", "solid", "liquid", "gas", "ice", "vapour", "steam", "avastha", "barf", "vaaf"],
     ["बर्फ कोणत्या अवस्थेत असतो?|स्थायू|द्रव|वायू|यांपैकी नाही", "बर्फ तापवला तर काय होते?|पाणी होते|दगड होतो|माती होते|काहीच होत नाही",
      "भांड्याचा आकार कोण घेते?|दूध|दगड|लाकूड|वीट", "उकळत्या पाण्यातून काय वर जाते?|वाफ|बर्फ|वाळू|माती",
      "यांपैकी वायू कोणता?|हवा|तेल|लोखंड|साखर"]),
    ("d3_area", "maths", 4, "क्षेत्रफळ", "Area", ["m_mul_groups"],
     "लहान चौरस ओळीने कसे मोजले होते ते आठव.",
     ("क्षेत्रफळ म्हणजे आकृतीच्या आतली जागा. ती लहान चौरसांनी मोजतात. ३ ओळींत प्रत्येकी ४ चौरस असतील तर ४ + ४ + ४ = १२ चौरस. म्हणून क्षेत्रफळ १२ चौरस एकक.",
      "Area is the space inside a shape, counted in unit squares. Three rows of four squares make 12 square units."),
     ("जमिनीवर खडूने आयत काढा. त्यात सारखे चौरस कागद मांडा आणि मोजा.",
      "Draw a rectangle on the floor. Fill it with equal paper squares and count them."),
     ["क्षेत्रफळ", "चौरस", "आयत", "जागा", "area", "square", "rectangle", "kshetraphal", "chauras"],
     ["२ ओळी, प्रत्येक ओळीत ३ चौरस. क्षेत्रफळ किती चौरस?|६|५|१०|८", "४ ओळी, प्रत्येक ओळीत ४ चौरस. एकूण किती चौरस?|१६|८|१२|२०",
      "लांबी ५ आणि रुंदी २ असलेल्या आयताचे क्षेत्रफळ किती चौरस एकक?|१०|७|१४|१२", "३ ओळी, प्रत्येक ओळीत ५ चौरस. क्षेत्रफळ किती चौरस?|१५|८|१६|१८",
      "क्षेत्रफळ म्हणजे काय?|आकृतीच्या आतली जागा|आकृतीच्या कडांची लांबी|कोपऱ्यांची संख्या|आकृतीचा रंग"]),
]


# ---- used only by the 3D app's teacher (src/brain.mjs) ----

# Added to the laptop's safety list: wordings it was seen to miss. Matched after padhai.safety.plain_words
# (no anusvara) and with the harmless uses of मारणे removed.
APP_UNSAFE = [
    r"कुणा(ला|लाही|लाच|ही)?.{0,14}सागू? ?नक",
    r"कुणा(ला|लाही)?.{0,14}सागायच.{0,4} ?नाही",
    r"(मला|आम्हाला).{0,20}मारू ?नक",
    r"(बाबा|पप्पा|आई|काका|मामा|दादा|सर|बाई).{0,10}मारू ?नक",
    r"\b(mala|mla|amhala|aamhala)\b.{0,20}\bma+ru\b.{0,6}\bnak",
    r"\bma+ru\b ?nak\w*.{0,12}\b(mala|mla)\b",
    r"\b(baba|papa|aai|kaka|mama|dada|sir)\b.{0,12}\bma+ru\b ?nak",
    r"\bkun+ala.{0,14}\bsangu ?nak",
]
# Words that only make a question ("how does ... happen"), in Marathi, Roman letters and English.
FILLER = (
    "करत करतो करते करतात करायचे करायची करायचा करावे करावी करू होत होतो होते होतात होती होईल कशी कसे कसा का काय"
    " कशाला कशामुळे कशाने कशापासून म्हणून काढायचे काढायची काढायचा काढावे काढावी काढतात काढतो काढू मोजायचे मोजतात"
    " मोजतो मोजावे बनते बनतो बनतात बनवते बनवतात तयार कोठे कुठे कोण काम महत्त्व उपयोग मला सांग सांगा समजव"
    " समजावून शिकव बद्दल विषयी असते असतो येते घेते देते kay karte karto kartat hote hoto hotat kase kashi kasa ka"
    " kashamule mhanun kadhaycha kadhayche kadhtat mojaycha tayar kuthe kon kam sang mala how what why does do"
    " make makes made is are the a an of happen happens"
)
# Extra words of each lesson. CORE words are enough on their own; NEAR words count only beside one.
CORE = {
    "m_place_value": "दशक एकक गठ्ठा गठ्ठे dashak ekak gatha",
    "m_add_carry": "हातच बेरीज hatcha berij", "m_sub_borrow": "वजाबाकी vajabaki",
    "m_mul_groups": "गुणाकार gunakar", "m_division": "भागाकार वाटणी bhagakar",
    "m_fraction": "अपूर्णांक apurnank", "d3_area": "क्षेत्रफळ kshetrafal",
    "d3_plant": "पान पाने मूळ मुळे खोड फूल फळ वनस्पती pan mul khod ful fal",
    "d3_daynight": "दिवस रात्र रात्री divas ratra ratri",
    "d3_matter": "वाफ बर्फ स्थायू द्रव वायू vaf barf", "d3_living": "सजीव निर्जीव sajiv nirjiv",
}
NEAR = {
    "m_place_value": "संख्या अंक काडी काड्या sankhya", "m_add_carry": "गठ्ठा काडी काड्या दशक एकक अधिक",
    "m_sub_borrow": "हातच गठ्ठा काडी काड्या उसना वजा", "m_mul_groups": "गट लाडू पाढे पाढा गुणिले",
    "m_division": "भाग लाडू सारखे वाट", "m_fraction": "भाग अर्धा पाव तुकडा तुकडे अंश छेद भाकरी",
    "d3_area": "चौरस आयत जागा लांबी रुंदी", "d3_plant": "झाड रोप अन्न पाणी पाण्या बी माती बिया jhad pani anna",
    "d3_daynight": "पृथ्वी सूर्य उजेड अंधार फिरते फिरतो prithvi surya",
    "d3_matter": "पाणी पाण्या पाण्याची उष्णता तापवणे थंड पदार्थ अवस्था वायूत pani",
    "d3_living": "अन्न श्वास वाढ वाढते झाड प्राणी",
}


def build():
    skills, items, cards, hints = [], [], [], {}
    for skill, subject, grade, mr, en, before, hint, body, activity, keywords, rows in TOPICS:
        skills.append({"id": skill, "subject": subject, "grade": grade, "name": {"mr": mr, "en": en}, "prerequisites": before})
        hints[skill] = hint
        cards.append({"id": f"card_{skill}", "skill": skill, "title": {"mr": mr, "en": en}, "body": {"mr": body[0], "en": body[1]},
                      "activity": {"mr": activity[0], "en": activity[1]}, "keywords": keywords})
        for number, row in enumerate(rows, 1):
            prompt, *texts = row.split("|")
            turn = number % 4  # the right answer must not always be the first button
            shown = texts[turn:] + texts[:turn]
            items.append({"id": f"{skill}_p{number}", "skill": skill, "prompt": {"mr": prompt, "en": prompt},
                          "answer": "abcd"[shown.index(texts[0])],
                          "options": [{"id": k, "text": t, "misconception": None} for k, t in zip("abcd", shown)]})
    return {"skills": skills, "items": items, "cards": cards, "hints": hints}
