"""Std 6-9 maths, mapped to the Balbharati contents pages. Own questions; no textbook text copied."""
from fractions import Fraction
from math import gcd, isqrt
from balbharati import R, ri, n, num, txt, mix, each, CHAPTERS, MISSING

def pick(seq): return R.choice(list(seq))
def sup(k): return "".join("⁰¹²³⁴⁵⁶⁷⁸⁹"[int(d)] for d in str(k))
def co(k): return "" if k == 1 else n(k)
def s(x): return n(x)                       # signed integer in Devanagari
def br(x): return f"({'+' if x > 0 else ''}{n(x)})"
def fr(f):
    f = Fraction(f)
    return n(f.numerator) if f.denominator == 1 else f"{n(f.numerator)}/{n(f.denominator)}"
def choose(q, ans, wrong, hint):
    w = [x for x in dict.fromkeys(wrong) if x != ans][:3]
    return txt(q, ans, w, hint)
def frac(q, ans, wrong, hint):
    w = [fr(x) for x in wrong if Fraction(x) != Fraction(ans)]
    w = list(dict.fromkeys(w))
    k = 1
    while len(w) < 3:
        c = fr(Fraction(ans) + k); k += 1
        if c not in w: w.append(c)
    return txt(q, fr(ans), w[:3], hint)
def signed(v): return n(v)

