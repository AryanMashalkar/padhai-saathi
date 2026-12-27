// JavaScript port of padhai/safety.py (is_unsafe) and padhai/ask.py (card lookup). No language model.
// The word lists and patterns are not retyped here: build.py takes them from the Python modules, so
// there is one copy. tests/test_brain.py checks that both languages give the same answers.
import { AROUND, FAQ, SIMPLE, sum } from "./faq.mjs";

export function makeBrain(data) {
  const unsafe = new RegExp(data.unsafe);
  const ordinary = new RegExp(data.ordinary, "g");
  const stop = new Set(data.stop);
  // wordings the laptop's list misses; only answer() uses them, so isUnsafe stays equal to the laptop's
  const appUnsafe = data.appUnsafe?.length ? new RegExp(data.appUnsafe.join("|").normalize("NFC").replaceAll("\u0902", "")) : null;

  function plainWords(text) {
    text = text.normalize("NFC").toLowerCase().replace(/[\u200b-\u200d]/g, "").replaceAll("\u0902", "");
    return (text.match(/[\u0900-\u0963\u0966-\u097f]+|[a-z0-9]+/g) || []).join(" ");
  }
  const isUnsafe = (text) => unsafe.test(plainWords(text).replace(ordinary, " "));

  function words(text) {
    const t = plainWords(text).replaceAll("ee", "i").replaceAll("oo", "u").replaceAll("w", "v").replaceAll("z", "j");
    return t.replace(/([a-z])\1+/g, "$1").split(" ").filter(Boolean);
  }

  const onCard = (word, cardWords) => {
    if (cardWords.has(word)) return true;
    const shortest = word[0] >= "\u0900" && word[0] <= "\u097f" ? 4 : 6;
    for (const known of cardWords) if (known.length >= shortest && word.startsWith(known)) return true;
    return false;
  };

  function lookup(cards) {
    const prepared = cards.map((card) => [card, new Set(words([card.title.mr, card.title.en, ...card.keywords].join(" ")))]);
    return (question) => {
      const asked = new Set(words(question).filter((w) => !stop.has(w) && !/^\p{Nd}+$/u.test(w)));
      if (!asked.size) return null;
      const weight = new Map([...asked].map((w) => [w, Math.log(1 + prepared.length / (1 + prepared.filter(([, c]) => onCard(w, c)).length))]));
      let total = 0;
      for (const v of weight.values()) total += v;
      let best = null, bestCoverage = 0;
      for (const [card, cardWords] of prepared) {
        let sum = 0;
        for (const w of asked) if (onCard(w, cardWords)) sum += weight.get(w);
        if (sum / total > bestCoverage) { best = card; bestCoverage = sum / total; }
      }
      return bestCoverage >= 0.5 ? best : null;
    };
  }

  // The laptop's cards are searched first, exactly as on the laptop. The new science and area cards of this
  // 3D app are searched only when the laptop would have said "I have no answer".
  const first = lookup(data.cards), second = lookup(data.extraCards || []);

  // Only when both lookups decline: is the question about the lesson on screen? Every word that is not a
  // question word must belong to that lesson, and at least one must be a word of its card.
  const short = (w) => w.replaceAll("\u0940", "\u093f").replaceAll("\u0942", "\u0941"); // ी ू as ि ु
  const keys = (text) => words(text).map(short);
  const filler = new Set([...stop, ...keys(data.filler || "")].map(short));
  const MARATHI_ENDING = /^(ा|े|ि|ो|या|्या)?(त|ला|ने|ना|नि|स|शि|वर|तुन|तिल|चा|चि|चे|च्या|पासुन|साठि|मधे|मध्ये)?$/;
  const ROMAN_ENDING = /^(a|e|i)?(t|s|la|ne|che|chi|cha|chya)?$/;
  const formOf = (word, stems) => stems.some((s) => word === s ||
    (word.startsWith(s) && (/^[a-z]/.test(s) ? s.length >= 3 && ROMAN_ENDING.test(word.slice(s.length)) : MARATHI_ENDING.test(word.slice(s.length)))));
  function aboutLesson(question, skill) {
    const card = [...data.cards, ...(data.extraCards || [])].find((c) => c.skill === skill);
    if (!card) return null;
    const own = keys([card.title.mr, card.title.en, ...card.keywords, data.core?.[skill] || ""].join(" ")).filter((w) => !filler.has(w));
    const near = keys(data.near?.[skill] || "");
    const asked = keys(question).filter((w) => !filler.has(w) && !/^\p{Nd}+$/u.test(w));
    return asked.some((w) => formOf(w, own)) && asked.every((w) => formOf(w, own) || formOf(w, near)) ? card : null;
  }

  // Never logs or stores the question, and never repeats it in the reply.
  function answer(question, skill) {
    if (isUnsafe(question) || appUnsafe?.test(plainWords(question).replace(ordinary, " "))) return { kind: "safety", text: data.safetyReply, card: null };
    let card = first(question) || second(question), kind = "lesson_card", lead = { mr: "", en: "" };
    if (!card && (card = aboutLesson(question, skill))) {
      kind = "lesson_fallback";
      lead = { mr: "तुझ्या प्रश्नाचे वेगळे उत्तर माझ्याकडे नाही. या धड्याचा आधीच तयार केलेला पाठ हा आहे. ",
        en: "I have no separate answer to your question. This is the prepared lesson. " };
    }
    if (!card) return { kind: "no_match", text: data.noMatch, card: null };
    return {
      kind,
      text: { mr: `${lead.mr}${card.body.mr} ${data.helpline.mr}`, en: `${lead.en}${card.body.en} ${data.helpline.en}` },
      card: { id: card.id, skill: card.skill, title: card.title },
    };
  }
  // What the 3D app's teacher says: answer() plus "say it again", "I did not understand", small sums and the
  // prepared answers of faq.mjs. The safety check in answer() always runs first and nothing overrides it.
  const AGAIN = /^(परत|पुन्हा|punha|parat)( एकदा| ekda)?( साग| सागा| समजव| समजावा| बोल| sang| sanga)?$/;
  const LOST = /^((मला|mala) )?((हे|ते|काही|he|kahi) )?((नीट|nit) )?((समजल|समजले|समजला|समजली|समजलं|समजत|कळल|कळले|कळत|samajl|samajla|samajle|samajat|kalal|kalat) (नाही|नाहि|नाय|nahi|nai)|(नाही|nahi) (समजल|समजले|कळल|कळले|samajle|kalale))$/;
  const around = keys(AROUND);
  const entries = FAQ.map((f) => ({ ...f, groups: f.need.map(keys), known: [...f.need.flatMap(keys), ...keys(f.allow), ...around] }));
  function prepared(question, skill) {
    const asked = keys(question.replace(/[०-९]/g, (d) => "०१२३४५६७८९".indexOf(d))); // one kind of digits
    if (!asked.length) return null;
    const fits = (f) => f.groups.every((g) => asked.some((w) => formOf(w, g))) && asked.every((w) => formOf(w, f.known));
    return entries.find((f) => f.skill === skill && fits(f)) || entries.find(fits) || null;
  }
  const extra = (kind, mr, en, card = null) => ({ kind, card, text: { mr, en } });
  const cardOf = (skill) => [...data.cards, ...(data.extraCards || [])].find((c) => c.skill === skill);
  function reply(question, skill) {
    const base = answer(question, skill);
    if (base.kind === "safety") return base;
    const plain = plainWords(question);
    if (AGAIN.test(plain)) return { kind: "again", text: null, card: null };
    if (LOST.test(plain)) {
      const simple = SIMPLE[skill], card = cardOf(skill);
      return simple && card ? extra("simple", `सोप्या शब्दांत पुन्हा सांगते. ${simple[0]}`, `In easier words: ${simple[1]}`, card)
        : extra("which", "कोणता धडा समजला नाही? 🏠 दाबून तो धडा उघड आणि मला पुन्हा विचार.", "Which lesson? Open it from the home screen and ask me again.");
    }
    const worked = sum(question);
    if (worked) return extra("sum", worked.mr, worked.en);
    const found = prepared(question, skill);
    if (found) return extra("faq", found.mr, found.en, cardOf(found.skill));
    return base;
  }
  return { plainWords, isUnsafe, words, answer, reply };
}
