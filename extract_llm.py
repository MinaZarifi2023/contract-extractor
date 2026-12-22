"""Method 2: a language model reads the important parts and fills in the JSON."""
import re

from llm import ask
from schema import Contract

SYSTEM = """You read commercial contracts and fill in a form.
Copy every value word for word from the contract. Do not rephrase.
If something is not in the text, use null (or an empty list for parties).

Fields:
- document_name: the title of the contract
- parties: the companies or people who sign it. Include the full legal name and
  also the short name given in quotes. Names only, no addresses
- agreement_date: the date the contract was made or signed
- term: the full sentence that says how long the contract lasts or when it ends
- governing_law: the sentence that says which state's or country's law applies"""

KEYWORDS = {
    "term": r"term of (?:this|the) agreement|initial term|shall (?:continue|remain) in|expir(?:e|ation)",
    "governing_law": r"governed by|governing law|laws of the",
}


def pick_context(text, start=3500, window=700, hits=2):
    """A contract can be 100+ pages, so don't send all of it.

    Title, parties and date are at the beginning. For the other two fields we look
    for keywords and send a window of text around the first few matches.
    """
    text = " ".join(text.split())  # contracts are full of odd spaces and line breaks
    parts = [text[:start]]
    for pattern in KEYWORDS.values():
        found = 0
        last_end = start
        for match in re.finditer(pattern, text, re.IGNORECASE):
            if match.start() < last_end:
                continue
            begin = max(match.start() - window // 2, 0)
            last_end = match.start() + window
            parts.append(text[begin:last_end])
            found += 1
            if found == hits:
                break
    return "\n\n[...]\n\n".join(parts)


def extract(text):
    answer = ask(SYSTEM, pick_context(text), schema=Contract)
    return Contract.model_validate_json(answer)
