"""Method 1: plain regular expressions. Free and very fast, but rigid."""
import re

from schema import Contract

MONTHS = (
    "January|February|March|April|May|June|July|August|"
    "September|October|November|December"
)
DATE = re.compile(
    rf"(?:{MONTHS})\s+\d{{1,2}},?\s+\d{{4}}"                      # March 5, 2019
    rf"|\d{{1,2}}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?(?:{MONTHS}),?\s+\d{{4}}"  # 5th day of March, 2019
    r"|\d{1,2}/\d{1,2}/\d{2,4}",                                  # 3/5/2019
    re.IGNORECASE,
)
TITLE = re.compile(r"^[^\n]*\bAGREEMENT\b[^\n]*$", re.MULTILINE | re.IGNORECASE)
COMPANY = re.compile(
    r"[A-Z][\w&.\-]*(?:[ ,]+(?:[A-Z][\w&.\-]*|of|and|&))*?,?\s+"
    r"(?:Inc\.?|INC\.?|LLC|L\.L\.C\.|Ltd\.?|LTD\.?|Corp\.?|CORP\.?|"
    r"Corporation|CORPORATION|Company|L\.P\.|LP|N\.A\.|GmbH|PLC|plc)(?=[\s,.;(\"“])"
)


def sentences(text):
    return re.split(r"(?<=[.;])\s+(?=[A-Z(\d])", text)


def first_sentence_with(text, pattern):
    for sentence in sentences(text):
        if re.search(pattern, sentence, re.IGNORECASE):
            return sentence.strip()
    return None


def extract(text):
    beginning = text[:3000]

    title = None
    for match in TITLE.finditer(beginning):
        line = match.group().strip()
        if len(line) < 80:
            title = line
            break

    date = DATE.search(beginning)

    parties = []
    for match in COMPANY.finditer(beginning):
        name = " ".join(match.group().split())
        if name not in parties:
            parties.append(name)

    return Contract(
        document_name=title,
        parties=parties[:6],
        agreement_date=date.group() if date else None,
        term=first_sentence_with(
            text, r"(term of this agreement|initial term|shall (continue|remain) in (full force|effect))"
        ),
        governing_law=first_sentence_with(
            text, r"(governed by|construed (in accordance|according)).{0,80}laws?"
        ),
    )
