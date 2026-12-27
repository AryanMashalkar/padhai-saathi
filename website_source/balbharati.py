"""Original Marathi maths practice mapped to Balbharati Std 3-5 chapters (chapter names and book pages from
the contents pages). No textbook text or exercise is copied. Drafts until a teacher reviews them."""
import random
from math import gcd

D = str.maketrans("0123456789", "०१२३४५६७८९")
def n(x): return str(x).translate(D).replace("-", "−") if isinstance(x, int) else str(x).translate(D)

R = random.Random(5)
def ri(a, b): return R.randint(a, b)

def num(q, ans, wrong, hint, check=None, fmt=n):
    """Numeric question. `check` is an independent expression the tests evaluate."""
    opts = [ans]
    for w in wrong:
        if (w >= 0 or ans < 0) and w not in opts and len(opts) < 4:
            opts.append(w)
    step = 1
    while len(opts) < 4:
        for w in (ans + step, ans - step):
            if (w >= 0 or ans < 0) and w not in opts and len(opts) < 4:
                opts.append(w)
        step += 1
    return {"q": q, "a": fmt(ans), "o": [fmt(o) for o in opts], "h": hint, "check": check, "val": ans}

def txt(q, ans, wrong, hint):
    return {"q": q, "a": ans, "o": [ans, *wrong], "h": hint, "check": None, "val": None}

def add(lo, hi, cap):
    while True:
        a, b = ri(lo, hi), ri(lo, hi)
        if a + b <= cap and a % 10 + b % 10 >= 10: break
    return num(f"{n(a)} + {n(b)} = ?", a + b, [a + b - 10, a + b + 10, a + b - 100], "आधी एकक मिळव. दहा झाले तर हातचा घे.", f"{a}+{b}")

def sub(lo, hi):
    while True:
        a, b = ri(lo, hi), ri(lo, hi)
        if a > b and a % 10 < b % 10: break
    return num(f"{n(a)} − {n(b)} = ?", a - b, [a - b + 10, a - b - 10, a - b + 100], "एकक कमी पडले तर एक दशक सोडव.", f"{a}-{b}")

def mul(a, b):
    return num(f"{n(a)} × {n(b)} = ?", a * b, [a * b + a, a * b - a, a * b + 10], f"{n(b)} चे दशक आणि एकक वेगळे करून गुणाकार कर.", f"{a}*{b}")

def div(d, qlo, qhi):
    q = ri(qlo, qhi); a = d * q
    return num(f"{n(a)} ÷ {n(d)} = ?", q, [q + 1, q - 1, q + 10], f"{n(d)} च्या पाढ्याचा वापर कर.", f"{a}//{d}")

def rem(d, qlo, qhi):
    q, r = ri(qlo, qhi), ri(1, d - 1); a = d * q + r
    return num(f"{n(a)} ला {n(d)} ने भागल्यास बाकी किती?", r, [0, r + 1, r - 1, d], "बाकी नेहमी भाजकापेक्षा लहान असते.", f"{a}%{d}")

PLACE = ["एकक", "दशक", "शतक", "हजार", "दशहजार", "लक्ष"]
def place(digits):
    while True:
        x = ri(10 ** (digits - 1), 10 ** digits - 1)
        s = str(x)
        i = ri(1, digits - 1); d = int(s[-1 - i])
        if d and s.count(str(d)) == 1: break
    v = d * 10 ** i
    return num(f"{n(x)} या संख्येत {n(d)} ची स्थानिक किंमत किती?", v, [d, d * 10 ** (i - 1), d * 10 ** (i + 1)], f"{n(d)} कोणत्या स्थानावर आहे ते पाहा.", f"{d}*10**{i}")

def expanded(digits):
    while True:
        s = [str(ri(1, 9)) for _ in range(digits)]
        x = int("".join(s))
        if len(set(s)) == digits: break
    parts = " + ".join(n(int(c) * 10 ** (digits - 1 - i)) for i, c in enumerate(s))
    return num(f"{parts} = ?", x, [int("".join(s[::-1])), int(s[1] + s[0] + "".join(s[2:])), x + 10], "प्रत्येक स्थानाचा अंक क्रमाने लिहा.", parts.translate(str.maketrans("०१२३४५६७८९", "0123456789")))

