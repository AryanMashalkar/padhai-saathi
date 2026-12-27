// Prepared answers to questions children often ask, a simpler telling of every lesson, and small sums worked
// out by code. No language model: a question is answered only when every word of it is accounted for.
//
// DRAFT: the Marathi here was written by an AI assistant and has NOT been checked by a teacher.

// Words that may stand around a question without changing what it asks.
export const AROUND =
  "का काय कसा कशी कसे कशाला कशासाठी कशामुळे कशाने म्हणून म्हणजे किती कोण कोणता कोणती कोणते मध्ये मधे मधील आणि व असते असतो असतात आहे आहेत होते होतो होतात होती येते येतो मला सांग सांगा समजव तू तर पण हे हा ही" +
  " ka kay kasa kashi kase kashala mhanun mhanje kiti kon asto aste hote hoto mala sang aani ani madhe";

// need: each group must have at least one of its words in the question; allow: other words that may appear.
// The first entry that fits wins, and entries of the lesson on screen are tried first.
export const FAQ = [
  { id: "borrow_why", skill: "m_sub_borrow", q: "हातचा का घेतात?",
    need: ["हातचा हातच्या हातच hatcha", "वजाबाकी वजाबाकीत वजा vajabaki"], allow: "घेतात घेतो घ्यायचा घ्यावा लागतो ghetat",
    mr: "वरच्या एककातून खालचा एकक काढता येत नाही, तेव्हा दशकातला एक गठ्ठा सोडतात. त्याच्या १० सुट्या काड्या होतात. मग वजाबाकी करता येते. जसे ३२ मधून १५ काढताना १२ सुट्यांतून ५ काढतो.",
    en: "When the top ones are fewer than the ones to take away, one ten is opened into 10 ones. Then you can subtract. In 32 − 15, take 5 from 12 ones." },
  { id: "carry_why", skill: "m_add_carry", q: "हातचा का घेतात?",
    need: ["हातचा हातच्या हातच hatcha", "का कशाला कशासाठी घेतात घेतो घ्यायचा घ्यावा ka ghetat"], allow: "लागतो बेरीज बेरजेत berij",
    mr: "एककाच्या जागी एकच अंक लिहिता येतो. सुट्या काड्या दहा किंवा जास्त झाल्या की त्यांतल्या दहांचा एक गठ्ठा करतात. तो गठ्ठा म्हणजे १ दशक, म्हणून तो दशकांत मिळवतात. यालाच हातचा म्हणतात.",
    en: "Only one digit fits in the ones place. Ten loose sticks make one bundle, which is 1 ten, so it is added to the tens. That is the carry." },
  // on the subtraction lesson the same short question is about borrowing
  { id: "borrow_here", skill: "m_sub_borrow", q: "हातचा का घेतात?",
    need: ["हातचा हातच्या हातच hatcha", "का कशाला कशासाठी घेतात घेतो घ्यायचा घ्यावा ka ghetat"], allow: "लागतो",
    mr: "वरच्या एककातून खालचा एकक काढता येत नाही, तेव्हा दशकातला एक गठ्ठा सोडतात. त्याच्या १० सुट्या काड्या होतात. मग वजाबाकी करता येते.",
    en: "When the top ones are fewer than the ones to take away, one ten is opened into 10 ones. Then you can subtract." },
  { id: "borrow_small", skill: "m_sub_borrow", q: "वरचा एकक लहान असेल तर काय करायचे?",
    need: ["वरचा वरचे", "लहान"], allow: "एकक अंक असेल करायचे करावे करू",
    mr: "वरचा एकक लहान असेल तर दशकातला एक गठ्ठा सोड. त्याच्या १० सुट्या काड्या होतात. त्या वरच्या सुट्यांत मिळव. मग काढ.",
    en: "If the top ones digit is smaller, open one ten into 10 ones, add them to the top ones, then subtract." },
  { id: "place_ten", skill: "m_place_value", q: "१ दशक म्हणजे किती एकक?",
    need: ["दशक dashak", "एकक सुट्या ekak"], allow: "1 मध्ये",
    mr: "१ दशक म्हणजे १० एकक. दहा सुट्या काड्या बांधल्या की एक गठ्ठा होतो.", en: "1 ten is 10 ones. Ten loose sticks tied together make one bundle." },
  { id: "place_value", skill: "m_place_value", q: "२४ मध्ये २ ची किंमत किती?",
    need: ["24", "2", "किंमत kimmat"], allow: "ची चा",
    mr: "२४ मध्ये २ हा दशकाच्या जागी आहे. म्हणून त्याची किंमत २० आहे. ४ हा एककाच्या जागी आहे, त्याची किंमत ४ आहे.",
    en: "In 24 the 2 is in the tens place, so it is worth 20. The 4 is worth 4." },
  { id: "fraction_bottom", skill: "m_fraction", q: "खालचा अंक काय सांगतो?",
    need: ["खालचा छेद chhed"], allow: "अंक सांगतो अपूर्णांकातला अपूर्णांकात",
    mr: "अपूर्णांकातला खालचा अंक म्हणजे छेद. तो सांगतो एकूण किती समान भाग केले. वरचा अंक म्हणजे अंश. तो सांगतो त्यांतले किती भाग घेतले.",
    en: "The bottom number, the denominator, says how many equal parts there are. The top number says how many are taken." },
  { id: "area_how", skill: "d3_area", q: "क्षेत्रफळ कसे काढायचे?",
    need: ["क्षेत्रफळ kshetraphal kshetrafal", "काढायचे काढावे काढतात मोजायचे मोजतात काढू kadhaycha mojaycha"], allow: "आयताचे आयत",
    mr: "आधी एका ओळीत किती चौरस आहेत ते मोज. मग ओळी मोज. ३ ओळींत प्रत्येकी ४ चौरस असतील तर ४ + ४ + ४ = १२ चौरस.",
    en: "Count the squares in one row, then count the rows. 3 rows of 4 make 4 + 4 + 4 = 12 squares." },
  { id: "leaf_green", skill: "d3_plant", q: "पान हिरवे का असते?",
    need: ["पान पाने पानं paan pan", "हिरवे हिरवा हिरव्या हिरवं hirve"], allow: "रंग रंगाचे दिसते दिसतात झाडाचे झाडाची",
    mr: "पानात हिरव्या रंगाचा एक पदार्थ असतो. त्याला हरितद्रव्य म्हणतात. त्यामुळे पान हिरवे दिसते. हरितद्रव्याच्या मदतीने पान सूर्याच्या उजेडात अन्न तयार करते.",
    en: "A leaf holds a green substance called chlorophyll, which makes it look green. With its help the leaf makes food in sunlight." },
  { id: "plant_water", skill: "d3_plant", q: "झाडाला पाणी का लागते?",
    need: ["झाड झाडाला झाडांना झाडे वनस्पती वनस्पतीला रोपाला jhad jhadala", "पाणी pani paani"], allow: "लागते लागतं हवे देतात द्यावे द्यायचे lagte",
    mr: "झाडाला अन्न तयार करायला पाणी लागते. पाण्यामुळे झाड ताजे राहते, कोमेजत नाही. मातीतले पोषक पदार्थही पाण्याबरोबर झाडात येतात. मूळ पाणी घेते आणि खोड ते पानांपर्यंत नेते.",
    en: "A plant needs water to make food and to stay fresh. Water also carries nutrients from the soil. The root takes it in and the stem carries it to the leaves." },
  { id: "root_job", skill: "d3_plant", q: "मूळ काय काम करते?",
    need: ["मूळ मुळे mul"], allow: "काम करते करतात चे",
    mr: "मूळ मातीतून पाणी घेते. ते झाडाला मातीत घट्ट धरून ठेवते.", en: "The root takes water from the soil and holds the plant firmly in the ground." },
  { id: "night_why", skill: "d3_daynight", q: "रात्र का होते?",
    need: ["रात्र रात्री ratra ratri", "का कशी कशामुळे कशाने ka kashi"], allow: "पडते",
    mr: "पृथ्वी स्वतःभोवती फिरते. आपले गाव सूर्याच्या उलट बाजूला गेले की तिथे सूर्याचा उजेड पोहोचत नाही. तेव्हा रात्र होते.",
    en: "The Earth turns on itself. When our village is on the side away from the Sun, sunlight does not reach it, and it is night." },
  { id: "sun_moves", skill: "d3_daynight", q: "सूर्य फिरताना का दिसतो?",
    need: ["सूर्य surya", "फिरताना फिरतो सरकतो सरकताना"], allow: "दिसतो आपल्याला आकाशात",
    mr: "पृथ्वी स्वतःभोवती फिरते आणि आपण तिच्याबरोबर फिरतो. म्हणून सूर्य आकाशात सरकताना दिसतो. दिवस आणि रात्र पृथ्वीच्या या फिरण्यामुळे होतात.",
    en: "We turn with the Earth, so the Sun seems to move across the sky. This turning makes day and night." },
  { id: "steam_how", skill: "d3_matter", q: "वाफ कशी होते?",
    need: ["वाफ vaf vaaf", "कशी होते बनते तयार kashi"], allow: "पाण्याची पाणी पाण्याची पासून",
    mr: "पाणी तापवले की त्याची हळूहळू वाफ होते. पाणी उकळले की वाफ भरपूर आणि पटकन होते. वाफ म्हणजे पाण्याची वायू अवस्था.",
    en: "Heated water turns into vapour; when it boils this happens fast. Vapour is water as a gas." },
  { id: "ice_melt", skill: "d3_matter", q: "बर्फ का वितळतो?",
    need: ["बर्फ barf", "वितळतो वितळते वितळला विरघळतो vitalto"], allow: "",
    mr: "बर्फाला उष्णता मिळाली की त्याचे पाणी होते. यालाच वितळणे म्हणतात.", en: "When ice gets heat it becomes water. This is melting." },
  { id: "tree_alive", skill: "d3_living", q: "झाड सजीव आहे का?",
    need: ["झाड झाडे jhad", "सजीव जिवंत sajiv"], allow: "",
    mr: "हो, झाड सजीव आहे. ते वाढते, अन्न तयार करते, श्वास घेते आणि बीपासून नवीन झाड उगवते.",
    en: "Yes, a tree is living. It grows, makes food, breathes, and new trees come from its seeds." },
  { id: "letters_gh", skill: "r_letters", q: "घ आणि ध मध्ये फरक काय?",
    need: ["घ", "ध"], allow: "फरक अक्षर अक्षरात",
    mr: "‘ध’ च्या वरच्या टोकाला डावीकडे लहान गाठ असते. ‘घ’ ला तशी गाठ नसते. दोन्ही अक्षरे लिहून बघ.",
    en: "‘ध’ has a small loop at its top left; ‘घ’ does not. Write both and compare." },
];

