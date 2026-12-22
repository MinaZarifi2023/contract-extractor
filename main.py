"""Extract the fields from one contract.

    python main.py contract.pdf
    python main.py contract.txt --method rules
"""
import argparse

import extract_llm
import extract_rules
from ocr import pdf_to_text
from schema import validate

parser = argparse.ArgumentParser()
parser.add_argument("file")
parser.add_argument("--method", choices=["llm", "rules"], default="llm")
args = parser.parse_args()

if args.file.lower().endswith(".pdf"):
    text = pdf_to_text(args.file)
else:
    text = open(args.file, encoding="utf-8").read()

extract = extract_llm.extract if args.method == "llm" else extract_rules.extract
result, problems = validate(extract(text), text)

print(result.model_dump_json(indent=2))
for problem in problems:
    print("Rejected:", problem)
