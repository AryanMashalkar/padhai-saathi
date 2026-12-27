"""Practice topics beyond the Marathi Class 3-5 pack. DRAFT: no teacher has checked any of it, and it is not
matched to the chapters of any board. Maths answers are worked out by code; other answers are hand-written."""
import random
import re

HINT_FALLBACK = "Read the question again slowly. If you are stuck, ask your teacher."
skills, misconceptions, items, hints = [], {}, [], {}


def mistake(key, skill, mr, en):
    misconceptions.setdefault(key, {"id": key, "root_skill": skill, "name": {"mr": mr, "en": en}})


def topic(skill, subject, grade, mr, en, hint, before=()):
    skills.append({"id": skill, "subject": subject, "grade": grade, "name": {"mr": mr, "en": en}, "prerequisites": list(before)})
    hints[skill] = hint


def question(skill, prompt, answer, wrong, rng):
    """wrong: (text, misconception or None) pairs. Extra or repeated ones are dropped."""
    options, seen = [(str(answer), None)], {str(answer)}
    for text, why in wrong:
        if str(text) not in seen and len(options) < 4:
            options.append((str(text), why))
            seen.add(str(text))
    assert len(options) == 4, (skill, prompt, options)
    rng.shuffle(options)
    number = sum(i["skill"] == skill for i in items) + 1
    items.append({"id": f"{skill}_{number}", "skill": skill, "prompt": {"mr": prompt, "en": prompt},
                  "answer": "abcd"[[t for t, _ in options].index(str(answer))],
                  "options": [{"id": k, "text": t, "misconception": w} for k, (t, w) in zip("abcd", options)]})


def near(value, rng):
    """Plain wrong numbers to fill the remaining options."""
    steps = [1, -1, 10, -10, 2, -2, 5, 11]
    rng.shuffle(steps)
    return [(value + s, None) for s in steps if value + s >= 0]