// Questions offered as buttons for each lesson. Every one has a prepared answer (tests/test_brain.py asks them all).
export const SUGGEST = {
  m_count_100: ["३९ च्या नंतर कोणती संख्या येते?", "५० च्या आधी कोणती संख्या येते?"],
  m_place_value: ["१ दशक म्हणजे किती एकक?", "२४ मध्ये २ ची किंमत किती?"],
  m_compare: ["३८ आणि ६१ मध्ये मोठे कोण?", "लहान-मोठी संख्या कशी ओळखायची?"],
  m_add_no_carry: ["३२ अधिक ४५ किती?", "बेरीज म्हणजे काय?"],
  m_sub_no_borrow: ["७८ वजा ३५ किती?", "वजाबाकी म्हणजे काय?"],
  m_add_carry: ["हातचा का घेतात?", "२७ अधिक १५ किती?"],
  m_sub_borrow: ["हातचा का घेतात?", "वरचा एकक लहान असेल तर काय करायचे?"],
  m_mul_groups: ["७ गुणिले ८ किती?", "गुणाकार म्हणजे काय?"],
  m_division: ["१२ भागिले ३ किती?", "भागाकार म्हणजे काय?"],
  m_fraction: ["१/२ आणि १/४ मध्ये मोठे कोण?", "खालचा अंक काय सांगतो?"],
  m_mul_2digit: ["२४ गुणिले ३ किती?"],
  m_word_problem: ["शाब्दिक उदाहरण कसे सोडवायचे?"],
  d3_area: ["क्षेत्रफळ कसे काढायचे?", "क्षेत्रफळ म्हणजे काय?"],
  d3_plant: ["पान हिरवे का असते?", "झाडाला पाणी का लागते?", "मूळ काय काम करते?"],
  d3_daynight: ["रात्र का होते?", "सूर्य फिरताना का दिसतो?"],
  d3_matter: ["वाफ कशी होते?", "बर्फ का वितळतो?"],
  d3_living: ["झाड सजीव आहे का?", "सजीव म्हणजे काय?"],
  r_letters: ["घ आणि ध मध्ये फरक काय?"],
  r_words: ["शब्द कसा वाचायचा?"],
  r_sentence: ["वाक्य कसे वाचायचे?"],
  r_passage: ["उतारा कसा वाचायचा?"],
};
export const SUGGEST_ANY = ["७ गुणिले ८ किती?", "१/२ आणि १/४ मध्ये मोठे कोण?", "पान हिरवे का असते?"];

