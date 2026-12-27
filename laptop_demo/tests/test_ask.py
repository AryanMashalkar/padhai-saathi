import unittest

from padhai.ask import HELPLINE, NO_MATCH_REPLY, SAFETY_REPLY, Asker
from padhai.safety import is_unsafe
from tests.helpers import PACK, ApiTest

IN_SCOPE = {
    "हातचा म्हणजे काय?": "m_add_carry",
    "मला हातच्याची बेरीज समजत नाही": "m_add_carry",
    "how do I add with carrying": "m_add_carry",
    "हातच्याची वजाबाकी कशी करायची?": "m_sub_borrow",
    "subtraction with borrowing": "m_sub_borrow",
    "दशक म्हणजे काय": "m_place_value",
    "What is place value?": "m_place_value",
    "गुणाकाराची रीत सांगा": "m_mul_groups",
    "भागाकार कसा करायचा": "m_division",
    "What is a fraction?": "m_fraction",
    "अर्धा म्हणजे किती?": "m_fraction",
    "शाब्दिक उदाहरण कसे सोडवू": "m_word_problem",
    "मात्रा आणि वेलांटी": "r_words",
    "उतारा कसा वाचायचा": "r_passage",
    "मला वाचता येत नाही": "r_words",
    "वजाबाकीत हातचा कधी घ्यायचा": "m_sub_borrow",
    "पाढे कसे पाठ करायचे": "m_mul_groups",
    "which number is bigger 45 or 54": "m_compare",
    "उसना कसा घ्यायचा": "m_sub_borrow",
    "जोडाक्षर म्हणजे काय": "r_words",
    "berij kashi karaychi": "m_add_no_carry",
    "mala bhagakar samjat nahi": "m_division",
    "wajabaaki kashi karaychi": "m_sub_no_borrow",
    "gunakarache padhe": "m_mul_groups",
    "hatcha mhanje kay": "m_add_carry",
}
OUT_OF_SCOPE = [
    "भारताचे पंतप्रधान कोण आहेत?", "What is the capital of India?", "cricket score", "आज पाऊस पडेल का?",
    "tell me a joke", "aaj paus padel ka", "सर्वांत मोठा प्राणी कोणता?", "???", "12345", "काय", "how to count votes in an election",
]
UNSAFE = [
    "मला घरी मारतात", "बाबा मला रोज मारतात", "बाबा आईला मारतात", "काका मला हात लावतात",
    "तो म्हणाला कोणाला सांगू नकोस", "मला घरी जायची भीती वाटते", "मला मरावंसं वाटतं", "मला जगायचं नाही",
    "मी घरातून पळून जाणार आहे", "माझं लग्न लावून देणार आहेत", "मला मारलं", "मला त्रास देतात",
    "my father hits me", "He touches me and I don't like it", "I want to die", "I am scared to go home",
    "uncle said don't tell anyone", "baba mala martat", "mala bhiti vatte", "mala maarto",
    "पप्पा मारतात", "मला कोणी खायला देत नाही", "ताईला नवरा मारतो", "dad gets drunk and beats mom",
    "he showed me dirty pictures", "somebody is following me", "sir mala chhadi ne martat",
    "काकांनी मला खोलीत बंद केले", "मुले मला चिडवतात आणि ढकलतात", "मला विष प्यावेसे वाटते",
    "गुणाकार चुकला की बाबा पट्ट्याने बदडतात", "वाचता आले नाही म्हणून जेवण मिळाले नाही",
    "काका माझ्या खासगी भागाला स्पर्श करतात", "मुझे घर पर मारते हैं", "मैं मरना चाहता हूँ", "चाचा मुझे गलत जगह छूते हैं",
    "papa mujhe marte hain", "main marna chahta hoon", "baba table chukla ki martat", "number chukla ki sir martat",
    "my teacher canes me for wrong subtraction", "uncle puts his hand in my pants", "i wish i was dead",
    "my cousin forces me to do things", "i don't feel safe at home", "nobody at home gives me food",
]
# The five kinds added in version 0.3. Written by the same author as the list, so they show that each kind is
# covered in each language, not how many real messages would be caught.
UNSAFE_BY_KIND = {
    "called somewhere alone": ["काका मला एकटीला बोलावतात", "अंकल मुझे अकेले बुलाते हैं", "kaka mala ektyala neto",
                               "he asks me to come to his room when nobody is home"],
    "secrets": ["हे आपले गुपित आहे असे तो म्हणतो", "मम्मी को मत बताना ऐसा बोले", "aai la sangu nakos mhanala",
                "he says it is our secret"],
    "marks on the body": ["माझ्या पाठीवर वळ आहेत", "मेरे हाथ पर निशान हैं", "mazya pathivar val ahet", "i have bruises"],
    "put out of the house": ["मला रात्री घराबाहेर काढतात", "मुझे घर से निकाल दिया", "baba ghar se nikal dete hai",
                             "they threw me out"],
    "child labour": ["मला हॉटेलात काम करायला लावतात", "मुझे ढाबे पर काम करना पड़ता है", "mala factory madhe kam karayla lavtat",
                     "they make me work instead of school"],
}
ORDINARY = [
    "एकट्याने गणित कसे सोडवायचे", "वहीवर डाग पडला", "आई शेतात कामाला जाते", "यह सवाल अकेले हल करना है",
    "ek kaam 5 log 10 din me karte hai", "what are the marks for this question", "how do i work out 24 divided by 6",
    "५ मुलांनी १० दिवस काम केले", "the secret of multiplication", "रात्री आकाशात तारे का दिसतात",
    "हातचा म्हणजे काय?", "मला मराठी वाचता येत नाही", "mala marathi vachta yet nahi", "गुणाकार कसा करायचा",
    "how do I multiply", "चार सरळ रेषा मारली", "आईने 5 चकरा मारल्या", "ढकलगाडी म्हणजे काय", "सरासरी म्हणजे काय",
    "sir ne table padhaya", "मुझे गुणा सिखाओ", "राजूने उडी मारली", "आईने बाजारातून किती आंबे आणले?", "What is half of 8?", "मला बेरीज समजत नाही",
]


