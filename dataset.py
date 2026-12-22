"""Load CUAD and keep only the five fields this project works on."""
import json

# our field name -> name of the label in CUAD
FIELDS = {
    "document_name": "Document Name",
    "parties": "Parties",
    "agreement_date": "Agreement Date",
    "term": "Expiration Date",
    "governing_law": "Governing Law",
}


def load_contracts(path="data/CUADv1.json"):
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    contracts = []
    for item in raw["data"]:
        paragraph = item["paragraphs"][0]
        labels = {}
        for qa in paragraph["qas"]:
            cuad_name = qa["id"].split("__")[-1]
            for field, name in FIELDS.items():
                if name == cuad_name:
                    labels[field] = [a["text"] for a in qa["answers"]]
        contracts.append(
            {"title": item["title"], "text": paragraph["context"], "labels": labels}
        )
    return contracts


def dev_split(contracts, n):
    """Contracts to look at while changing the prompt and the regexes."""
    return contracts[0::10][:n]


def test_split(contracts, n):
    """Different contracts, only used for the final numbers."""
    return contracts[5::10][:n]