# ---- shared makers
def solid(i):
    name, f, v, e = [("घनाला", 6, 8, 12), ("इष्टिकाचितीला", 6, 8, 12), ("त्रिकोणी चितीला", 5, 6, 9), ("चौरस सूचीला", 5, 5, 8)][i % 4]
    w, a = [("पृष्ठे", f), ("शिरोबिंदू", v), ("कडा", e)][(i // 4) % 3]
    return num(f"{name} किती {w} असतात?", a, [a + 1, a - 1, a + 2], "आकृती काढून मोजा.", str(a))
def angle_full(d):
    ans = "काटकोन" if d == 90 else "लघुकोन" if d < 90 else "विशालकोन" if d < 180 else "सरळ कोन" if d == 180 else "प्रविशाल कोन"
    return choose(f"{n(d)}° मापाचा कोन कोणत्या प्रकारचा?", ans, ["लघुकोन", "काटकोन", "विशालकोन", "सरळ कोन", "प्रविशाल कोन"][(d % 2):], "९०° आणि १८०° शी तुलना करा.")
def int_add(op):
    a, b = ri(-15, 15) or 4, ri(-15, -2) if R.random() < .5 else ri(2, 15)
    v = a + b if op == "+" else a - b
    return num(f"{br(a)} {'+' if op == '+' else '−'} {br(b)} = ?", v, [-v, a - b if op == "+" else a + b, v + 2], "संख्यारेषेवर उड्या मोजा.", f"({a}){op}({b})", fmt=signed)
def int_mul():
    a, b = pick([-1, 1]) * ri(2, 12), pick([-1, 1]) * ri(2, 12)
    if a > 0 and b > 0: a = -a
    return num(f"{br(a)} × {br(b)} = ?", a * b, [-a * b, a + b, a * b + a], "चिन्हे सारखी तर गुणाकार धन, भिन्न तर ऋण.", f"({a})*({b})", fmt=signed)
def int_div():
    b, q = pick([-1, 1]) * ri(2, 12), pick([-1, 1]) * ri(2, 12)
    if b > 0 and q > 0: b = -b
    a = b * q
    return num(f"{br(a)} ÷ {br(b)} = ?", q, [-q, q + 1, q - 1], "चिन्हे सारखी तर भागाकार धन, भिन्न तर ऋण.", f"({a})//({b})", fmt=signed)
def pattern_up(i):
    name, seq = [("", [k * k for k in range(1, 7)]), ("", [k ** 3 for k in range(1, 7)]), ("", [k * (k + 1) // 2 for k in range(1, 8)]),
                 ("", [1, 1, 2, 3, 5, 8, 13]), ("", [2 ** k for k in range(7)]), ("", [3 ** k for k in range(6)]), ("", [4, 9, 14, 19, 24, 29]), ("", [2, 6, 12, 20, 30, 42])][i % 8]
    v = seq[-1]
    return num(f"पुढची संख्या: {', '.join(n(x) for x in seq[:-1])}, __", v, [v - 1, v + seq[1] - seq[0] + 1, 2 * seq[-2] - seq[-3]], "शेजारच्या संख्यांचा संबंध शोधा.", str(v))
def hcf(three=False):
    g = ri(3, 15); a, b, c = R.sample([2, 3, 5, 7], 3)
    xs = [g * a, g * b] + ([g * c] if three else [])
    return num(f"{', '.join(map(n, xs))} यांचा म.सा.वि. किती?", g, [g * 2, g * a, 1], "सामाईक विभाजकांपैकी सर्वात मोठा.", f"__import__('math').gcd({','.join(map(str, xs))})")
def lcm(three=False):
    xs = R.sample([4, 5, 6, 8, 9, 10, 12, 15, 18, 20], 3 if three else 2)
    v = 1
    for x in xs: v = v * x // gcd(v, x)
    p = 1
    for x in xs: p *= x
    return num(f"{', '.join(map(n, xs))} यांचा ल.सा.वि. किती?", v, [p, v * 2, max(xs)], "सामाईक विभाज्यांपैकी सर्वात लहान.", f"__import__('math').lcm({','.join(map(str, xs))})")
def frac_op(op):
    a = Fraction(ri(1, 5), ri(6, 9)); b = Fraction(1, ri(2, 5))
    if op == "−" and a < b: a, b = b, a
    v = {"+": a + b, "−": a - b, "×": a * b, "÷": a / b}[op]
    if v == 0: b = a / 2; v = a - b
    t = lambda f: f"{n(f.numerator)}/{n(f.denominator)}"
    wrong = [Fraction(a.numerator + b.numerator, a.denominator + b.denominator), a * b, a + b, a / b, abs(a - b)]
    return frac(f"{t(a)} {op} {t(b)} = ? (सोपे रूप)", v, [w for w in wrong if w != v], "छेद आणि अंश नीट तपासा.")
def ratio(i):
    g = ri(2, 9); a, b = R.sample([2, 3, 5, 7], 2)
    x, y = a * g, b * g
    t = lambda p, q: f"{n(p)}:{n(q)}"
    return choose(f"वर्गात {n(x)} मुली आणि {n(y)} मुलगे आहेत. मुली व मुलगे यांचे गुणोत्तर (सोप्या रूपात) किती?", t(a, b), [t(b, a), t(a, a + b), t(a + 1, b), t(x, a + b)], "दोन्ही संख्यांना म.सा.वि. ने भागा.")
def equation(i):
    x, a = ri(3, 25), ri(2, 12)
    kind = i % 3
    if kind == 0: return num(f"x + {n(a)} = {n(x + a)}, तर x = ?", x, [x + 2 * a, x + a, a], "दोन्ही बाजूंतून तीच संख्या वजा करा.", f"{x+a}-{a}")
    if kind == 1: return num(f"x − {n(a)} = {n(x)}, तर x = ?", x + a, [x - a, x, a], "दोन्ही बाजूंत तीच संख्या मिळवा.", f"{x}+{a}")
    return num(f"{n(a)}x = {n(a * x)}, तर x = ?", x, [a * x - a, a * x + a, x + a], "दोन्ही बाजूंना सहगुणकाने भागा.", f"{a*x}//{a}")
def dec_up(i):
    a, b = ri(105, 995), ri(11, 99)
    f = lambda v: n(f"{v / 100:.2f}")
    op = pick("+-")
    v = a + b if op == "+" else a - b
    return num(f"{f(a)} {'+' if op == '+' else '−'} {f(b)} = ?", v, [v + 10, v - 10, v + 1], "दशांश चिन्हे एकाखाली एक ठेवा.", f"{a}{op}{b}", fmt=f)
def profit(i):
    cp = ri(20, 400) * 5; d = ri(2, 30) * 5
    if i % 2 == 0:
        return num(f"एक वस्तू ₹{n(cp)} ला घेऊन ₹{n(cp + d)} ला विकली. नफा किती रुपये?", d, [cp + d, cp, d + 10], "नफा = विक्री − खरेदी.", f"{cp+d}-{cp}")
    return num(f"एक वस्तू ₹{n(cp + d)} ला घेऊन ₹{n(cp)} ला विकली. तोटा किती रुपये?", d, [2 * cp + d, cp, d + 10], "तोटा = खरेदी − विक्री.", f"{cp+d}-{cp}")
def percent(i):
    p = pick([5, 10, 15, 20, 25, 30, 40, 60, 75]); base = ri(2, 30) * 20
    v = base * p // 100
    if i % 2 == 0: return num(f"{n(base)} चे {n(p)}% म्हणजे किती?", v, [base - v, p, v + 10], "संख्या × टक्के ÷ १००.", f"{base}*{p}//100")
    return num(f"{n(base)} पैकी {n(v)} म्हणजे किती टक्के?", p, [v, 100 - p, p + 5], "(भाग ÷ एकूण) × १००.", f"{v}*100//{base}")
def area(i):
    l, b = ri(8, 40), ri(3, 7)
    k = i % 4
    if k == 0: return num(f"आयताचे क्षेत्रफळ {n(l*b)} चौ.सेमी आणि लांबी {n(l)} सेमी आहे. रुंदी किती सेमी?", b, [l * b - l, l, b + 2], "रुंदी = क्षेत्रफळ ÷ लांबी.", f"{l*b}//{l}")
    if k == 1: return num(f"आयताची परिमिती {n(2*(l+b))} सेमी आणि लांबी {n(l)} सेमी आहे. रुंदी किती सेमी?", b, [2 * b, l + 2 * b, b + 1], "परिमिती ÷ २ मधून लांबी वजा करा.", f"{2*(l+b)}//2-{l}")
    if k == 2: return num(f"चौरसाची परिमिती {n(4*l)} सेमी आहे. क्षेत्रफळ किती चौ.सेमी?", l * l, [4 * l, 16 * l, 2 * l * l], "आधी बाजू काढा.", f"({4*l}//4)**2")
    return num(f"{n(l)} मी × {n(b)} मी खोलीत फरशी बसवायचा दर ₹{n(50)} प्रति चौ.मी. आहे. एकूण खर्च किती रुपये?", l * b * 50, [2 * (l + b) * 50, l * b, l * b * 5], "क्षेत्रफळ × दर.", f"{l}*{b}*50")
TRIPLES = [(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20), (20, 21, 29)]
def pyth(i):
    a, b, c = TRIPLES[i % 8]
    if i % 2 == 0: return num(f"काटकोन त्रिकोणाच्या काटकोन करणाऱ्या बाजू {n(a)} व {n(b)} सेमी आहेत. कर्ण किती सेमी?", c, [a + b, c + 1, c - 2], "कर्ण² = बाजू१² + बाजू२².", f"__import__('math').isqrt({a}**2+{b}**2)")
    return num(f"काटकोन त्रिकोणाचा कर्ण {n(c)} सेमी आणि एक बाजू {n(a)} सेमी आहे. तिसरी बाजू किती सेमी?", b, [c - a, c + a, b + 1], "बाजू² = कर्ण² − दुसरी बाजू².", f"__import__('math').isqrt({c}**2-{a}**2)")
def interest(i):
    P, r, t = ri(2, 50) * 500, ri(4, 12), ri(2, 5)
    I = P * r * t // 100
    if i % 2 == 0: return num(f"₹{n(P)} चे द.सा.द.शे. {n(r)} दराने {n(t)} वर्षांचे सरळव्याज किती रुपये?", I, [P + I, P * r // 100, I + P // 100], "व्याज = मुद्दल × दर × मुदत ÷ १००.", f"{P}*{r}*{t}//100")
    return num(f"₹{n(P)} द.सा.द.शे. {n(r)} दराने सरळव्याजाने {n(t)} वर्षे ठेवले. रास किती रुपये?", P + I, [I, P + P * r // 100, P + I + r], "रास = मुद्दल + व्याज.", f"{P}+{P}*{r}*{t}//100")
def comp(i):
    a = ri(25, 75)
    if i % 2 == 0: return num(f"{n(a)}° च्या कोनाचा कोटिकोन किती अंश?", 90 - a, [180 - a, 90 + a, a], "कोटिकोनांची बेरीज ९०°.", f"90-{a}")
    return num(f"{n(a)}° च्या कोनाचा पूरक कोन किती अंश?", 180 - a, [abs(90 - a), 360 - a, a], "पूरक कोनांची बेरीज १८०°.", f"180-{a}")
def rational_mul(i):
    a = Fraction(-ri(1, 7), ri(2, 9)); b = Fraction(ri(1, 7), ri(2, 9))
    while b == 1: b = Fraction(ri(1, 7), ri(2, 9))
    t = lambda f: f"({n(f.numerator)}/{n(f.denominator)})"
    op = "×÷"[i % 2]; v = a * b if op == "×" else a / b
    return frac(f"{t(a)} {op} {t(b)} = ?", v, [-v, a / b if op == "×" else a * b, a + b], "भागाकार करताना व्यस्त संख्येने गुणा.")
def powers(i):
    b, p, q = ri(2, 9), ri(6, 11), ri(2, 5)
    k = i % 3
    e = lambda x: f"{n(b)}{sup(x)}"
    if k == 0: return choose(f"{e(p)} × {e(q)} = ?", e(p + q), [e(p * q), e(p - q), f"{n(b*b)}{sup(p+q)}"], "पाया सारखा: गुणाकारात घातांक मिळवा.")
    if k == 1: return choose(f"{e(p)} ÷ {e(q)} = ?", e(p - q), [e(p + q), e(p // q if p // q != p - q else p * q), f"१{sup(p-q)}"], "भागाकारात घातांक वजा करा.")
    return choose(f"({e(p)})^{n(q)} = ?", e(p * q), [e(p + q), e(p ** 2), e(p - q)], "घाताचा घात: घातांक गुणा.")
def like_terms(i):
    a, b, c = ri(6, 15), ri(2, 5), ri(1, 4)
    v = a - b + c
    t = lambda k: f"{n(k)}x"
    return choose(f"{t(a)} − {t(b)} + {t(c)} = ?", t(v), [t(a - b - c), t(a + b + c), f"{n(v)}x³", t(v + 1)], "सजातीय पदांचे सहगुणक जोडा-वजा करा.")
def proportion(i):
    k = ri(3, 12)
    if i % 2 == 0:
        a, b = ri(3, 8), ri(9, 20)
        return num(f"{n(a)} वह्यांची किंमत ₹{n(a*k)} आहे. {n(b)} वह्यांची किंमत किती रुपये? (समप्रमाण)", b * k, [a * k + b - a, b * a, b * k + k], "एका वहीची किंमत काढा.", f"{a*k}//{a}*{b}")
    w, d = pick([(6, 12), (8, 9), (10, 12), (15, 8), (9, 16)]); w2 = pick([x for x in range(2, 40) if (w * d) % x == 0 and x != w and x != d])
    return num(f"{n(w)} मजूर एक काम {n(d)} दिवसांत करतात. {n(w2)} मजूर तेच काम किती दिवसांत करतील? (व्यस्तप्रमाण)", w * d // w2, [d * w2 // w, d, d + w - w2], "मजूर × दिवस स्थिर राहतात.", f"{w}*{d}//{w2}")
def circle7(i):
    k = ri(1, 9); r = 7 * k
    if i % 2 == 0: return num(f"त्रिज्या {n(r)} सेमी असलेल्या वर्तुळाचा परीघ किती सेमी? (π = २२/७)", 44 * k, [22 * k, 154 * k * k, 44 * k + 7], "परीघ = २πr.", f"2*22*{r}//7")
    return num(f"वर्तुळाचा परीघ {n(44*k)} सेमी आहे. त्रिज्या किती सेमी? (π = २२/७)", r, [2 * r, r // 7 + 1, r + 7], "r = परीघ ÷ (२π).", f"{44*k}*7//44")
def sq_expand(i):
    a, b = ri(2, 9), ri(2, 9)
    f = lambda m, c: f"x² {'+' if m > 0 else '−'} {n(abs(m))}x + {n(c)}"
    sg = 1 if i % 2 == 0 else -1
    return choose(f"(x {'+' if sg > 0 else '−'} {n(a)})² = ?", f(2 * sg * a, a * a), [f"x² + {n(a*a)}", f(sg * a, a * a), f(-2 * sg * a, a * a), f(2 * sg * a, 2 * a)], "(a ± b)² = a² ± २ab + b².")
def mean(i):
    k = 5
    while True:
        xs = [ri(10, 60) for _ in range(k)]
        if sum(xs) % k == 0: break
    v = sum(xs) // k
    return num(f"{', '.join(map(n, xs))} यांचा मध्य (सरासरी) किती?", v, [sorted(xs)[2], v + 1, max(xs) - min(xs)], "बेरीज ÷ संख्यांची गणना.", f"sum({xs})//{k}")
def median(i):
    xs = R.sample(range(10, 90), 7); v = sorted(xs)[3]
    return num(f"{', '.join(map(n, xs))} यांचा मध्यक किती?", v, [xs[3], sorted(xs)[2], sorted(xs)[4]], "आधी चढत्या क्रमाने मांडा.", f"sorted({xs})[3]")
def mode(i):
    xs = R.sample(range(10, 60), 4); m = xs[0]; data = xs + [m, m, xs[1]]; R.shuffle(data)
    return num(f"{', '.join(map(n, data))} यांचा बहुलक किती?", m, xs[1:], "सर्वात जास्त वेळा येणारी संख्या.", f"max(set({data}),key={data}.count)")
def irrational(i):
    good = pick([2, 3, 5, 7, 11, 13])
    bad = R.sample([4, 9, 16, 25, 36, 49, 64, 81], 3)
    return choose("यांपैकी अपरिमेय संख्या कोणती?", f"√{n(good)}", [f"√{n(x)}" for x in bad], "पूर्ण वर्ग नसलेल्या संख्येचे वर्गमूळ अपरिमेय.")
def terminating(i):
    a, d = pick([(1,2),(1,4),(3,4),(1,5),(3,5),(1,8),(3,8),(5,8),(7,20),(9,25),(11,50)])
    v = a * 1000 // d
    f = lambda k: n(f"{k / 1000:g}")
    return num(f"{n(a)}/{n(d)} या परिमेय संख्येचे दशांश रूप कोणते?", v, [v // 10, v + 25, abs(v - 100)], "अंशाला छेदाने भागा.", f"{a}*1000//{d}", fmt=f)
def transversal(i):
    a = ri(40, 140)
    name, v, chk = [("संगत कोन", a, f"{a}"), ("व्युत्क्रम कोन", a, f"{a}"), ("त्याच बाजूचा आंतरकोन", 180 - a, f"180-{a}")][i % 3]
    return num(f"दोन समांतर रेषांना छेदिकेने छेदले आहे. एक कोन {n(a)}° आहे. त्याच्या जोडीतील {name} किती अंश?", v, [180 - v, abs(90 - v), 360 - v], "संगत व व्युत्क्रम कोन समान; आंतरकोन पूरक.", chk)
def cube_root(i):
    a = i % 9 + 2
    return num(f"{n(a**3)} चे घनमूळ किती?", a, [a + 1, a * a, a - 1], "कोणती संख्या तीन वेळा गुणली?", f"round({a**3}**(1/3))")
def frac_power(i):
    base, root, p = [(8, 3, 2), (27, 3, 2), (16, 4, 3), (32, 5, 2), (81, 4, 3), (64, 3, 2), (25, 2, 3), (125, 3, 2)][i % 8]
    v = round(base ** (1 / root)) ** p
    return num(f"{n(base)}^({n(p)}/{n(root)}) = ?", v, [base * p // root, round(base ** (1 / root)), v * 2], "आधी मूळ काढा, मग घात करा.", f"round({base}**(1/{root}))**{p}")
def centroid(i):
    g = ri(3, 12)
    if i % 2 == 0: return num(f"त्रिकोणाच्या मध्यगेची लांबी {n(3*g)} सेमी आहे. शिरोबिंदू ते मध्यगासंपात अंतर किती सेमी?", 2 * g, [g, 3 * g, g * 3 // 2 + 1], "मध्यगासंपात मध्यगेला २:१ विभागतो.", f"{3*g}*2//3")
    return num(f"शिरोबिंदू ते मध्यगासंपात अंतर {n(2*g)} सेमी आहे. मध्यगासंपात ते बाजूचा मध्यबिंदू अंतर किती सेमी?", g, [2 * g, 3 * g, 4 * g], "गुणोत्तर २:१ आहे.", f"{2*g}//2")
def xab(i):
    a, b = R.sample(range(2, 10), 2)
    f = lambda m, c: f"x² + {n(m)}x + {n(c)}"
    if i % 2 == 0: return choose(f"(x + {n(a)})(x + {n(b)}) = ?", f(a + b, a * b), [f(a * b, a + b), f"x² + {n(a*b)}", f(a + b, a + b)], "x² + (a+b)x + ab.")
    g = lambda p, q: f"(x + {n(p)})(x + {n(q)})"
    lo, hi = sorted((a, b))
    return choose(f"{f(a+b, a*b)} चे अवयव कोणते?", g(lo, hi), [g(1, a * b), g(lo + 1, hi - 1) if lo + 1 != hi else g(lo, hi + 1), g(lo, hi + 2)], "बेरीज मधला सहगुणक आणि गुणाकार शेवटचे पद.")
def diff_sq(i):
    a, b = ri(2, 12), pick([1, 1, 2, 3])
    y = "y" if b == 1 else f"{n(b)}y"
    return choose(f"{'x²' if a else ''} − {n(b*b) if b > 1 else ''}y² = ?" if False else f"{n(a*a)}x² − {n(b*b) if b > 1 else ''}y² = ?", f"({n(a)}x − {y})({n(a)}x + {y})", [f"({n(a)}x − {y})²", f"({n(a*a)}x − {y})(x + {y})", f"({n(a)}x + {y})²"], "a² − b² = (a − b)(a + b).")
def variation(i):
    k, x1, x2 = ri(3, 9), ri(2, 6), ri(7, 15)
    if i % 2 == 0: return num(f"y ∝ x. x = {n(x1)} असताना y = {n(k*x1)}. x = {n(x2)} असताना y = ?", k * x2, [k * x1 + x2 - x1, x2 * x1, k * x2 + k], "y = kx मधील k काढा.", f"{k*x1}//{x1}*{x2}")
    a, b = 4, 6; c = a * b * k
    return num(f"y ∝ १/x. x = {n(a*k)} असताना y = {n(b)}. x = {n(a)} असताना y = ?", b * k, [b, c, b + a * k], "x × y स्थिर राहतो.", f"{a*k}*{b}//{a}")
def quad_angle(i):
    if i % 2 == 0:
        a, b, c = ri(60, 100), ri(60, 100), ri(60, 100)
        return num(f"चौकोनाचे तीन कोन {n(a)}°, {n(b)}°, {n(c)}° आहेत. चौथा कोन किती अंश?", 360 - a - b - c, [abs(180 - a - b), 360 - a - b, c], "चारही कोनांची बेरीज ३६०°.", f"360-{a}-{b}-{c}")
    a = ri(55, 125)
    return num(f"समांतरभुज चौकोनाचा एक कोन {n(a)}° आहे. त्याच्या लगतचा कोन किती अंश?", 180 - a, [a, 360 - a, abs(90 - a)], "लगतचे कोन पूरक असतात.", f"180-{a}")
def discount(i):
    mrp, p = ri(4, 40) * 50, pick([10, 20, 30, 40])
    if i % 2 == 0: return num(f"₹{n(mrp)} छापील किमतीवर {n(p)}% सूट आहे. विक्री किंमत किती रुपये?", mrp - mrp * p // 100, [mrp * p // 100, mrp + mrp * p // 100, mrp - p], "विक्री किंमत = छापील किंमत − सूट.", f"{mrp}-{mrp}*{p}//100")
    c = pick([2, 3, 4, 5]); price = ri(10, 90) * 1000
    return num(f"₹{n(price)} चा व्यवहार करताना दलालाने {n(c)}% कमिशन घेतले. कमिशन किती रुपये?", price * c // 100, [price - price * c // 100, price * c // 1000, price * c // 100 + 100], "किंमत × दर ÷ १००.", f"{price}*{c}//100")
def poly_div(i):
    d, q, p = ri(2, 9), ri(2, 9), ri(3, 6)
    t = lambda c, e: f"{co(c)}x" + ("" if e == 1 else sup(e))
    e = ri(1, p - 2)
    return choose(f"{t(d*q, p)} ÷ {t(d, e)} = ?", t(q, p - e), [t(q, p + e), t(d * q, p - e), t(q, p)], "सहगुणकांचा भागाकार आणि घातांकांची वजाबाकी.")
def lin(i):
    x, a, b = ri(-6, 12), ri(3, 9), ri(1, 20)
    if i % 2 == 0: return num(f"{n(a)}x + {n(b)} = {n(a*x+b)}, तर x = ?", x, [-x, x + 1, a * x], "आधी स्थिर पद दुसऱ्या बाजूला न्या.", f"({a*x+b}-{b})//{a}", fmt=signed)
    c = ri(1, a - 1); d = (a - c) * x + b
    return num(f"{n(a)}x + {n(b)} = {co(c)}x + {n(d)}, तर x = ?".replace("+ −", "− "), x, [-x, x + 2, d - b], "x ची पदे एका बाजूला घ्या.", f"({d}-({b}))//({a}-{c})", fmt=signed)
def percent_bar(i):
    t, p = ri(3, 20) * 5, pick([20, 40, 60, 80])
    v = t * p // 100
    return num(f"लावलेल्या {n(t)} झाडांपैकी {n(v)} जगली. शतमान स्तंभालेखात जगलेल्या झाडांचा भाग किती टक्के?", p, [v, 100 - p, p + 5], "(जगलेली ÷ एकूण) × १००.", f"{v}*100//{t}")
def congr(i):
    name, ans = [("तिन्ही संगत बाजू एकरूप", "बाबाबा"), ("दोन बाजू व त्यांमधील कोन एकरूप", "बाकोबा"), ("दोन कोन व त्यांमधील बाजू एकरूप", "कोबाको"), ("काटकोन त्रिकोणात कर्ण व एक भुजा एकरूप", "कर्णभुजा")][i % 4]
    return choose(f"दोन त्रिकोणांत {name} आहेत. एकरूपतेची कसोटी कोणती?", ans, ["बाबाबा", "बाकोबा", "कोबाको", "कर्णभुजा"], "दिलेल्या घटकांचा क्रम पाहा.")
def compound(i):
    P, r = ri(1, 20) * 1000, pick([5, 10, 20])
    A = P * (100 + r) ** 2 // 10000
    if i % 2 == 0: return num(f"₹{n(P)} चे द.सा.द.शे. {n(r)} दराने २ वर्षांची चक्रवाढ रास किती रुपये?", A, [P + 2 * P * r // 100, P + P * r // 100, A - P], "A = P(१ + R/१००)^N.", f"{P}*(100+{r})**2//10000")
    return num(f"₹{n(P)} चे द.सा.द.शे. {n(r)} दराने २ वर्षांचे चक्रवाढव्याज किती रुपये?", A - P, [2 * P * r // 100, A, P * r // 100], "चक्रवाढव्याज = रास − मुद्दल.", f"{P}*(100+{r})**2//10000-{P}")
def area8(i):
    a, b, h = ri(4, 15) * 2, ri(3, 12) * 2, ri(3, 12)
    k = i % 4
    if k == 0: return num(f"पाया {n(a)} सेमी, उंची {n(h)} सेमी असलेल्या त्रिकोणाचे क्षेत्रफळ किती चौ.सेमी?", a * h // 2, [a * h, a + h, a * h // 2 + a], "१/२ × पाया × उंची.", f"{a}*{h}//2")
    if k == 1: return num(f"समभुज चौकोनाचे कर्ण {n(a)} व {n(b)} सेमी आहेत. क्षेत्रफळ किती चौ.सेमी?", a * b // 2, [a * b, 2 * (a + b), a * b // 4], "१/२ × कर्णांचा गुणाकार.", f"{a}*{b}//2")
    if k == 2: return num(f"समलंब चौकोनाच्या समांतर बाजू {n(a)} व {n(b)} सेमी, उंची {n(h)} सेमी आहे. क्षेत्रफळ किती चौ.सेमी?", (a + b) * h // 2, [(a + b) * h, a * b * h // 2, a * h], "१/२ × समांतर बाजूंची बेरीज × उंची.", f"({a}+{b})*{h}//2")
    return num(f"समांतरभुज चौकोनाचा पाया {n(a)} सेमी आणि उंची {n(h)} सेमी आहे. क्षेत्रफळ किती चौ.सेमी?", a * h, [a * h // 2, 2 * (a + h), a * h + h], "पाया × उंची.", f"{a}*{h}")
def solids8(i):
    k = i % 4
    if k == 0:
        a = ri(3, 12); return num(f"बाजू {n(a)} सेमी असलेल्या घनाचे घनफळ किती घसेमी?", a ** 3, [6 * a * a, 3 * a, a * a], "घनफळ = बाजू³.", f"{a}**3")
    if k == 1:
        a = ri(3, 12); return num(f"बाजू {n(a)} सेमी असलेल्या घनाचे एकूण पृष्ठफळ किती चौ.सेमी?", 6 * a * a, [4 * a * a, a ** 3, 12 * a], "६ × बाजू².", f"6*{a}**2")
    if k == 2:
        l, b, h = ri(5, 20), ri(3, 10), ri(2, 9); return num(f"लांबी {n(l)}, रुंदी {n(b)}, उंची {n(h)} सेमी असलेल्या इष्टिकाचितीचे घनफळ किती घसेमी?", l * b * h, [2 * (l*b + b*h + h*l), l + b + h, l * b], "लांबी × रुंदी × उंची.", f"{l}*{b}*{h}")
    m, h = ri(1, 3), ri(5, 20); r = 7 * m
    return num(f"त्रिज्या {n(r)} सेमी, उंची {n(h)} सेमी असलेल्या वृत्तचितीचे घनफळ किती घसेमी? (π = २२/७)", 154 * m * m * h, [44 * m * h, 154 * m * m, 22 * r * h], "πr²h.", f"22*{r}**2*{h}//7")
def chord(i):
    a, b, c = pick([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (7, 24, 25), (9, 12, 15)])
    if i % 2 == 0: return num(f"वर्तुळाची त्रिज्या {n(c)} सेमी आणि जीवेची लांबी {n(2*b)} सेमी आहे. केंद्रापासून जीवेचे अंतर किती सेमी?", a, [b, c - b, a + 2], "केंद्रातून टाकलेला लंब जीवेला दुभागतो.", f"__import__('math').isqrt({c}**2-{b}**2)")
    return num(f"वर्तुळाची त्रिज्या {n(c)} सेमी आणि केंद्रापासून जीवेचे अंतर {n(a)} सेमी आहे. जीवेची लांबी किती सेमी?", 2 * b, [b, c + a, 2 * c], "अर्धी जीवा काढून दुप्पट करा.", f"2*__import__('math').isqrt({c}**2-{a}**2)")
def sets(i):
    k = i % 3
    if k == 0:
        a, b, c = ri(20, 40), ri(20, 40), ri(5, 15)
        return num(f"n(A) = {n(a)}, n(B) = {n(b)}, n(A ∩ B) = {n(c)}. तर n(A ∪ B) = ?", a + b - c, [a + b, a + b + c, a + b - 2 * c], "n(A∪B) = n(A) + n(B) − n(A∩B).", f"{a}+{b}-{c}")
    if k == 1:
        m = i // 3 % 4 + 2
        return num(f"{n(m)} घटक असलेल्या संचाचे एकूण उपसंच किती?", 2 ** m, [m * 2, m * m + 1, 2 ** m - 1], "२^n.", f"2**{m}")
    while True:  # two shared, two different, so every option is distinct
        A = sorted(R.sample(range(1, 10), 4)); B = sorted(R.sample(range(1, 10), 4))
        if len(set(A) & set(B)) == 2: break
    S = lambda xs: "{" + ", ".join(map(n, sorted(xs))) + "}" if xs else "{ }"
    I = set(A) & set(B)
    return choose(f"A = {S(A)}, B = {S(B)}. तर A ∩ B = ?", S(I), [S(set(A) | set(B)), S(set(A) - set(B)), S(set(B) - set(A)), S(A), S(B)], "दोन्ही संचांत असलेले घटक.")
def surd(i):
    k, m = ri(2, 9), pick([2, 3, 5, 7])
    t = lambda a, b: f"{n(a)}√{n(b)}"
    return choose(f"√{n(k*k*m)} चे सोपे रूप कोणते?", t(k, m), [t(m, k) if m != k else t(k + 2, m), t(k * k, m), t(k, m + 1), t(k + 1, m)], "पूर्ण वर्ग अवयव बाहेर काढा.")
def absval(i):
    a, b = ri(2, 20), ri(21, 40)
    return num(f"|{n(a)} − {n(b)}| = ?", b - a, [a - b if False else a + b, b, a], "निरपेक्ष किंमत ऋण नसते.", f"abs({a}-{b})")
def poly(i):
    a, b, c, x = ri(1, 5), ri(1, 9), ri(1, 9), ri(2, 4)
    k = i % 3
    p = f"{co(a)}x² + {co(b)}x + {n(c)}"
    if k == 0:
        d = ri(3, 8); return num(f"{n(a+1)}x{sup(d)} + {co(b)}x² + {n(c)} या बहुपदीची कोटी किती?", d, [2, a + 1, d + 2], "चलाचा सर्वात मोठा घातांक.", str(d))
    if k == 1: return num(f"p(x) = {p}. तर p({n(x)}) = ?", a*x*x + b*x + c, [a*x + b*x + c, a*x*x + b + c, a + b + c], "x च्या जागी संख्या ठेवा.", f"{a}*{x}**2+{b}*{x}+{c}")
    return num(f"{p} ला (x − {n(x)}) ने भागल्यास बाकी किती?", a*x*x + b*x + c, [c, a*x*x - b*x + c, a + b + c], "बाकी सिद्धांत: बाकी = p(a).", f"{a}*{x}**2+{b}*{x}+{c}")
def mean_prop(i):
    k, a, b = ri(2, 6), *R.sample([1, 2, 3, 4, 5], 2)
    if i % 2 == 0:
        x, y = a * a * k, b * b * k
        return num(f"{n(x)} आणि {n(y)} यांचे भूमितीमध्य (मध्यम प्रमाणपद) किती?", a * b * k, [(x + y) // 2, x * y, abs(x - y)], "मध्य² = पहिली × दुसरी संख्या.", f"__import__('math').isqrt({x}*{y})")
    p, q = max(a, b) + 1, min(a, b)
    v = Fraction(p + q, p - q)
    return frac(f"a/b = {n(p)}/{n(q)}, तर (a + b)/(a − b) = ?", v, [Fraction(p - q, p + q), Fraction(p, q), v + 2], "a = " + "pk, b = qk ठेवा.")
def two_var(i):
    x, y = ri(5, 20), ri(1, 4)
    ask = i % 2
    return num(f"x + y = {n(x+y)} आणि x − y = {n(x-y)}. तर {'xy'[ask]} = ?", (x, y)[ask], [(y, x)[ask], x + y, x - y], "दोन्ही समीकरणे मिळवा किंवा वजा करा.", f"({x+y}+({x-y}))//2" if ask == 0 else f"({x+y}-({x-y}))//2")
def finance(i):
    inc = ri(20, 60) * 1000; p = pick([10, 15, 20, 25])
    if i % 2 == 0: return num(f"मासिक उत्पन्न ₹{n(inc)} आहे आणि {n(p)}% बचत होते. बचत किती रुपये?", inc * p // 100, [inc - inc * p // 100, inc * p // 1000, inc * p // 100 + 500], "उत्पन्न × टक्के ÷ १००.", f"{inc}*{p}//100")
    sp = inc * (100 - p) // 100
    return num(f"मासिक उत्पन्न ₹{n(inc)} आणि खर्च ₹{n(sp)} आहे. बचत उत्पन्नाच्या किती टक्के?", p, [100 - p, p + 5, p * 2], "बचत ÷ उत्पन्न × १००.", f"({inc}-{sp})*100//{inc}")
def distance(i):
    a, b = -ri(2, 15), ri(1, 15)
    return num(f"संख्यारेषेवर A चा निर्देशक {n(a)} आणि B चा {n(b)} आहे. d(A, B) = ?", b - a, [abs(a + b), b, -a], "मोठ्या निर्देशकातून लहान वजा करा.", f"{b}-({a})")
def tri(i):
    k = i % 4
    if k == 0:
        a, b = ri(30, 80), ri(30, 80)
        return num(f"त्रिकोणाचे दोन कोन {n(a)}° आणि {n(b)}° आहेत. तिसरा कोन किती अंश?", 180 - a - b, [a + b, abs(90 - a), 360 - a - b], "तीन कोनांची बेरीज १८०°.", f"180-{a}-{b}")
    if k == 1:
        a, b = ri(30, 80), ri(30, 80)
        return num(f"त्रिकोणाचे दोन दूरस्थ आंतरकोन {n(a)}° आणि {n(b)}° आहेत. बाह्यकोन किती अंश?", a + b, [180 - a - b, 180 - a, abs(a - b)], "बाह्यकोन = दूरस्थ आंतरकोनांची बेरीज.", f"{a}+{b}")
    h = ri(4, 20) * 2
    if k == 2: return num(f"३०°–६०°–९०° त्रिकोणाचा कर्ण {n(h)} सेमी आहे. ३०° कोनासमोरील बाजू किती सेमी?", h // 2, [h, h * 2, h // 2 + 2], "ती कर्णाच्या निम्मी असते.", f"{h}//2")
    return num(f"काटकोन त्रिकोणाचा कर्ण {n(h)} सेमी आहे. कर्णावरील मध्यगेची लांबी किती सेमी?", h // 2, [h, h * 2, h // 2 + 1], "कर्णावरील मध्यगा कर्णाच्या निम्मी.", f"{h}//2")
def midline(i):
    a = ri(4, 20) * 2
    return num(f"△ABC मध्ये P व Q हे AB व AC चे मध्यबिंदू आहेत. BC = {n(a)} सेमी तर PQ = ? सेमी", a // 2, [a, a * 2, a // 2 + 2], "मध्यबिंदू जोडणारी रेषा तिसऱ्या बाजूच्या निम्मी.", f"{a}//2")
def coord(i):
    k = i % 3
    x, y = ri(1, 9), ri(1, 9)
    if k == 0:
        sx, sy, ans = [(1, 1, "पहिला"), (-1, 1, "दुसरा"), (-1, -1, "तिसरा"), (1, -1, "चौथा")][i // 3 % 4]
        return choose(f"({n(sx*x)}, {n(sy*y)}) हा बिंदू कोणत्या चरणात आहे?", ans, ["पहिला", "दुसरा", "तिसरा", "चौथा"], "x आणि y ची चिन्हे पाहा.")
    if k == 1: return num(f"({n(x)}, {n(y)}) या बिंदूचे X-अक्षापासून अंतर किती?", y, [x, x + y, abs(x - y)] if x != y else [x * 2, x + 1, x - 1], "X-अक्षापासून अंतर = |y|.", str(y))
    return choose(f"(०, {n(y)}) हा बिंदू कोठे आहे?", "Y-अक्षावर", ["X-अक्षावर", "आरंभबिंदूवर", "पहिल्या चरणात"], "x निर्देशक ० आहे.")
def trig(i):
    a, b, c = pick([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
    name, v = [("sin θ", Fraction(a, c)), ("cos θ", Fraction(b, c)), ("tan θ", Fraction(a, b))][i % 3]
    return frac(f"काटकोन त्रिकोणात θ समोरील बाजू {n(a)}, लगतची बाजू {n(b)} आणि कर्ण {n(c)} आहे. {name} = ?", v, [Fraction(a, c), Fraction(b, c), Fraction(a, b), Fraction(b, a), Fraction(c, a)], "sin = समोरील/कर्ण, cos = लगतची/कर्ण, tan = समोरील/लगतची.")
def trig_std(i):
    q, a = [("sin 30°", "1/2"), ("cos 60°", "1/2"), ("tan 45°", "1"), ("sin 90°", "1"), ("cos 0°", "1"), ("sin 60°", "√3/2"), ("cos 45°", "1/√2"), ("tan 30°", "1/√3")][i % 8]
    return choose(f"{q} ची किंमत किती?", n(a), [n(x) for x in ["1/2", "1", "√3/2", "1/√2", "√3", "0"]], "मानक कोनांचा तक्ता आठवा.")
def solids9(i):
    k = i % 4; m = ri(1, 3); r = 7 * m
    if k == 0: return num(f"त्रिज्या {n(r)} सेमी असलेल्या गोलाचे पृष्ठफळ किती चौ.सेमी? (π = २२/७)", 616 * m * m, [154 * m * m, 308 * m * m, 44 * m], "४πr².", f"4*22*{r}**2//7")
    if k == 1:
        a, b, c = pick([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
        return num(f"शंकूची त्रिज्या {n(a)} सेमी आणि लंब उंची {n(b)} सेमी आहे. तिरकस उंची किती सेमी?", c, [a + b, b - a, c + 2], "l² = r² + h².", f"__import__('math').isqrt({a}**2+{b}**2)")
    h = ri(1, 6) * 3
    if k == 2: return num(f"शंकूची त्रिज्या {n(r)} सेमी, लंब उंची {n(h)} सेमी आहे. घनफळ किती घसेमी? (π = २२/७)", 154 * m * m * h // 3, [154 * m * m * h, 44 * m * h, 22 * m * h], "१/३ πr²h.", f"22*{r}**2*{h}//21")
    l = ri(10, 30)
    return num(f"शंकूची त्रिज्या {n(r)} सेमी आणि तिरकस उंची {n(l)} सेमी आहे. वक्रपृष्ठफळ किती चौ.सेमी? (π = २२/७)", 22 * m * l, [44 * m * l, 154 * m * m, 22 * m * (l + r)], "πrl.", f"22*{r}*{l}//7")

def m(*fs, k=4): return lambda: mix(*[(lambda f=f: f(ri(0, 47))) for f in fs], k=k)
def e(f, k=10): return lambda: each(k, f)
def z(f): return lambda i: f()

CHAPTERS += [
 (6,1,"त्रिमितीय आकार",1,e(solid,12)), (6,2,"रेषा आणि कोन",9,lambda: [angle_full(d) for d in (40,90,135,180,210,75,300,95,180,20)]),
 (6,3,"संख्यांच्या जगात",18,m(z(lambda:int_add("+")),z(lambda:int_add("-")),k=6)), (6,4,"आकृतिबंध",27,e(pattern_up,8)),
 (6,5,"म.सा.वि. आणि ल.सा.वि.",33,m(z(hcf),z(lcm),k=6)), (6,6,"अपूर्णांक",43,m(z(lambda:frac_op("+")),z(lambda:frac_op("−")),k=6)),
 (6,7,"गुणोत्तर व प्रमाण",50,e(ratio)), (6,8,"त्रिकोण व चौकोन",57,lambda: [choose(q,a,["समभुज","समद्विभुज","विषमभुज"] if "भुज" in a else ["लघुकोन त्रिकोण","काटकोन त्रिकोण","विशालकोन त्रिकोण"],"बाजू किंवा सर्वात मोठा कोन पाहा.") if False else choose(q,a,w,"बाजू किंवा सर्वात मोठा कोन पाहा.") for q,a,w in [
    (f"बाजू {n(x)}, {n(y)}, {n(zz)} सेमी असलेला त्रिकोण बाजूंनुसार कोणता?", "समभुज" if x==y==zz else "समद्विभुज" if len({x,y,zz})==2 else "विषमभुज", ["समभुज","समद्विभुज","विषमभुज","काटकोन"]) for x,y,zz in [(5,5,5),(6,6,4),(4,5,7),(8,8,8),(7,9,7)]] + [
    (f"कोन {n(x)}°, {n(y)}°, {n(zz)}° असलेला त्रिकोण कोनांनुसार कोणता?", "काटकोन त्रिकोण" if 90 in (x,y,zz) else "विशालकोन त्रिकोण" if max(x,y,zz)>90 else "लघुकोन त्रिकोण", ["लघुकोन त्रिकोण","काटकोन त्रिकोण","विशालकोन त्रिकोण","सरळकोन त्रिकोण"]) for x,y,zz in [(60,70,50),(90,35,55),(120,30,30),(80,55,45),(100,45,35)]]]),
 (6,9,"समीकरणे",65,e(equation,12)), (6,11,"दशांश अपूर्णांक",78,e(dec_up)), (6,12,"नफा-तोटा",84,e(profit)), (6,13,"शेकडेवारी",90,e(percent,12)),
 (6,15,"परिमिती व क्षेत्रफळ",108,e(area,12)), (6,16,"बौधायन-पायथागोरस सिद्धांत",122,e(pyth,8)), (6,17,"बँक व सरळव्याज",127,e(interest)),

 (7,2,"पूर्णांक संख्यांचा गुणाकार व भागाकार",11,m(z(int_mul),z(int_div),k=6)), (7,3,"मसावि - लसावि",15,m(z(lambda:hcf(True)),z(lambda:lcm(True)),k=6)),
 (7,4,"कोन व कोनांच्या जोड्या",24,e(comp,12)), (7,5,"परिमेय संख्या व त्यांवरील क्रिया",34,e(rational_mul,12)), (7,6,"घातांक",43,e(powers,12)),
 (7,8,"बैजिक राशी व त्यांवरील क्रिया",55,e(like_terms)), (7,9,"समप्रमाण आणि व्यस्तप्रमाण",63,e(proportion,12)), (7,10,"बँक व सरळव्याज",69,e(interest)),
 (7,11,"वर्तुळ",75,e(circle7)), (7,12,"परिमिती व क्षेत्रफळ",80,e(area,12)), (7,13,"पायथागोरसचा सिद्धांत",87,e(pyth,8)),
 (7,14,"बैजिक सूत्रे - वर्ग विस्तार",91,e(sq_expand)), (7,15,"सांख्यिकी",95,e(mean,8)),

 (8,1,"परिमेय व अपरिमेय संख्या",1,m(irrational,terminating,k=6)), (8,2,"समांतर रेषा व छेदिका",7,e(transversal,12)), (8,3,"घातांक व घनमूळ",14,m(cube_root,frac_power,k=6)),
 (8,4,"त्रिकोणाचे शिरोलंब व मध्यगा",19,e(centroid,8)), (8,5,"विस्तार सूत्रे",23,m(lambda i:xab(0),sq_expand,k=6)), (8,6,"बैजिक राशींचे अवयव",29,m(lambda i:xab(1),diff_sq,k=6)),
 (8,7,"चलन",35,e(variation)), (8,8,"चौकोन रचना व चौकोनाचे प्रकार",41,e(quad_angle)), (8,9,"सूट व कमिशन",51,e(discount)), (8,10,"बहुपदींचा भागाकार",61,e(poly_div)),
 (8,11,"सांख्यिकी",67,e(percent_bar,8)), (8,12,"एकचल समीकरणे",75,e(lin,12)), (8,13,"त्रिकोणांची एकरूपता",81,e(congr,4)), (8,14,"चक्रवाढ व्याज",88,e(compound)),
 (8,15,"क्षेत्रफळ",94,e(area8,12)), (8,16,"पृष्ठफळ व घनफळ",106,e(solids8,12)), (8,17,"वर्तुळ - जीवा व कंस",114,e(chord)),

 (9,1,"संच (भाग १)",1,e(sets,12)), (9,2,"वास्तव संख्या (भाग १)",19,m(surd,absval,irrational,k=4)), (9,3,"बहुपदी (भाग १)",36,e(poly,12)),
 (9,4,"गुणोत्तर व प्रमाण (भाग १)",57,e(mean_prop)), (9,5,"दोन चलांतील रेषीय समीकरणे (भाग १)",80,e(two_var)), (9,6,"अर्थनियोजन (भाग १)",93,e(finance)),
 (9,7,"सांख्यिकी (भाग १)",108,m(mean,median,mode,k=4)),
 (9,1,"भूमितीतील मूलभूत संबोध (भाग २)",1,e(distance)), (9,2,"समांतर रेषा (भाग २)",13,e(transversal,12)), (9,3,"त्रिकोण (भाग २)",24,e(tri,12)),
 (9,5,"चौकोन (भाग २)",57,m(quad_angle,midline,k=6)), (9,6,"वर्तुळ (भाग २)",76,e(chord)), (9,7,"निर्देशक भूमिती (भाग २)",88,e(coord,12)),
 (9,8,"त्रिकोणमिती (भाग २)",100,m(trig,trig_std,k=6)), (9,9,"पृष्ठफळ व घनफळ (भाग २)",114,e(solids9,12)),
]
MISSING.update({
 6: ["१०. जादुई गणित - १", "१४. भौमितिक रचना", "१८. माहितीचे सादरीकरण", "१९. जादुई गणित - २"],
 7: ["१. भौमितिक रचना", "७. जोडस्तंभालेख"],
 8: [],
 9: ["भाग २: ४. त्रिकोण रचना"]})
