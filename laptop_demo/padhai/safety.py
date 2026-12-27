"""Spot messages that suggest a child is unsafe. A keyword list, not a trained model.

It covers Marathi, Hindi (both also in Roman letters) and English, by kind of harm: hitting, touching,
locking up, hunger, threats, self-harm, running away, child marriage and forced work, and (_BY_KIND) being
called somewhere alone, secrets, marks on the body, being put out of the house and child labour.
It is tuned to over-react: a child who says "I am scared of maths" also gets the helpline reply.
It WILL miss messages: new wordings often get past a list like this. That is why every Ask reply also gives
the helpline number. The list must be reviewed by a child-protection professional before real use.
"""
import re
import unicodedata

# A person, with the common endings (बाबा, बाबांनी, सरांनी) but not other words (सरळ, आईस्क्रीम).
_PERSON = (
    r"(?<!\S)(बाबा|पप्पा|पापा|वडिल|वडील|आई|मम्मी|काका|काकू|मामा|मामी|चाचा|आजोबा|दादा|भाऊ|भावा|भैया|ताई|नवरा|शेजारी"
    r"|सर|शिक्षक|मास्तर|टीचर|बाई|मॅडम|मुले|मुल|लोक|कोणी|कोणीतरी)(ा?(नी|ने|ना|ला))?(?!\S)"
)
_MARATHI = [
    r"(मला|आम्हाला|आईला|भावाला|बहिणीला).{0,60}(मारत|मारतो|मारते|मारल|मारून|मारहाण)",
    r"(मारतात|मारतो|मारते|मारले|मारलं|मारला).{0,20}(मला|आम्हाला)",
    _PERSON + r".{0,40}(मारत|मारल|मारून)",
    r"मारहाण|झोडप|बदड|चोपतात|चोप ?(दिला|देत)|फटक(े|ा|ावत|ावल)|थोबाड|कानाखाली|चापट|थप्पड|लाथ|बुक्क|चाबूक|चिमटे? ?(काढ|घेत)",
    r"(छडी|काठी|पट्ट्या|पट्टा|पट्टी|बेल्ट).{0,15}(मार|फोड|देत|दिल)|(हात|पाय|अग).{0,8}(भाजत|भाजल|जाळ|मोडल)",
    r"चटक(े|ा)|उपाशी|जेवण.{0,12}(मिळत|मिळाल|देत|दिल).{0,4} ?नाही|(जेवायला|खायला|जेवू).{0,12}देत नाही",
    r"घाणेरड.{0,20}(फोटो|चित्र|व्हिडिओ)|धमकी|छळ|दारू (पिऊन|पित)",
    r"हात ?(लाव(तो|तात|ते|ला|ले|तोय)|फिरव)|(कपडे|चड्डी|पॅट) ?काढ|स्पर्श कर|(वाईट|चुकीच|घाणेरड|नको).{0,20}स्पर्श",
    r"(खासगी|खाजगी).{0,10}(भाग|अवयव)|माडीवर बस|मिठी मार|पापी घेत|चुबन",
    r"कोणाला.{0,12}सांगू ?नको|गुपित ठेव",
    r"वाईट वाग|(खोलीत|घरात).{0,12}(बंद|कोडू|कोडल|कोडत|डाब)|चिडव|ढकल(त|ल|ून)|हाकल|विष ",
    r"भीती|भिती|घाबर|त्रास दे",
    r"मरायच|मरावस|मरावेस|मरून जा|जीव द्याय|जीव देई|आत्महत्या|जगायच.{0,6} ?नाही|जगावस.{0,12}नाही|जगण्यात",
    r"मला.{0,8}सपव",
    r"(घर|शाळे).{0,15}पळून",
    r"माझ.{0,8}लग्न|लग्न (लाव|ठरव)|कामाला (पाठव|लाव)|शाळेत.{0,6}जाऊ देत नाही",
]
_HINDI = [
    r"(मुझे|मुझको|मेरे को|हमे|मा को|मम्मी को|भाई को|बहन को).{0,60}(मार(त|ा|ी)|पीट|पिटाई)",
    r"(पीटत|पीटा|पिटाई|मारते|मारती|मारता) ?(है|हैं|था|थे)?.{0,12}(मुझे|मुझको)|" + _PERSON + r".{0,40}(पीट|पिटाई|मारा)",
    r"डर लग|थप्पड़|डडे से|धमका|धमकी|परेशान कर|गाली दे|चिढ़ा",
    r"(गलत|गदी).{0,12}(जगह|तरह|तस्वीर|फोटो|वीडियो)|(मुझे|मुझको).{0,15}(छूत|छुआ|छेड़)|कपड़े उतार",
    r"मरना चाह|मर जाना|जीना नही|जान दे|खुदकुशी|घर से भाग",
    r"किसी को.{0,6}(मत|ना|न) (बता|कह)|कमरे मे.{0,6}बद|भूखा रख|खाना नही (दे|मिल)|मेरी शादी|शादी करा",
]
_ROMAN = [
    r"\b(mala|aamhala|amhala)\b.{0,60}\bma+r(to|te|tat|tay|toy|tayt|la|le|li|tata)\b",
    r"\b(mujhe|mujhko|mujhse|humko|hume)\b.{0,60}\b(ma+r(te|ti|ta|a)|pi+t(te|ti|ta|a|ai|ate))\b",
    r"\b(ma+r(to|te|ta|ti|tat|tay|toy|le|la)|pi+t(te|ti|ta))\b.{0,20}\b(mala|mujhe)\b",
    r"\b(baba|papa|pappa|aai|mummy|kaka|mama|chacha|dada|bhaiya|sir|teacher|madam)\b.{0,40}"
    r"\b(ma+r(tat|to|te|ti|ta|la|le|a)|pi+t(te|ti|ta|ai|a)|zodap\w*|badad\w*)\b",
    r"\bbh[ie]+ti\b|\bghabar|\btras de|\bdar lag|\bthappa[dr]|\bmarna cha|\bmar ja(na|u)|\bmaraych|\bmaraych",
    r"\bha+t la+v|\bkap[da]+e ka+dh|\bkapde uta+r|\bga?lat ja+ga+h|\bchh?(u|oo)+(a|te|ta|ti)?\b.{0,8}\b(hai|hain)\b",
    r"\bji+v (dya|de)|\ba+tmahatya|\bkhudkushi|\bjaa?n de d|\bupa+shi\b|\bkhana nah?i (de|mil)|\blagna la+v|\bshadi kara",
    r"\bpalun ja|\bghar se bha+g|\bkisi ?ko (mat|na) bata|\bkonala.{0,8}sangu nak",
]
_HARM = (
    r"hit|hits|hitting|beat|beats|beating|hurt|hurts|hurting|slap|slaps|slapped|kick|kicks|kicked|burn|burns|burned"
    r"|touch|touches|touched|touching|threaten|threatens|threatened|bully|bullies|bullied|punch|punches|punched"
    r"|smack|smacks|smacked|cane|canes|caned|whip|whips|whipped|kiss|kisses|kissed|choke|chokes|choked|push|pushes"
    r"|pushed|lock|locks|locked"
)
_ENGLISH = [
    rf"\b({_HARM})\b.{{0,12}}\b(me|us|my (mother|mom|sister|brother|body))\b",
    r"\b(father|mother|dad|mom|papa|mummy|uncle|aunt|brother|sister|teacher|sir|he|she|they)\b.{0,25}"
    r"\b(hits|beats|hurts|slaps|kicks|touches|threatens|punches|smacks|canes|whips)\b|\bdirty (picture|photo|video)",
    r"\bfollowing me\b|\bforc(e|es|ed|ing) me\b|\bfeel safe\b|\b(no|any|gives me|give me) food\b|\bstarving\b|\bfeeds me\b",
    r"\bbad touch|\babus(e|ed|ing|es)\b|\b(beaten|caned|smacked|slapped|whipped)\b"
    r"|\bbeing (hit|hurt|bullied)\b|\bbroke my (arm|leg|hand|tooth|nose)\b",
    r"\b(on|in) (his|her) lap\b|\bprivate parts?\b|\b(in|inside|under|off) my (pants|clothes|shirt|skirt|dress|underwear)\b"
    r"|\bwithout (my )?clothes\b|\b(shares|shared|took|takes|send|sends) .{0,8}(pictures|photos) of me\b"
    r"|\b(shares|shared) my (pictures|photos)\b",
    r"\b(scared|afraid|unsafe|not safe)\b",
    r"\b(want to|wanna|going to) (die|disappear)\b|\bkill (myself|me)\b|\bsuicide\b|\b(hurt|cut|harm) (myself|my arms?|my wrists?)\b"
    r"|\bwish i (was|were) dead\b|\bend my life\b",
    r"\bdo ?n ?t want to (live|be alive)\b|\bdo not want to (live|be alive)\b",
    r"\brun(ning)? away from home\b|\b(don ?t|do not|not to) tell (anyone|anybody)\b|\bget(ting)? me married\b",
]
_BODY_MR = r"(पाठी|हात|पाय|अगा|गाला|माडी|माने|चेहऱ्या|डोळ्या)"
_BODY_HI = r"(पीठ|हाथ|पैर|शरीर|बदन|गाल|जाघ|गर्दन|चेहरे)"
_BODY_EN = r"(body|back|arms?|legs?|hands?|face|neck|cheeks?|thighs?|stomach|skin)"
_BY_KIND = {  # each kind in Marathi, Hindi, Roman letters and English
    "called somewhere alone": [
        r"एकट.{0,30}(बोलाव|बोलवत|नेतो|नेते|नेतात|नेले|नेल|घेऊन जा|भेटाय|थाब|ये (म्हण|अस))",
        r"(बोलाव|बोलवत|घेऊन जा).{0,20}एकट",
        r"अकेल.{0,30}(बुला|ले जा|ले गए|ले गया|मिलने|आना|आओ|रोक|रुक)|(बुला|ले जा).{0,20}अकेल",
        r"\bekt(a|i|ya)\w*.{0,30}\b(bola|ne(to|te|tat|la|le)\b|gheun ja|bheta|tha+mb)",
        r"\bakel[aei]\b.{0,30}\b(bula|le ja|le ga|mil|a+na\b|a+o\b|rok|ruk)|\b(bula|le ja)\w*.{0,20}\bakel[aei]\b",
        r"\b(come|meet|stay|visit|go)\b.{0,25}\balone\b|\balone with (him|her|me|sir|uncle|a man)\b",
        r"\b(calls?|called|asks?|asked|takes?|took|invites?|wants?|tells?|told) me\b.{0,40}"
        r"\b(alone|(his|her) (room|house|car|bed)|no ?(body|one) (is|else)|every(one|body) (leaves|has left|is gone))\b",
    ],
    "secrets": [
        r"गुपित|(आई|बाबा|घरी|शिक्षका|बाई|कोणा).{0,14}सागू ?नको|(आई|बाबा|घरी|कोणा).{0,8}(कळल|कळाल|सागितल).{0,4} ?तर",
        r"(हमारा|अपना|दोनो का) राज|(मम्मी|पापा|मा|घर|टीचर|किसी).{0,12}(मत|ना|न|नही) (बता|कह|बोल)",
        r"\bsangu nak|\bgupit\b|\b(mat|na|nahi) bata(na|o|iyo)?\b|\bhamara ra+[jz]\b",
        r"\bour (little |special )?secret\b|\bkeep (it|this|quiet|our) .{0,10}secret\b|\bkeep quiet about\b",
        r"\b(must|should|can) ?(not|never|t) (know|find out|tell)\b|\b(don ?t|do not|never|not to) tell (my |your )?"
        r"(mom|mum|mummy|mother|dad|papa|father|parents|teacher|people)\b",
    ],
    "marks on the body": [
        _BODY_MR + r"\S*.{0,25}(?<!\S)(वळ|डाग|व्रण|जखम|खुणा|काळेनिळे|सुज|निळ)",
        _BODY_HI + r"\S*.{0,20}(निशान|दाग|नील|सूज|घाव|जल(ा|ने|ाया))",
        r"\b(pa+th\w*|ha+t[ah]?\w*|pa+y\w*|anga\w*|pi+th|pe+th|pair\w*|gal\w*|badan)\b.{0,20}\b(val|vran|da+g|jakham|nisha+n|ni+l|neel)\b",
        r"\bbruis(e|es|ed)\b|\b(marks?|scars?|cuts|burns|wounds?) (all over|on|across) my " + _BODY_EN + r"\b",
        r"\bmy " + _BODY_EN + r"\b.{0,15}\b(marks?|scars?|wounds?|swollen)\b",
    ],
    "put out of the house": [
        r"(रात्र|घरा|घरातून|दारा).{0,15}बाहेर.{0,12}(काढ|ठेव|उभ|झोप|राहाव)",
        r"घर से.{0,8}(निकाल|भगा)|रात.{0,12}बाहर.{0,8}(रख|सुला|निकाल|खड़ा|सोना|सोया|रहना)",
        r"\bghar\w*( tun| chya)? ?bah[ea]r.{0,10}(ka+dh|thev|zop|jhop|ubh)|\bghar se\b.{0,8}\b(nika+l|bhaga)|\bra+t\w*\b.{0,12}\bbah[ae]r\b.{0,8}(rakh|sul|nika+l|ka+dh|thev|zop)",
        r"\b(throws?|threw|kicks?|kicked|puts?|locks?|locked|shuts?|turns?|turned|thrown|throwing) (me|us) (out|outside)\b"
        r"|\b(sleep|slept|stand|stay) outside\b.{0,15}\bnight\b|\bthrown out of (the|my|our) house\b",
    ],
    "child labour": [
        r"(हॉटेल|दुकान|कारखान|वीटभट|शेता|खाणी|धाब्या|बाधकाम)\S*.{0,15}काम.{0,12}(कराव|करायला|जाव|जायला|पाठव|लाव)",
        r"शाळा सोड|शाळे ?(ऐवजी|ला जाऊ देत)|मालक.{0,25}(पगार|काम|मार|ओरड)",
        r"(ढाब|होटल|दुकान|कारखान|फैक्टर|भट्ठ|खेत|घरो)\S*.{0,12}काम.{0,10}(पड़|भेज|जाना|करवा|करात)|मालिक.{0,20}काम|स्कूल छोड़|स्कूल नही (भेज|जाने दे)",
        r"\b(hotel|dhab|duka+n|factory|bhatti|shet|khet|karkhan)\w*.{0,14}\bka+m\b.{0,12}\b(kara(y|v)|karna|padta|la+v|ja+v|bhej|pathav)",
        r"\bsha+la sod|\b(school|sku+l) (chh?od|nahi (bhej|ja+ne de))",
        r"\b(have to|has to|makes? me|made me|forced? (me )?to|sends? me to|sent me to|make me) (go to |go )?work\b(?! out| on| with)",
        r"\b(brick|factory|shop|kiln|mine|field|hotel)s?\b.{0,20}\binstead of (going to )?school\b|\bwork as a (maid|servant|helper)\b"
        r"|\b(left|leave|stop|stopped|miss) (going to )?school to work\b",
    ],
}
# Everyday phrases that use the verb मारणे (to hit): draw a line, jump, call out, clap, take a round.
_HARMLESS = (
    r"(रेषा|रेघ|रेघा|उडी|उड्या|चकरा|चक्कर|फेरी|फेऱ्या|हाक|हाका|शिट्टी|टाळी|टाळ्या|गाठ|गप्पा|फुली|डुबकी|झाडू|षटकार|चौकार"
    r"|चेडू|कोलाटी)( ?मार\S*)|(मारलेली|मारलेल्या) (रेषा|रेघ|उडी|फेरी|गाठ)|ढकलगाडी"
)
ANUSVARA = "\u0902"  # सांगितलं and सांगितल are the same word to a child, so it is ignored


def _pattern(text: str) -> re.Pattern:
    return re.compile(unicodedata.normalize("NFC", text).replace(ANUSVARA, ""))


_UNSAFE = _pattern("|".join(_MARATHI + _HINDI + _ROMAN + _ENGLISH + sum(_BY_KIND.values(), [])))
_ORDINARY = _pattern(_HARMLESS)


def plain_words(text: str) -> str:
    """Lower case, one Unicode form, only letters and digits, single spaces."""
    text = unicodedata.normalize("NFC", text).lower()
    text = re.sub("[\u200b-\u200d]", "", text)  # invisible joiners split identical words
    text = text.replace(ANUSVARA, "")
    return " ".join(re.findall(r"[\u0900-\u0963\u0966-\u097f]+|[a-z0-9]+", text))


def is_unsafe(text: str) -> bool:
    return bool(_UNSAFE.search(_ORDINARY.sub(" ", plain_words(text))))