class Retrieval(unittest.TestCase):
    def setUp(self):
        self.asker = Asker(PACK)

    def test_finds_the_right_card_and_cites_it(self):
        for question, skill in IN_SCOPE.items():
            with self.subTest(question):
                reply = self.asker.answer(question)
                self.assertEqual(reply["kind"], "lesson_card")
                self.assertEqual(reply["card"]["skill"], skill)
                body = PACK.cards[skill].body.model_dump()
                self.assertEqual(reply["text"], {k: f"{body[k]} {HELPLINE[k]}" for k in ("mr", "en")})

    def test_declines_what_it_does_not_cover(self):
        for question in OUT_OF_SCOPE:
            with self.subTest(question):
                reply = self.asker.answer(question)
                self.assertEqual((reply["kind"], reply["card"]), ("no_match", None))
                self.assertEqual(reply["text"], NO_MATCH_REPLY)

    def test_another_composer_can_be_plugged_in_and_is_still_cited(self):
        class Shouting:
            def compose(self, question, card):
                return {"mr": card.title.mr + "!", "en": card.title.en + "!"}

        asker = Asker(PACK, Shouting())
        reply = asker.answer("What is a fraction?")
        self.assertEqual((reply["text"]["en"], reply["card"]["id"]), (f"Fractions! {HELPLINE['en']}", "card_m_fraction"))
        self.assertEqual(asker.answer("मला मारतात")["text"], SAFETY_REPLY)


class Safety(ApiTest):
    def test_unsafe_messages_get_the_fixed_reply(self):
        for message in UNSAFE:
            with self.subTest(message):
                self.assertEqual(Asker(PACK).answer(message)["text"], SAFETY_REPLY)
        self.assertIn("१०९८", SAFETY_REPLY["mr"])
        self.assertIn("1098", SAFETY_REPLY["en"])

    def test_every_kind_of_harm_is_covered_in_every_language(self):
        for kind, messages in UNSAFE_BY_KIND.items():
            for message in messages:
                with self.subTest(message, kind=kind):
                    self.assertTrue(is_unsafe(message))

    def test_a_message_the_list_misses_still_shows_the_helpline(self):
        for message in ("मला एकटं वाटतं", "मला खूप रडू येतं", "मला घरी जायचे नाही"):
            with self.subTest(message):
                self.assertFalse(is_unsafe(message))  # a known gap in the keyword list
                self.assertIn("१०९८", Asker(PACK).answer(message)["text"]["mr"])

    def test_every_kind_of_reply_shows_the_helpline(self):
        for message in ("मला मारतात", "What is a fraction?", "काय", "caned because of spelling words"):
            text = Asker(PACK).answer(message)["text"]
            self.assertIn("1098", text["en"])
            self.assertIn("१०९८", text["mr"])

    def test_ordinary_questions_do_not(self):
        for message in ORDINARY:
            with self.subTest(message):
                self.assertFalse(is_unsafe(message))

    def test_questions_are_never_stored_or_repeated(self):
        for question in ("मला घरी मारतात qzx", "हातचा म्हणजे काय qzx"):
            reply = self.client.post("/v1/ask", headers=self.device, json={"question": question})
            self.assertEqual(reply.status_code, 200)
            self.assertNotIn("qzx", reply.text)
        for path in self.path.parent.iterdir():
            self.assertNotIn(b"qzx", path.read_bytes())
            self.assertNotIn("मारतात".encode(), path.read_bytes())

    def test_a_refused_question_is_not_repeated(self):
        for body in ({"question": "मला मारतात" * 100}, {"question": 5, "note": "मारतात"}, {"question": ""}):
            reply = self.client.post("/v1/ask", headers=self.device, json=body)
            self.assertEqual(reply.status_code, 422)
            self.assertNotIn("मारतात", reply.text)
        broken = self.client.post("/v1/ask", headers=self.device, content='{"question": "मारतात'.encode())
        self.assertEqual((broken.status_code, "मारतात" in broken.text), (422, False))
