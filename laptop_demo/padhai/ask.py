"""Answer a child's question with a lesson card.

This is RETRIEVAL, not generation. It finds the teacher-reviewable card whose title and keywords
best cover the question, and declines when no card covers at least half of it.

Adapter seam: anything with a `compose(question, card)` method can replace `CardText`, for example a
small on-device model that rephrases the card. Whatever it returns, the card is still cited. No model
is included today.
"""
import math
import re
from typing import Protocol

from .content import Card, Pack
from .safety import is_unsafe, plain_words

MIN_COVERAGE = 0.5


def _words(text: str) -> list[str]:
    """Words, with the many Roman spellings of one Marathi word made equal: vajaabaaki, wajabaki -> vajabaki."""
    text = plain_words(text).replace("ee", "i").replace("oo", "u").replace("w", "v").replace("z", "j")
    return re.sub(r"([a-z])\1+", r"\1", text).split()


STOP_WORDS = set(_words(
    "मी मला आम्हाला मला तू काय का कसा कशी कसे कोणता कोणती कोणते म्हणजे करू करायचा करायची करायचे करायचं करतात"
    " करावी करावा करावे समजत समजले समजला समजली कळत कळले नाही सांग सांगा शिकव शिकवा आहे आहेत हे ते हा ही ती तो"
    " आणि किंवा येत येते किती असते असतो असतात कधी रीत पद्धत पाठ फरक सोडवू सोडवायचे घ्यायचा घ्यायची घ्यायचे"
    " a an the i me my we you is are was do does did how what why when which who can could please tell teach"
    " explain about of to in on for with and or it this that not understand dont don t s mean means"
    " mi mala tu kay ka kasa kashi kase mhanje mhanaje karu karaycha karaychi karayche karaicha karaichi karaiche"
    " kartat karava samjat samajat samajle samajla kalat nahi yet yete sang sanga shikva shikava shikav ahe ahet he te"
    " ani kiti kadhi ghyaycha ghyaychi ghyayche ghyaicha asto rit sodvu sodvaycha pathi"
))
SAFETY_REPLY = {
    "mr": (
        "तू हे सांगितलेस, हे खूप चांगले केलेस. यात तुझी काहीही चूक नाही. तुझा विश्वास असलेल्या मोठ्या माणसाला"
        " लगेच सांग. चाइल्डलाइनला १०९८ या नंबरवर फोन कर. हा फोन मोफत आहे."
    ),
    "en": (
        "You did well to say this. It is not your fault. Tell an adult you trust right away."
        " Call Childline on 1098. The call is free."
    ),
}
# Added to every other reply, because the safety check in safety.py can miss a message.
HELPLINE = {
    "mr": "काही त्रास होत असेल तर विश्वासातल्या मोठ्या माणसाला सांग किंवा १०९८ वर मोफत फोन कर.",
    "en": "If something is troubling you, tell an adult you trust or call 1098, free.",
}
NO_MATCH_REPLY = {
    "mr": (
        f"याचे उत्तर माझ्याकडे नाही. तुझ्या शिक्षकांना विचार. {HELPLINE['mr']}"
    ),
    "en": (
        f"I do not have an answer to this. Please ask your teacher. {HELPLINE['en']}"
    ),
}


class Composer(Protocol):
    def compose(self, question: str, card: Card) -> dict[str, str]:
        """Return the answer text in Marathi ('mr') and English ('en'), using only the card."""


class CardText:
    """The default: show the card exactly as written."""

    def compose(self, question: str, card: Card) -> dict[str, str]:
        return card.body.model_dump()


class Asker:
    def __init__(self, pack: Pack, composer: Composer | None = None):
        self._composer = composer or CardText()
        self._cards = [
            (card, set(_words(" ".join([card.title.mr, card.title.en, *card.keywords]))))
            for card in pack.cards.values()
        ]

    def answer(self, question: str) -> dict:
        """Never logs or stores the question, and never repeats it in the reply."""
        if is_unsafe(question):
            return {"kind": "safety", "text": SAFETY_REPLY, "card": None}
        card, coverage = self._best_card(question)
        if card is None:
            return {"kind": "no_match", "text": NO_MATCH_REPLY, "card": None}
        text = self._composer.compose(question, card)
        return {
            "kind": "lesson_card",
            "text": {language: f"{text[language]} {HELPLINE[language]}" for language in HELPLINE},
            "card": {"id": card.id, "skill": card.skill, "title": card.title.model_dump()},
            "coverage": round(coverage, 2),
        }

    def _best_card(self, question: str) -> tuple[Card | None, float]:
        words = {w for w in _words(question) if w not in STOP_WORDS and not w.isdecimal()}
        if not words:
            return None, 0.0
        # A word found on few cards says more than a word found on many.
        weight = {w: math.log(1 + len(self._cards) / (1 + self._cards_with(w))) for w in words}
        total = sum(weight.values())
        best, best_coverage = None, 0.0
        for card, card_words in self._cards:
            coverage = sum(weight[w] for w in words if _on_card(w, card_words)) / total
            if coverage > best_coverage:
                best, best_coverage = card, coverage
        return (best, best_coverage) if best_coverage >= MIN_COVERAGE else (None, best_coverage)

    def _cards_with(self, word: str) -> int:
        return sum(_on_card(word, card_words) for _, card_words in self._cards)


def _on_card(word: str, card_words: set[str]) -> bool:
    """Exact match, or a word with a different ending (गुणाकार, गुणाकाराची, gunakarachi)."""
    if word in card_words:
        return True
    shortest = 4 if "\u0900" <= word[0] <= "\u097f" else 6
    return any(len(known) >= shortest and word.startswith(known) for known in card_words)
