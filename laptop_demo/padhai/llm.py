"""Optional: a small model on the same laptop rewords a lesson card in simpler Marathi.

Off unless a model server address is given. It speaks the OpenAI-style API that Ollama and llama.cpp offer.
The model's text is used only if it stays in Marathi, is short and brings in no new numbers; otherwise the
child sees the card as written. These checks cannot tell whether the Marathi is good or the maths is right.
"""
import json
import re
import urllib.request

from .content import Card

ASK = ("खालील धडा ८ वर्षांच्या मुलासाठी सोप्या मराठीत, जास्तीत जास्त ३ छोट्या वाक्यांत पुन्हा सांग."
       " नवीन संख्या किंवा नवीन माहिती घालू नकोस.\n\nधडा: ")


def acceptable(text: str, original: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    mostly_marathi = letters and sum("\u0900" <= c <= "\u097f" for c in letters) > 0.9 * len(letters)
    new_numbers = set(re.findall(r"\d+", text)) - set(re.findall(r"\d+", original))
    return bool(mostly_marathi) and not new_numbers and len(text) <= 1.5 * len(original)


class ModelCardText:
    def __init__(self, url: str, model: str, timeout: float = 20):
        self.url, self.model, self.timeout = url.rstrip("/") + "/v1/chat/completions", model, timeout

    def compose(self, question: str, card: Card) -> dict[str, str]:
        original = card.body.model_dump()
        # only the reviewed card is sent, never what the child typed
        body = {"model": self.model, "temperature": 0.2, "max_tokens": 200,
                "messages": [{"role": "user", "content": ASK + original["mr"]}]}
        try:
            request = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(request, timeout=self.timeout) as reply:
                text = json.load(reply)["choices"][0]["message"]["content"].strip()
        except (OSError, KeyError, ValueError):
            return original
        return {"mr": text, "en": original["en"]} if acceptable(text, original["mr"]) else original