def maths():
    rng = random.Random(1)
    def make(skill, count, build):
        for _ in range(count):
            prompt, answer, wrong = build()
            fill = near(answer, rng) if isinstance(answer, int) else []
            question(skill, prompt, answer, wrong + fill, rng)

    topic("x_add", "maths_plus", 1, "१० पर्यंत बेरीज", "Adding up to 10", "Count the two groups together.")
    def add():
        a, b = rng.randint(2, 6), rng.randint(1, 4)
        return f"{a} + {b} = ?", a + b, [(abs(a - b), "x_wrong_op")]
    mistake("x_wrong_op", "x_add", "चिन्ह न पाहणे", "Uses the wrong operation")
    make("x_add", 8, add)

    topic("x_sub", "maths_plus", 1, "२० पर्यंत वजाबाकी", "Taking away up to 20", "Start with the bigger number and count back.", ["x_add"])
    def sub():
        a, b = rng.randint(9, 20), rng.randint(2, 8)
        return f"{a} − {b} = ?", a - b, [(a + b, "x_wrong_op")]
    make("x_sub", 8, sub)

    topic("x_carry", "maths_plus", 2, "हातच्याची बेरीज", "Adding with carrying", "When the ones make ten or more, move one ten across.", ["x_add"])
    mistake("x_no_carry", "x_carry", "हातचा विसरणे", "Forgets to carry")
    def carry():
        a, b = rng.randint(1, 4) * 10 + rng.randint(5, 9), rng.randint(1, 4) * 10 + rng.randint(5, 9)
        return f"{a} + {b} = ?", a + b, [(a + b - 10, "x_no_carry")]
    make("x_carry", 8, carry)

    topic("x_borrow", "maths_plus", 3, "हातच्याची वजाबाकी", "Taking away with borrowing", "If the top digit is smaller, open one ten first.", ["x_sub", "x_carry"])
    mistake("x_flip", "x_borrow", "लहान अंक मोठ्यातून वजा करणे", "Takes the smaller digit from the bigger one")
    def borrow():
        t, u = rng.randint(5, 9), rng.randint(1, 4)
        a, b = t * 10 + u, rng.randint(1, t - 2) * 10 + rng.randint(u + 1, 9)
        flipped = (a // 10 - b // 10) * 10 + (b % 10 - u)
        return f"{a} − {b} = ?", a - b, [(flipped, "x_flip")]
    make("x_borrow", 8, borrow)

    topic("x_tables", "maths_plus", 3, "पाढे", "Multiplication tables", "Think of equal groups and add them.", ["x_carry"])
    mistake("x_adds_times", "x_tables", "गुणाकाराऐवजी बेरीज करणे", "Adds instead of multiplying")
    def tables():
        a, b = rng.randint(3, 9), rng.randint(4, 9)
        return f"{a} × {b} = ?", a * b, [(a + b, "x_adds_times"), (a * (b - 1), None)]
    make("x_tables", 10, tables)

    topic("x_divide", "maths_plus", 4, "भागाकार", "Division", "Ask which table reaches the number.", ["x_tables", "x_borrow"])
    mistake("x_subtracts_divide", "x_divide", "भागाकाराऐवजी वजाबाकी करणे", "Subtracts instead of dividing")
    def divide():
        a, b = rng.randint(3, 9), rng.randint(3, 9)
        return f"{a * b} ÷ {a} = ?", b, [(a * b - a, "x_subtracts_divide")]
    make("x_divide", 8, divide)

    topic("x_order", "maths_plus", 5, "क्रियांचा क्रम", "Order of operations", "Do multiplication and division before addition.", ["x_tables"])
    mistake("x_left_right", "x_order", "डावीकडून उजवीकडे सरळ सोडवणे", "Works strictly left to right")
    def order():
        a, b, c = rng.randint(2, 9), rng.randint(2, 9), rng.randint(3, 9)
        return f"{a} + {b} × {c} = ?", a + b * c, [((a + b) * c, "x_left_right")]
    make("x_order", 8, order)

    topic("x_fraction", "maths_plus", 5, "अपूर्णांकांची बेरीज", "Adding fractions", "The size of the parts does not change when you add them.", ["x_divide"])
    mistake("x_adds_bottom", "x_fraction", "छेदांचीही बेरीज करणे", "Adds the bottom numbers too")
    def fraction():
        d = rng.randint(5, 13)
        a, b = rng.randint(1, d // 2), rng.randint(1, (d - 1) // 2)
        return f"{a}/{d} + {b}/{d} = ?", f"{a + b}/{d}", [(f"{a + b}/{2 * d}", "x_adds_bottom"), (f"{a * b}/{d}", None),
            (f"{a + b + 1}/{d}", None), (f"{a + b}/{d + 1}", None), (f"{a + b + 2}/{d}", None)]
    make("x_fraction", 8, fraction)

    topic("x_decimal", "maths_plus", 5, "दशांश बेरीज", "Adding decimals", "Line up the decimal points first.", ["x_carry"])
    mistake("x_decimal_align", "x_decimal", "दशांश चिन्ह न जुळवणे", "Does not line up the decimal points")
    def decimal():
        a, b = rng.randint(11, 89), rng.randint(2, 9)  # a tenths-number and a hundredths-number
        show = lambda h: f"{h / 100:.2f}"
        return f"{a / 10:.1f} + {b / 100:.2f} = ?", show(a * 10 + b), [(show((a + b) * 10), "x_decimal_align"),
            (show(a + b), None), (show(a * 10 + b + 10), None), (show(a * 10 + b + 1), None), (show(a * 10 + b + 100), None)]
    make("x_decimal", 8, decimal)

    topic("x_area", "maths_plus", 5, "क्षेत्रफळ", "Area of a rectangle", "Area is the space inside. Count the unit squares.", ["x_tables"])
    mistake("x_perimeter_for_area", "x_area", "क्षेत्रफळाऐवजी परिमिती काढणे", "Finds the perimeter instead of the area")
    def area():
        a, b = rng.randint(5, 12), rng.randint(3, 9)
        return f"Area of a rectangle {a} cm by {b} cm (sq cm)?", a * b, [(2 * (a + b), "x_perimeter_for_area"), (a + b, None)]
    make("x_area", 8, area)

    topic("x_percent", "maths_plus", 6, "शेकडेवारी", "Percentages", "Per cent means out of one hundred.", ["x_divide", "x_fraction"])
    mistake("x_percent_as_number", "x_percent", "टक्के म्हणजे तीच संख्या समजणे", "Treats the percent as the answer")
    def percent():
        p, n = rng.choice([10, 20, 25, 50]), rng.choice([40, 80, 120, 160, 240, 300])
        return f"{p}% of {n} = ?", n * p // 100, [(p, "x_percent_as_number"), (n - p, None)]
    make("x_percent", 8, percent)

    topic("x_integers", "maths_plus", 6, "पूर्णांक संख्या", "Negative numbers", "Picture a number line and move left or right.", ["x_borrow"])
    mistake("x_sign", "x_integers", "चिन्ह चुकणे", "Drops or flips the sign")
    for _ in range(8):
        a, b = rng.randint(2, 9), rng.randint(10, 19)
        question("x_integers", f"{a} + (−{b}) = ?", a - b, [(b - a, "x_sign"), (a + b, "x_sign"), (-(a + b), None), (a - b - 1, None), (a - b + 1, None)], rng)

    topic("x_equation", "maths_plus", 7, "सोपी समीकरणे", "Simple equations", "Do the same thing to both sides.", ["x_integers", "x_divide"])
    mistake("x_same_side", "x_equation", "बाजू बदलताना चिन्ह न बदलणे", "Moves a number across without changing the operation")
    def equation():
        x, a = rng.randint(3, 15), rng.randint(2, 12)
        return f"x + {a} = {x + a}. x = ?", x, [(x + 2 * a, "x_same_side")]
    make("x_equation", 8, equation)

    topic("x_power", "maths_plus", 8, "घातांक", "Powers", "The small number says how many times to multiply.", ["x_tables", "x_order"])
    mistake("x_power_times", "x_power", "घातांकाने गुणणे", "Multiplies the base by the power")
    for base, power in [(2, 3), (3, 3), (2, 4), (4, 3), (5, 3), (2, 5), (3, 4), (6, 3)]:
        question("x_power", f"{base} to the power {power} = ?", base**power, [(base * power, "x_power_times"), (base + power, None)] + near(base**power, rng), rng)


# skill, subject, class, Marathi name, English name, hint, then "question|right|wrong|wrong|wrong" rows
WRITTEN = [
("e_plural","english",2,"इंग्रजी अनेकवचन","Plurals","Think of saying it about two things.",[
 "Plural of 'box'|boxes|boxs|boxies|boxen","Plural of 'child'|children|childs|childes|childrens","Plural of 'leaf'|leaves|leafs|leafes|leavs","Plural of 'baby'|babies|babys|babyes|babis","Plural of 'mouse'|mice|mouses|mices|mouse's"]),
("e_article","english",3,"a, an, the","Articles","Listen to the first sound of the next word.",[
 "___ apple|an|a|two|many","___ umbrella|an|a|are|many","___ book on the table (one book)|a|an|are|some","___ sun rises in the east|The|A|An|Some","She waited for ___ hour|an|a|are|many"]),
("e_tense","english",4,"भूतकाळ","Past tense","The action already happened. Change the verb.",[
 "Yesterday I ___ to school.|went|go|goes|going","She ___ a letter last night.|wrote|write|writes|writing","They ___ cricket yesterday.|played|play|plays|playing","He ___ a mango an hour ago.|ate|eat|eats|eating","We ___ a film last Sunday.|saw|see|sees|seeing"]),
("h_opposite","hindi",3,"हिंदी विलोम","Hindi opposites","पहले शब्द का अर्थ सोचो, फिर उसका उल्टा।",[
 "‘दिन’ का विलोम|रात|सुबह|शाम|दोपहर","‘ऊपर’ का विलोम|नीचे|आगे|पीछे|बाहर","‘गरम’ का विलोम|ठंडा|मीठा|नरम|सूखा","‘आसान’ का विलोम|कठिन|सरल|छोटा|हल्का","‘आय’ का विलोम|व्यय|लाभ|धन|बचत"]),
("h_plural","hindi",4,"हिंदी बहुवचन","Hindi plurals","एक से ज़्यादा के लिए शब्द कैसे बदलता है?",[
 "‘लड़का’ का बहुवचन|लड़के|लड़कियाँ|लड़की|लड़काएँ","‘किताब’ का बहुवचन|किताबें|किताबे|किताबा|किताबी","‘लड़की’ का बहुवचन|लड़कियाँ|लड़के|लड़कीएँ|लड़कीयाँ","‘कमरा’ का बहुवचन|कमरे|कमराएँ|कमरियाँ|कमरी","‘माला’ का बहुवचन|मालाएँ|मालें|मालियाँ|माले"]),
("mr_opposite","marathi_plus",3,"मराठी विरुद्धार्थी शब्द","Marathi opposites","शब्दाचा अर्थ आठव आणि त्याच्या उलट विचार कर.",[
 "‘दिवस’ चा विरुद्धार्थी शब्द|रात्र|सकाळ|संध्याकाळ|दुपार","‘मोठा’ चा विरुद्धार्थी शब्द|लहान|उंच|जाड|लांब","‘वर’ चा विरुद्धार्थी शब्द|खाली|पुढे|मागे|बाहेर","‘गरम’ चा विरुद्धार्थी शब्द|थंड|गोड|मऊ|कोरडे","‘सोपे’ चा विरुद्धार्थी शब्द|कठीण|साधे|छोटे|हलके"]),
("s_living","science",1,"सजीव आणि निर्जीव","Living and non-living","Living things grow, breathe and need food.",[
 "Which is a living thing?|Tree|Stone|Chair|Spoon","Which is not living?|Table|Fish|Ant|Grass","Which grows by itself?|Puppy|Ball|Pencil|Shoe","Which needs food?|Cow|Clock|Bottle|Brick","Which can breathe?|Bird|Kite|Toy car|Cup"]),
("s_plant","science",3,"वनस्पतीचे भाग","Parts of a plant","Think about what each part does for the plant.",[
 "Which part takes in water from the soil?|Root|Leaf|Flower|Fruit","Which part makes most of the food?|Leaf|Root|Seed|Bark","Which part carries water up to the leaves?|Stem|Flower|Fruit|Seed","Which part becomes a fruit?|Flower|Root|Leaf|Thorn","What can grow into a new plant?|Seed|Petal|Thorn|Bark"],["s_living"]),
("s_body","science",4,"मानवी शरीर","The human body","Think about what the job is and where it happens.",[
 "Which organ pumps blood?|Heart|Lungs|Stomach|Brain","Which organs help us breathe?|Lungs|Kidneys|Liver|Heart","Which organ controls the body?|Brain|Stomach|Skin|Heart","Where is food mixed with acid?|Stomach|Lungs|Heart|Brain","Which organs make urine?|Kidneys|Lungs|Heart|Eyes"],["s_living"]),
("s_matter","science",5,"पदार्थाच्या अवस्था","States of matter","Ask if it keeps its shape, flows, or spreads everywhere.",[
 "Ice is a|solid|liquid|gas|flame","Water changing to vapour is called|evaporation|freezing|melting|condensation","Ice changing to water is called|melting|freezing|boiling|condensation","Vapour changing to water drops is called|condensation|evaporation|melting|freezing","Which has no fixed shape and no fixed volume?|Air|Stone|Milk|Wood"]),
("s_force","science",8,"बल आणि घर्षण","Force and friction","Think about pushes, pulls and rubbing.",[
 "The unit of force is the|newton|joule|watt|metre","The force that opposes sliding is|friction|magnetism|buoyancy|light","The force pulling objects towards the Earth is|gravity|friction|tension|pressure","Pressure is force divided by|area|mass|time|speed","Friction on a surface is usually greater when it is|rough|smooth|oiled|polished"],["s_matter"]),
("c_india","social",4,"आपला भारत","India","Picture the map of India and the national symbols.",[
 "Capital of India|New Delhi|Mumbai|Kolkata|Chennai","Capital of Maharashtra|Mumbai|Pune|Nashik|Sangli","National animal of India|Tiger|Lion|Elephant|Horse","National bird of India|Peacock|Parrot|Sparrow|Eagle","The Sun rises in the|east|west|north|south"]),
("c_civics","social",6,"आपले संविधान","Constitution basics","Think of who makes laws and who heads the government.",[
 "The Constitution of India came into force in|1950|1947|1942|1962","Who chaired the Constitution's drafting committee?|B. R. Ambedkar|M. K. Gandhi|Jawaharlal Nehru|Subhas Chandra Bose","The head of a village Gram Panchayat is the|Sarpanch|Mayor|Governor|Collector","The minimum voting age in India is|18|16|21|25","Parliament has the President, Lok Sabha and|Rajya Sabha|Vidhan Sabha|Supreme Court|Gram Sabha"],["c_india"]),
("c_history","social",7,"इतिहास","History","Place the person or event in its time.",[
 "India became independent in|1947|1950|1930|1857","Who founded Swarajya in Maharashtra?|Shivaji Maharaj|Ashoka|Akbar|Tipu Sultan","The Dandi March was about the tax on|salt|cloth|land|tea","The uprising of 1857 began at|Meerut|Pune|Madras|Surat","Which emperor turned to Buddhism after the Kalinga war?|Ashoka|Akbar|Babur|Harsha"],["c_india"]),
]


def written():
    rng = random.Random(2)
    for skill, subject, grade, mr, en, hint, rows, *before in WRITTEN:
        topic(skill, subject, grade, mr, en, hint, before[0] if before else [])
        for row in rows:
            prompt, answer, *wrong = row.split("|")
            question(skill, prompt, answer, [(w, None) for w in wrong], rng)


def build():
    if not skills:
        maths()
        written()
    return {"skills": skills, "misconceptions": list(misconceptions.values()), "items": items, "hints": hints}