// "मला समजले नाही": the same lesson in fewer and easier words.
export const SIMPLE = {
  m_count_100: ["संख्या एक-एक वाढतात. ८ नंतर ९, मग १०. ३९ मध्ये एक मिळवला की ४० होतात.", "Numbers grow one at a time. After 39 comes 40."],
  m_place_value: ["दहा काड्या एकत्र बांध. तो एक गठ्ठा. २३ म्हणजे २ गठ्ठे आणि ३ सुट्या काड्या.", "Tie ten sticks into one bundle. 23 is 2 bundles and 3 loose sticks."],
  m_compare: ["आधी गठ्ठे बघ. ज्याच्याकडे जास्त गठ्ठे, ती संख्या मोठी. ५२ आणि २९ मध्ये ५२ मोठी.", "Look at the tens first. 52 is bigger than 29."],
  m_add_no_carry: ["दोन ढीग एकत्र कर आणि मोज. २ काड्या आणि ३ काड्या मिळून ५ काड्या.", "Put two heaps together and count. 2 and 3 make 5."],
  m_sub_no_borrow: ["काही काढून टाक आणि उरलेले मोज. ५ काड्यांतून २ काढल्या, ३ उरल्या.", "Take some away and count what is left. 5 take away 2 leaves 3."],
  m_add_carry: ["सुट्या काड्या मोज. दहा झाल्या की त्यांचा गठ्ठा बांध. तो गठ्ठा गठ्ठ्यांसोबत ठेव.", "Count the loose sticks. When there are ten, tie them and put the bundle with the bundles."],
  m_sub_borrow: ["सुट्या काड्या कमी पडल्या तर एक गठ्ठा सोड. आता दहा सुट्या काड्या जास्त मिळाल्या. मग काढ.", "If you run short of loose sticks, open one bundle. Now take away."],
  m_mul_groups: ["सारखे गट कर. २ ताटल्यांत ३-३ लाडू. ३ + ३ = ६. यालाच २ × ३ म्हणतात.", "Make equal groups. 3 + 3 = 6 is written 2 × 3."],
  m_division: ["एक-एक लाडू सगळ्यांना वाटत जा. ६ लाडू २ मुलांत वाटले तर प्रत्येकाला ३.", "Deal them one at a time. 6 shared by 2 gives 3 each."],
  m_fraction: ["एक भाकरी घे. तिचे २ सारखे तुकडे कर. त्यांतला एक तुकडा म्हणजे अर्धा, म्हणजे १/२.", "Cut a bhakri into 2 equal pieces. One piece is half, 1/2."],
  m_mul_2digit: ["मोठ्या संख्येचे दोन भाग कर. १२ × २ म्हणजे १० × २ आणि २ × २. २० + ४ = २४.", "Split the big number: 12 × 2 is 20 + 4 = 24."],
  m_word_problem: ["गोष्ट पुन्हा वाच. हातात वस्तू घेऊन करून बघ. वाढले तर बेरीज, कमी झाले तर वजाबाकी.", "Act the story out. More means add, fewer means subtract."],
  d3_area: ["आकृतीत लहान चौरस ठेव. ते मोज. जेवढे चौरस बसले, तेवढे क्षेत्रफळ.", "Fill the shape with small squares and count them. That is the area."],
  d3_plant: ["मूळ पाणी पिते. खोड ते वर नेते. पान अन्न करते. फुलाचे फळ होते.", "Root drinks, stem carries, leaf makes food, flower becomes fruit."],
  d3_daynight: ["चेंडू म्हणजे पृथ्वी आणि विजेरी म्हणजे सूर्य असे समज. उजेडाकडची बाजू दिवस, मागची बाजू रात्र.", "Think of a ball and a torch. The lit side is day, the back is night."],
  d3_matter: ["बर्फ घट्ट असतो. तापवला की पाणी होते. पाणी तापवले की वाफ होऊन वर जाते.", "Ice is hard. Heat makes it water; more heat makes vapour."],
  d3_living: ["जे वाढते आणि ज्याला अन्न लागते, ते सजीव. कुत्रा वाढतो, दगड वाढत नाही.", "What grows and needs food is living. A dog grows; a stone does not."],
  r_letters: ["एक अक्षर घे. त्याला बोटाने गिरव आणि त्याचा आवाज म्हण.", "Take one letter, trace it and say its sound."],
  r_words: ["शब्दाचे लहान तुकडे कर. क + म + ळ = कमळ. आधी तुकडे म्हण, मग पूर्ण शब्द.", "Break the word into sounds, then say it whole."],
  r_sentence: ["एक-एक शब्द वाच. मग विचार: कोण? काय केले?", "Read word by word, then ask: who did what?"],
  r_passage: ["एक वाक्य वाच आणि थांब. काय झाले ते स्वतःच्या शब्दांत सांग. मग पुढचे वाक्य वाच.", "Read one sentence, stop, tell it in your own words, then go on."],
};

