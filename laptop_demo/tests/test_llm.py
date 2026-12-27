import unittest

from padhai.llm import ModelCardText, acceptable

from tests.helpers import PACK


class ModelTest(unittest.TestCase):
    def test_bad_model_text_is_refused(self):
        card = "३९ नंतर ४० येते."
        self.assertTrue(acceptable("३९ च्या पुढे ४० येते.", card))
        self.assertFalse(acceptable("३९ नंतर ४१ येते.", card))  # a new number
        self.assertFalse(acceptable("After 39 comes 40.", card))  # not Marathi

    def test_the_card_is_shown_when_there_is_no_model(self):
        card = next(iter(PACK.cards.values()))
        composer = ModelCardText("http://127.0.0.1:9", "none", timeout=1)
        self.assertEqual(composer.compose("?", card), card.body.model_dump())
