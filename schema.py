"""The shape of the output, and the checks we run on it."""
import re

from dateutil import parser as date_parser
from pydantic import BaseModel


class Contract(BaseModel):
    document_name: str | None = None
    parties: list[str] = []
    agreement_date: str | None = None
    term: str | None = None
    governing_law: str | None = None


def normalize(text):
    """Lowercase and keep only letters and digits, so line breaks don't matter."""
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def is_date(text):
    try:
        date_parser.parse(text, fuzzy=True)
        return True
    except (ValueError, OverflowError):
        return False


def validate(contract, source_text):
    """Remove values that fail a check. Returns (clean contract, list of problems).

    Two checks:
    1. every value must really appear in the document (catches made-up values)
    2. the agreement date must be a real date
    """
    problems = []
    source = normalize(source_text)
    clean = contract.model_copy(deep=True)

    def in_source(value):
        value = normalize(value)
        return value != "" and value in source

    for field in ("document_name", "agreement_date", "term", "governing_law"):
        value = getattr(clean, field)
        if value and not in_source(value):
            problems.append(f"{field}: not found in the document: {value[:80]!r}")
            setattr(clean, field, None)

    kept = []
    for party in clean.parties:
        if in_source(party):
            kept.append(party)
        else:
            problems.append(f"parties: not found in the document: {party[:80]!r}")
    clean.parties = kept

    if clean.agreement_date and not is_date(clean.agreement_date):
        problems.append(f"agreement_date: not a date: {clean.agreement_date!r}")
        clean.agreement_date = None

    return clean, problems