// ---------------------------------------------------------------- small sums, worked out here
const D = "०१२३४५६७८९";
const mr = (n) => String(n).replace(/\d/g, (d) => D[d]);
const latin = (text) => text.normalize("NFC").toLowerCase().replace(/[०-९]/g, (d) => D.indexOf(d)).replace(/[\u200b-\u200d]/g, "").trim();
const TAIL = String.raw`\s*(?:=\s*)?(?:(?:म्हणजे\s*)?(?:किती|काय)(?:\s*(?:होते|होतात|येते|येतात|आहे|आहेत))?|kiti)?\s*[?.!]*$`;
const N = String.raw`(\d{1,4})`;
const OPS = [
  ["×", String.raw`(?:गुणिले|गुणीले|×|x|\*|gunile)`], ["+", String.raw`(?:अधिक|\+|adhik|plus)`],
  ["−", String.raw`(?:वजा|−|-|vaja|minus)`], ["÷", String.raw`(?:भागिले|भागीले|÷|bhagile)`],
].map(([op, words]) => [op, new RegExp(`^${N}\\s*${words}\\s*${N}${TAIL}`)]);
const PAIR = String.raw`\s*(?:आणि|व|की|किंवा|,|aani|ani)\s*`;
const WHICH = String.raw`\s*(?:या\s*)?(?:मध्ये|मधे|पैकी|यांत|यात|madhe)?\s*(?:सर्वात\s*)?(मोठ|लहान|moth|lahan)\S*(?:\s*(?:अपूर्णांक|संख्या|भाग))?\s*(?:कोण|कोणता|कोणती|कोणते|काय|kon)?(?:\s*(?:आहे|असतो|असते))?\s*[?.!]*$`;
const FRACTION = String.raw`(\d{1,2})\s*/\s*(\d{1,2})`;
const BIGGER_FRACTION = new RegExp(`^${FRACTION}${PAIR}${FRACTION}${WHICH}`);
const BIGGER_NUMBER = new RegExp(`^${N}${PAIR}${N}${WHICH}`);
const NEIGHBOUR = new RegExp(`^${N}\\s*(?:च्या\\s*|नंतर\\s*)?(नंतर|पुढे|पुढची|पुढची संख्या|आधी|अगोदर|मागे|मागची)\\S*(?:\\s*(?:कोणती|काय|किती))?(?:\\s*संख्या)?(?:\\s*(?:येते|असते|आहे))?\\s*[?.!]*$`);

