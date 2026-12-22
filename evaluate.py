"""Compare the two methods with the correct answers from CUAD.

    python evaluate.py rules
    python evaluate.py llm --n 25
"""
import argparse
import json
import time

import extract_llm
import extract_rules
from dataset import FIELDS, dev_split, load_contracts, test_split
from schema import normalize, validate


def is_match(predicted, correct):
    """Same words, allowing for slightly longer or shorter answers.

    We measure how many words the two texts share (F1 on words). 0.5 is enough,
    because CUAD often marks half a sentence where we return the full sentence.
    """
    a, b = normalize(predicted).split(), normalize(correct).split()
    shared = len(set(a) & set(b))
    if shared == 0:
        return False
    precision, recall = shared / len(set(a)), shared / len(set(b))
    return 2 * precision * recall / (precision + recall) >= 0.5


def score_field(predicted, correct):
    """Returns (right predictions, all predictions, found labels, all labels)."""
    right = sum(any(is_match(p, c) for c in correct) for p in predicted)
    found = sum(any(is_match(p, c) for p in predicted) for c in correct)
    return right, len(predicted), found, len(correct)


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def add_scores(totals, result, labels):
    for field in FIELDS:
        predicted = as_list(getattr(result, field))
        correct = labels[field]
        if field != "parties" and correct:
            # CUAD can mark several quotes for one field. One good quote is enough.
            good = [c for c in correct if predicted and is_match(predicted[0], c)]
            correct = (good or correct)[:1]
        for i, number in enumerate(score_field(predicted, correct)):
            totals[field][i] += number


def summarize(totals):
    summary = {}
    for field, (right, predicted, found, correct) in totals.items():
        summary[field] = {
            "precision": round(right / predicted, 2) if predicted else 0,
            "recall": round(found / correct, 2) if correct else 0,
        }
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("method", choices=["rules", "llm"])
    parser.add_argument("--n", type=int, default=25)
    parser.add_argument("--dev", action="store_true", help="use the dev contracts")
    args = parser.parse_args()

    extract = extract_rules.extract if args.method == "rules" else extract_llm.extract
    split = dev_split if args.dev else test_split
    contracts = split(load_contracts(), args.n)

    before = {field: [0, 0, 0, 0] for field in FIELDS}  # without validation
    after = {field: [0, 0, 0, 0] for field in FIELDS}   # with validation
    details = []
    seconds = 0
    for contract in contracts:
        start = time.time()
        raw = extract(contract["text"])
        seconds += time.time() - start
        clean, problems = validate(raw, contract["text"])
        add_scores(before, raw, contract["labels"])
        add_scores(after, clean, contract["labels"])
        details.append({"title": contract["title"], "result": clean.model_dump(), "problems": problems})

    report = {
        "method": args.method,
        "contracts": len(contracts),
        "seconds_per_contract": round(seconds / len(contracts), 2),
        "rejected_values": sum(len(d["problems"]) for d in details),
        "without_validation": summarize(before),
        "with_validation": summarize(after),
    }
    print(f"{args.method}, {report['contracts']} contracts, "
          f"{report['seconds_per_contract']} s each, {report['rejected_values']} values rejected")
    print(f"{'':<16}{'no validation':>20}{'with validation':>20}")
    print(f"{'field':<16}{'precision':>12}{'recall':>8}{'precision':>12}{'recall':>8}")
    for field in FIELDS:
        a, b = report["without_validation"][field], report["with_validation"][field]
        print(f"{field:<16}{a['precision']:>12}{a['recall']:>8}{b['precision']:>12}{b['recall']:>8}")

    name = args.method + ("_dev" if args.dev else "")
    with open(f"results/{name}.json", "w", encoding="utf-8") as f:
        json.dump({**report, "details": details}, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
