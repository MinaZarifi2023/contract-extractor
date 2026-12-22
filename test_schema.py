import shutil

import pytest
from PIL import Image, ImageDraw, ImageFont

from extract_llm import pick_context
from extract_rules import extract
from ocr import pdf_to_text
from schema import Contract, validate

TEXT = """DISTRIBUTOR AGREEMENT

This Agreement is made on March 5, 2019 between Acme Holdings, Inc. ("Supplier")
and Blue River LLC ("Distributor"). The initial term of this Agreement is two years.
This Agreement shall be governed by the laws of the State of Texas."""


def test_rules_find_all_fields():
    result = extract(TEXT)
    assert result.document_name == "DISTRIBUTOR AGREEMENT"
    assert result.agreement_date == "March 5, 2019"
    assert "Acme Holdings, Inc." in result.parties
    assert "Texas" in result.governing_law
    assert "two years" in result.term


def test_made_up_value_is_removed():
    result, problems = validate(Contract(parties=["Acme Holdings, Inc.", "Google LLC"]), TEXT)
    assert result.parties == ["Acme Holdings, Inc."]
    assert len(problems) == 1


def test_line_breaks_do_not_matter():
    result, problems = validate(Contract(governing_law='("Supplier") and Blue River LLC'), TEXT)
    assert problems == []


def test_bad_date_is_removed():
    result, _ = validate(Contract(agreement_date="two years"), TEXT)
    assert result.agreement_date is None


def test_context_is_much_shorter_than_contract():
    long_text = TEXT + "x " * 50000 + "This is governed by the laws of Ohio."
    context = pick_context(long_text)
    assert "Ohio" in context
    assert len(context) < 8000


@pytest.mark.skipif(not shutil.which("tesseract"), reason="tesseract is not installed")
def test_scanned_page_is_read_with_ocr(tmp_path):
    """Draw the text on a picture, save it as PDF, and read it back."""
    lines = Image.new("RGB", (1700, 2200), "white")
    ImageDraw.Draw(lines).text((120, 150), TEXT, fill="black", font=ImageFont.load_default(34))
    lines.save(tmp_path / "scan.pdf", resolution=200)

    result = extract(pdf_to_text(tmp_path / "scan.pdf"))
    assert result.agreement_date == "March 5, 2019"
    assert "Texas" in result.governing_law