// Returns { mr, en } when the whole message is one small sum or comparison, else null.
export function sum(question) {
  const text = latin(question);
  let m;
  for (const [op, pattern] of OPS) {
    if (!(m = text.match(pattern))) continue;
    const a = Number(m[1]), b = Number(m[2]), head = `${mr(a)} ${op} ${mr(b)}`;
    if (op === "+") return { mr: `${head} = ${mr(a + b)}.`, en: `${a} + ${b} = ${a + b}.` };
    if (op === "−") return a >= b ? { mr: `${head} = ${mr(a - b)}.`, en: `${a} − ${b} = ${a - b}.` }
      : { mr: `${mr(a)} ही संख्या ${mr(b)} पेक्षा लहान आहे. अशी वजाबाकी तू पुढच्या वर्गात शिकशील.`, en: `${a} is smaller than ${b}. You will learn this kind of subtraction later.` };
    if (op === "×") {
      const groups = a >= 2 && a <= 10 && b <= 20 ? ` म्हणजे ${mr(b)} चे ${mr(a)} गट: ${Array(a).fill(mr(b)).join(" + ")} = ${mr(a * b)}.` : "";
      return { mr: `${head} = ${mr(a * b)}.${groups}`, en: `${a} × ${b} = ${a * b}.` };
    }
    if (!b) return { mr: "शून्याने भाग देता येत नाही.", en: "We cannot divide by zero." };
    const q = Math.floor(a / b), r = a % b;
    return r ? { mr: `${head}: भागाकार ${mr(q)} आणि बाकी ${mr(r)}.`, en: `${a} ÷ ${b}: ${q}, remainder ${r}.` }
      : { mr: `${head} = ${mr(q)}.`, en: `${a} ÷ ${b} = ${q}.` };
  }
  if ((m = text.match(BIGGER_FRACTION))) {
    const [a, b, c, d] = m.slice(1, 5).map(Number), small = /^(लहान|lahan)/.test(m[5]);
    if (!b || !d || a > b || c > d) return null;
    const one = `${mr(a)}/${mr(b)}`, two = `${mr(c)}/${mr(d)}`, diff = a * d - c * b;
    if (!diff) return { mr: `${one} आणि ${two} सारखेच आहेत.`, en: `${a}/${b} and ${c}/${d} are equal.` };
    const win = (diff > 0) !== small ? one : two, winEn = (diff > 0) !== small ? `${a}/${b}` : `${c}/${d}`;
    const why = a === 1 && c === 1 && b !== d
      ? ` एकाच भाकरीचे जास्त समान भाग केले की प्रत्येक भाग लहान होतो. म्हणून ${mr(Math.max(b, d))} भागांपैकी एक भाग हा ${mr(Math.min(b, d))} भागांपैकी एका भागापेक्षा लहान असतो.` : "";
    return { mr: `${one} आणि ${two} मध्ये ${win} ${small ? "लहान" : "मोठा"} आहे.${why}`, en: `${winEn} is ${small ? "smaller" : "bigger"}.` };
  }
  if ((m = text.match(BIGGER_NUMBER))) {
    const a = Number(m[1]), b = Number(m[2]), small = /^(लहान|lahan)/.test(m[3]);
    if (a === b) return { mr: "दोन्ही संख्या सारख्याच आहेत.", en: "The two numbers are equal." };
    const win = (a > b) !== small ? a : b;
    return { mr: `${mr(a)} आणि ${mr(b)} मध्ये ${mr(win)} ${small ? "लहान" : "मोठी"} आहे.`, en: `${win} is ${small ? "smaller" : "bigger"}.` };
  }
  if ((m = text.match(NEIGHBOUR))) {
    const n = Number(m[1]), before = /आधी|अगोदर|माग/.test(m[2]), value = n + (before ? -1 : 1);
    if (value < 0) return null;
    return { mr: `${mr(n)} च्या ${before ? "आधी" : "नंतर"} ${mr(value)} येते.`, en: `${value} comes ${before ? "before" : "after"} ${n}.` };
  }
  return null;
}