def biggest(digits, small=False):
    ds = R.sample(range(1, 10), digits)
    best = int("".join(map(str, sorted(ds, reverse=not small))))
    other = int("".join(map(str, sorted(ds, reverse=small))))
    word = "लहानात लहान" if small else "मोठ्यात मोठी"
    return num(f"{', '.join(n(d) for d in ds)} हे अंक प्रत्येकी एकदाच वापरून {word} संख्या कोणती?", best,
               [other, int("".join(map(str, ds))), int("".join(map(str, ds[::-1])))],
               "सर्वात डावीकडच्या स्थानासाठी अंक आधी निवड.", f"{'min' if small else 'max'}(int(''.join(p)) for p in __import__('itertools').permutations('{''.join(map(str, ds))}'))")

def compare(digits):
    base = R.sample(range(10 ** (digits - 1), 10 ** digits), 4)
    return num("यांपैकी सर्वात मोठी संख्या कोणती?", max(base), [b for b in base if b != max(base)], "आधी सर्वात डावीकडचा अंक तुलना कर.", f"max({base})")

def word_add(cap, lo):
    a = ri(lo, cap // 2); b = ri(lo, cap - a)
    return num(f"एका शाळेच्या ग्रंथालयात {n(a)} गोष्टींची आणि {n(b)} इतर पुस्तके आहेत. एकूण पुस्तके किती?", a + b, [abs(a - b), a + b - 10, a + b + 100], "एकूण काढण्यासाठी बेरीज कर.", f"{a}+{b}")

def word_sub(lo, hi):
    a = ri(lo + 50, hi); b = ri(lo, a - 20)
    return num(f"एका दुकानात {n(a)} वह्या होत्या. त्यांपैकी {n(b)} विकल्या. किती उरल्या?", a - b, [a + b, a - b + 10, a - b - 10], "विकल्यावर संख्या कमी होते, म्हणून वजाबाकी कर.", f"{a}-{b}")

def conv(big, small, k, lo=2, hi=9, extra=False):
    a = ri(lo, hi); b = ri(1, k // 10 - 1) * (10 if k >= 100 else 1) if extra else 0
    q = f"{n(a)} {big}" + (f" {n(b)} {small}" if extra else "") + f" = किती {small}?"
    v = a * k + b
    return num(q, v, [a * k // 10 + b, a + b, a * k * 10 + b], f"१ {big} = {n(k)} {small}.", f"{a}*{k}+{b}")

def fraction_of(dens, total_hi):
    d = R.choice(dens); q = ri(2, total_hi // d); t = q * d
    name = {2: "निम्मे (१/२)", 4: "पाव (१/४)", 3: "१/३", 5: "१/५", 6: "१/६"}[d]
    return num(f"{n(t)} आंब्यांचे {name} म्हणजे किती आंबे?", q, [t - q, d, q * 2], f"{n(t)} चे {n(d)} समान भाग कर.", f"{t}//{d}")

def shade():
    d = ri(3, 8); k = ri(1, d - 1)
    f = lambda a, b: f"{n(a)}/{n(b)}"
    wrong = [w for w in [f(d - k, d), f(k, d + 1), f(d, k), f(k + 1, d)] if w != f(k, d)]
    return txt(f"एका भाकरीचे {n(d)} समान तुकडे केले. त्यांपैकी {n(k)} खाल्ले. किती भाग खाल्ला?", f(k, d), list(dict.fromkeys(wrong))[:3], "खाल्लेले तुकडे वर आणि एकूण तुकडे खाली लिहा.")

def same_den(op="+"):
    d = ri(5, 9)
    a = ri(1, d - 2); b = ri(1, d - 1 - a)
    if op == "-": a, b = a + b, a
    r = a + b if op == "+" else a - b
    f = lambda x, y: f"{n(x)}/{n(y)}"
    wrong = [f(r, 2 * d), f(r + 1, d), f(r, d + 1), f(a, d)]
    return txt(f"{f(a, d)} {'+' if op == '+' else '−'} {f(b, d)} = ?", f(r, d), [w for w in dict.fromkeys(wrong) if w != f(r, d)][:3], "छेद सारखे असतील तर फक्त अंशांवर क्रिया कर.")

def rupees_data(k):
    names = ["आंबा", "केळी", "पेरू", "चिकू"]
    vals = R.sample(range(2, 10), 4)
    table = ", ".join(f"{a}: {n(v * k)}" for a, v in zip(names, vals))
    i, j = vals.index(max(vals)), vals.index(min(vals))
    kind = R.choice(["max", "total", "diff"])
    if kind == "max":
        return txt(f"आवडते फळ (मुले): {table}. सर्वात जास्त मुलांना कोणते फळ आवडते?", names[i], [x for x in names if x != names[i]], "सर्वात मोठी संख्या शोधा.")
    if kind == "total":
        t = sum(vals) * k
        return num(f"आवडते फळ (मुले): {table}. एकूण मुले किती?", t, [t - k, t + k, max(vals) * k], "सगळ्या संख्या मिळवा.", "+".join(str(v * k) for v in vals))
    df = (max(vals) - min(vals)) * k
    return num(f"आवडते फळ (मुले): {table}. {names[i]} आवडणारी मुले {names[j]}पेक्षा कितीने जास्त?", df, [max(vals) * k, (max(vals) + min(vals)) * k, df + k], "मोठ्या संख्येतून लहान वजा करा.", f"{max(vals)*k}-{min(vals)*k}")

def picto(scale):
    k = ri(3, 9)
    return num(f"चित्रालेखात १ चित्र = {n(scale)} झाडे. {n(k)} चित्रे म्हणजे किती झाडे?", k * scale, [k, k + scale, k * scale + scale], "चित्रांची संख्या × प्रमाण.", f"{k}*{scale}")

def pattern(step_lo, step_hi, start_hi):
    s, d = ri(1, start_hi), ri(step_lo, step_hi)
    seq = ", ".join(n(s + i * d) for i in range(4))
    return num(f"पुढची संख्या ओळखा: {seq}, __", s + 4 * d, [s + 3 * d + 1, s + 5 * d, s + 4 * d - 1], "दोन शेजारच्या संख्यांमधील फरक पाहा.", f"{s}+4*{d}")

SHAPES = [("त्रिकोणाला", 3), ("चौरसाला", 4), ("आयताला", 4), ("पंचकोनाला", 5), ("षट्कोनाला", 6), ("अष्टकोनाला", 8)]
def corners(i):
    name, k = SHAPES[i % len(SHAPES)]
    w = R.choice(["बाजू", "कोपरे"])
    return num(f"{name} किती {w} असतात?", k, [k - 1, k + 1, k + 2], "आकार काढून मोजा.", str(k))

def angle_kind(deg):
    ans = "काटकोन" if deg == 90 else "लघुकोन" if deg < 90 else "विशालकोन"
    wrong = [x for x in ["लघुकोन", "काटकोन", "विशालकोन", "सरळ कोन"] if x != ans]
    return txt(f"{n(deg)}° मापाचा कोन कोणत्या प्रकारचा?", ans, wrong, "९०° म्हणजे काटकोन. त्यापेक्षा लहान की मोठा?")

def clock_min():
    h, m = ri(2, 5), R.choice([10, 15, 20, 30, 45])
    v = h * 60 + m
    return num(f"{n(h)} तास {n(m)} मिनिटे = किती मिनिटे?", v, [h * 100 + m, h + m, v - 60], "१ तास = ६० मिनिटे.", f"{h}*60+{m}")

def quarter_clock(i):
    h = ri(2, 11)
    word, mm, other = [("सव्वा", "15", ["45", "30", "00"]), ("साडे", "30", ["15", "45", "00"]), ("पावणे", "45", ["15", "30", "00"])][i % 3]
    hh = h - 1 if word == "पावणे" else h
    t = lambda a, b: f"{n(a)}:{n(b)}"
    wrong = [t(h, other[0]), t(h, other[1]), t(hh, other[2])]
    return txt(f"घड्याळात '{word} {n(h)}' वाजले म्हणजे किती?", t(hh, mm), wrong, "सव्वा = १५ मिनिटे पुढे, साडे = ३०, पावणे = १५ मिनिटे कमी.")

MONTHS = [("जानेवारी", 31), ("एप्रिल", 30), ("जून", 30), ("ऑगस्ट", 31), ("सप्टेंबर", 30), ("डिसेंबर", 31)]
def month(i):
    m, d = MONTHS[i % len(MONTHS)]
    return num(f"{m} महिन्यात किती दिवस असतात?", d, [31 if d == 30 else 30, 28, 29], "महिने मुठीवर मोजून पाहा.", str(d))

def liquid_parts(i):
    word, v = [("अर्धा", 500), ("पाव", 250), ("पाऊण", 750)][i % 3]
    return num(f"{word} लीटर म्हणजे किती मिलिलीटर?", v, [x for x in (500, 250, 750, 100) if x != v], "१ लीटर = १००० मिलिलीटर.", str(v))

def perim_rect(square=False):
    l, b = ri(5, 20), ri(2, 9)
    if square:
        return num(f"बाजू {n(l)} सेमी असलेल्या चौरसाची परिमिती किती सेमी?", 4 * l, [l * l, 2 * l, 4 + l], "चारही बाजूंची बेरीज करा.", f"4*{l}")
    return num(f"{n(l)} सेमी लांब व {n(b)} सेमी रुंद आयताची परिमिती किती सेमी?", 2 * (l + b), [l * b, l + b, 2 * l + b], "सगळ्या चार बाजू मिळवा.", f"2*({l}+{b})")

def area_rect(square=False):
    l, b = ri(5, 20), ri(2, 9)
    if square: b = l
    q = f"बाजू {n(l)} मीटर असलेल्या चौरसाचे क्षेत्रफळ किती चौरस मीटर?" if square else f"{n(l)} मीटर लांब व {n(b)} मीटर रुंद आयताचे क्षेत्रफळ किती चौरस मीटर?"
    return num(q, l * b, [2 * (l + b), l + b, l * b + l], "क्षेत्रफळ = लांबी × रुंदी.", f"{l}*{b}")

def unit_squares():
    r, c = ri(3, 6), ri(4, 8)
    return num(f"एका आकृतीत १ सेमी बाजूचे चौरस {n(r)} ओळींत, प्रत्येक ओळीत {n(c)} असे आहेत. क्षेत्रफळ किती चौरस सेमी?", r * c, [2 * (r + c), r + c, r * c - c], "सगळे चौरस मोजा.", f"{r}*{c}")

def roman(x):
    out = ""
    for v, s in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while x >= v: out += s; x -= v
    return out
def roman_q(i):
    x = [4, 9, 14, 16, 19, 8, 12, 17][i % 8]
    if i % 2:
        return num(f"{roman(x)} म्हणजे कोणती संख्या?", x, [x + 2, x - 2, x + 1], "I आधी आला तर वजा, नंतर आला तर मिळवा.", str(x))
    wrong = [w for w in dict.fromkeys([roman(x + 1), roman(x - 1), roman(x + 2), roman(x + 5)]) if w != roman(x)]
    return txt(f"{n(x)} साठी रोमन संख्याचिन्ह कोणते?", roman(x), wrong[:3], "I = १, V = ५, X = १०.")

def circle(i):
    r = ri(3, 15)
    if i % 2:
        return num(f"वर्तुळाचा व्यास {n(2*r)} सेमी आहे. त्रिज्या किती सेमी?", r, [2 * r, 4 * r, r + 2], "त्रिज्या व्यासाच्या निम्मी असते.", f"{2*r}//2")
    return num(f"वर्तुळाची त्रिज्या {n(r)} सेमी आहे. व्यास किती सेमी?", 2 * r, [r, 3 * r, r + 2], "व्यास = २ × त्रिज्या.", f"2*{r}")

def prime_q(i):
    p = R.choice([7, 11, 13, 17, 19, 23, 29, 31])
    return num("यांपैकी मूळ संख्या कोणती?", p, R.sample([9, 15, 21, 25, 27, 33, 35, 39], 3), "फक्त १ आणि स्वतः विभाजक असलेली संख्या मूळ.", str(p))
def divisible(i):
    k = [2, 5, 10][i % 3]
    good = ri(11, 90) * k
    pool = [x for x in range(101, 999) if x % k]
    return num(f"यांपैकी {n(k)} ने निःशेष भाग जाणारी संख्या कोणती?", good, R.sample(pool, 3), "एककस्थानचा अंक पाहा.", str(good))
def hcf_factors(i):
    x = [12, 16, 18, 20, 28, 45][i % 6]
    c = sum(1 for k in range(1, x + 1) if x % k == 0)
    return num(f"{n(x)} ला एकूण किती विभाजक आहेत?", c, [c - 1, c + 1, c - 2], "१ पासून प्रत्येक संख्येने भाग जातो का पाहा.", f"sum({x}%k==0 for k in range(1,{x}+1))")

def equiv():
    a, b = R.choice([(1, 2), (1, 3), (2, 3), (3, 4), (1, 4), (2, 5)]); k = ri(2, 5)
    f = lambda x, y: f"{n(x)}/{n(y)}"
    return txt(f"{f(a, b)} चा सममूल्य अपूर्णांक कोणता?", f(a * k, b * k), [f(a + k, b + k), f(a * k, b), f(a, b * k)], "अंश आणि छेद दोघांना एकाच संख्येने गुणा.")
def unlike(sign):
    b = ri(2, 4); k = ri(2, 3); d = b * k
    while True:
        a, c = ri(1, b - 1), ri(1, d - 1)
        r = a * k + c if sign == "+" else a * k - c
        if 0 < r < d: break
    f = lambda x, y: f"{n(x)}/{n(y)}"
    wrong = [f(a + c if sign == "+" else abs(a - c) or 1, b + d), f(r, d + b), f(r + 1, d), f(c, d), f(r, b)]
    return txt(f"{f(a, b)} {'+' if sign == '+' else '−'} {f(c, d)} = ?", f(r, d), [w for w in dict.fromkeys(wrong) if w != f(r, d)][:3], "आधी छेद समान करा.")

def dec(x, places): return n(f"{x / 10 ** places:.{places}f}")
def dec_add(sign):
    a, b = ri(120, 990), ri(15, 110)
    v = a + b if sign == "+" else a - b
    q = f"{dec(a, 1)} {'+' if sign == '+' else '−'} {dec(b, 1)} = ?"
    return num(q, v, [v + 10, v - 10, v + 1], "दशांश चिन्हे एकाखाली एक लिहा.", f"{a}{sign}{b}", fmt=lambda x: dec(x, 1))
def dec_money():
    r, p = ri(3, 60), ri(1, 9) * 5 + 5
    v = r * 100 + p
    return num(f"{n(r)} रुपये {n(p)} पैसे दशांश अपूर्णांकात कसे लिहाल? (रुपये)", v, [r * 1000 + p, r * 10 + p // 10, p * 100 + r], "१ रुपया = १०० पैसे.", f"{r}*100+{p}", fmt=lambda x: dec(x, 2))
def dec_frac():
    k = ri(3, 97)
    if k % 10 == 0: k += 1
    return txt(f"{n(k)}/१०० हा अपूर्णांक दशांश रूपात लिहा.", dec(k, 2), [dec(k, 1), dec(k * 10, 1), dec(k, 3)], "छेद १०० असेल तर दशांश चिन्हानंतर दोन अंक.")

def clock24(i):
    h = ri(13, 23)
    return num(f"२४ तासांच्या घड्याळात {n(h)} वाजले म्हणजे दुपारी/रात्री किती?", h - 12, [h - 10, h - 11, h - 13], "१२ वजा करा.", f"{h}-12")
def min_sec():
    m, s = ri(2, 8), ri(5, 55)
    v = m * 60 + s
    return num(f"{n(m)} मिनिटे {n(s)} सेकंद = किती सेकंद?", v, [m * 100 + s, m + s, v - 60], "१ मिनिट = ६० सेकंद.", f"{m}*60+{s}")
def add_time():
    h1, m1, h2, m2 = ri(1, 4), ri(31, 55), ri(1, 3), ri(31, 55)
    total = (h1 + h2) * 60 + m1 + m2
    f = lambda t: f"{n(t // 60)} तास {n(t % 60)} मिनिटे"
    return num(f"{n(h1)} तास {n(m1)} मिनिटे + {n(h2)} तास {n(m2)} मिनिटे = ?", total, [total - 60, total + 40, total + 60], "६० मिनिटे झाली की १ तास घ्या.", f"({h1}+{h2})*60+{m1}+{m2}", fmt=f)

def square_tri(i):
    k = ri(4, 9)
    if i % 2:
        v = k * (k + 1) // 2
        return num(f"पहिल्या {n(k)} क्रमवार संख्यांची बेरीज (त्रिकोणी संख्या) किती?", v, [k * k, v - k, v + k], "१ + २ + ३ + ... अशी बेरीज करा.", f"sum(range(1,{k}+1))")
    return num(f"{n(k)} वी चौरस संख्या कोणती?", k * k, [2 * k, k * k + k, (k - 1) ** 2], "संख्येला त्याच संख्येने गुणा.", f"{k}**2")

def each(k, f): return [f(i) for i in range(k)]
def mix(*fs, k=4): return [f() for f in fs for _ in range(k)]

# (class, chapter number, chapter name as on the contents page, first book page, question makers)
CHAPTERS = [
 (3, 2, "संख्यांशी खेळू या", 7, lambda: mix(lambda: place(3), lambda: expanded(3), lambda: biggest(3), lambda: compare(3), k=3)),
 (3, 3, "बेरीज व वजाबाकी", 25, lambda: mix(lambda: add(115, 690, 999), lambda: sub(120, 990), lambda: word_add(999, 100), lambda: word_sub(100, 900), k=3)),
 (3, 4, "अपूर्णांक", 37, lambda: mix(shade, lambda: fraction_of([2, 4], 100), k=6)),
 (3, 5, "लांबी व वजन", 47, lambda: mix(lambda: conv("मीटर", "सेंटिमीटर", 100), lambda: conv("किलोग्रॅम", "ग्रॅम", 1000), lambda: conv("मीटर", "सेंटिमीटर", 100, extra=True), k=4)),
 (3, 6, "माहितीचे व्यवस्थापन", 54, lambda: mix(lambda: rupees_data(1), k=10)),
 (3, 8, "गुणाकार", 66, lambda: mix(lambda: mul(ri(3, 9), ri(3, 9)), lambda: mul(ri(12, 48), ri(3, 6)), lambda: mul(ri(3, 9), 10), k=4)),
 (3, 9, "भागाकार", 80, lambda: mix(lambda: div(ri(3, 9), 3, 9), lambda: div(ri(2, 6), 12, 98), lambda: rem(ri(3, 8), 4, 20), k=4)),
 (3, 10, "आकारांची गंमत भारी (द्विमितीय आकार)", 92, lambda: each(6, corners)),
 (3, 12, "आकारमान व धारकता", 107, lambda: each(3, liquid_parts) + [num(f"एका बादलीत १ लीटरची {n(k)} मापे पाणी मावते. बादलीची धारकता किती लीटर?", k, [k * 2, k + 2, k - 2], "प्रत्येक माप १ लीटर आहे.", str(k)) for k in (7, 12, 15)]),
 (3, 13, "कालमापन", 111, lambda: each(6, quarter_clock) + each(4, month)),
 (3, 14, "आकृतिबंध", 119, lambda: mix(lambda: pattern(2, 10, 40), k=10)),

 (4, 1, "संख्यांशी खेळू या", 1, lambda: mix(lambda: place(4), lambda: expanded(4), lambda: biggest(4), lambda: biggest(4, small=True), k=3)),
 (4, 2, "आकारांची गंमत भारी", 18, lambda: [angle_kind(d) for d in (35, 90, 120, 60, 150, 90, 20, 100)]),
 (4, 3, "बेरीज व वजाबाकी", 27, lambda: mix(lambda: add(1150, 6900, 9999), lambda: sub(1200, 9900), lambda: word_add(9999, 1000), lambda: word_sub(1000, 9000), k=3)),
 (4, 4, "अपूर्णांक", 37, lambda: mix(lambda: same_den("+"), lambda: same_den("-"), lambda: fraction_of([3, 4, 5, 6], 96), k=4)),
 (4, 5, "लांबी व वजन", 43, lambda: mix(lambda: conv("किलोमीटर", "मीटर", 1000, extra=True), lambda: conv("सेंटिमीटर", "मिलिमीटर", 10, 5, 40), lambda: conv("किलोग्रॅम", "ग्रॅम", 1000, extra=True), k=4)),
 (4, 6, "माहितीचे व्यवस्थापन", 57, lambda: mix(lambda: rupees_data(5), k=6) + mix(lambda: picto(10), k=4)),
 (4, 8, "गुणाकार", 68, lambda: mix(lambda: mul(ri(23, 78), ri(14, 39)), lambda: mul(ri(115, 390), ri(12, 25)), k=6)),
 (4, 9, "भागाकार", 75, lambda: mix(lambda: div(ri(3, 9), 24, 99), lambda: div(ri(12, 25), 8, 39), lambda: rem(ri(4, 9), 30, 100), k=4)),
 (4, 11, "परिमिती व क्षेत्रफळ", 92, lambda: mix(perim_rect, lambda: perim_rect(True), unit_squares, k=4)),
 (4, 12, "आकारमान व धारकता", 101, lambda: mix(lambda: conv("लीटर", "मिलिलीटर", 1000), lambda: conv("लीटर", "मिलिलीटर", 1000, extra=True), k=5)),
 (4, 13, "कालमापन", 107, lambda: mix(clock_min, k=6) + each(4, quarter_clock)),

 (5, 1, "रोमन संख्याचिन्हे", 1, lambda: each(8, roman_q)),
 (5, 2, "संख्याज्ञान", 3, lambda: mix(lambda: place(6), lambda: expanded(6), lambda: compare(6), k=4)),
 (5, 3, "बेरीज व वजाबाकी", 10, lambda: mix(lambda: add(115000, 490000, 999999), lambda: sub(120000, 990000), lambda: word_add(900000, 100000), k=4)),
 (5, 4, "गुणाकार व भागाकार", 15, lambda: mix(lambda: mul(ri(215, 890), ri(112, 360)), lambda: div(ri(14, 45), 45, 220), lambda: rem(ri(13, 29), 50, 300), k=4)),
 (5, 5, "अपूर्णांक", 21, lambda: mix(equiv, lambda: unlike("+"), lambda: unlike("-"), k=4)),
 (5, 6, "कोन", 34, lambda: [angle_kind(d) for d in (75, 90, 105, 165, 45, 30, 135, 89)]),
 (5, 7, "वर्तुळ", 41, lambda: each(8, circle)),
 (5, 8, "विभाज्य आणि विभाजक", 46, lambda: each(4, prime_q) + each(6, divisible) + each(4, hcf_factors)),
 (5, 9, "दशांश अपूर्णांक", 52, lambda: mix(lambda: dec_add("+"), lambda: dec_add("-"), dec_money, dec_frac, k=3)),
 (5, 10, "कालमापन", 59, lambda: mix(min_sec, add_time, k=4) + each(4, clock24)),
 (5, 11, "मापनावरील उदाहरणे", 64, lambda: mix(lambda: conv("किलोमीटर", "मीटर", 1000, 5, 25, extra=True), lambda: conv("किलोग्रॅम", "ग्रॅम", 1000, 5, 25, extra=True), lambda: conv("लीटर", "मिलिलीटर", 1000, 5, 25, extra=True), k=3)),
 (5, 12, "परिमिती व क्षेत्रफळ", 68, lambda: mix(perim_rect, area_rect, lambda: area_rect(True), k=4)),
 (5, 14, "चित्रालेख", 79, lambda: mix(lambda: picto(4), lambda: picto(10), lambda: picto(25), k=3)),
 (5, 15, "आकृतिबंध", 83, lambda: each(10, square_tri)),
]

# Chapters in the books that have no questions here, so the app can say so.
MISSING = {3: ["१. सभोवताली शोधू आकार", "७. नजरी नकाशा", "११. सममिती"],
           4: ["७. नजरी नकाशा", "१०. सममिती", "१४. आकृतिबंध"],
           5: ["१३. त्रिमितीय वस्तू व घडणी", "१६. बीजगणिताची पूर्वतयारी"]}

def build(seed=5):
    R.seed(seed)
    out = []
    for std, no, name, page, make in CHAPTERS:
        items, seen = [], set()
        for it in make():
            key = (it["q"], it["a"])
            if key not in seen:
                seen.add(key); items.append(it)
        out.append({"std": std, "no": no, "name": name, "page": page, "items": items})
    return out
