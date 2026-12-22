# Contract extractor

Give it a contract, get back the title, the parties, the date, how long it runs and which law applies, as JSON.

I wanted to know if a small language model that runs on a normal laptop is good enough for this, or if plain regular expressions do the job. So there are two versions here and a script that compares them on real contracts.

```
$ python main.py contract.txt
{
  "document_name": "Exhibit 10.22 1 Strategic Alliance Agreement",
  "parties": ["IntriCon Corporation", "Dynamic Hearing Pty Ltd"],
  "agreement_date": "1st day of October, 2008",
  "term": "The initial term of this Agreement shall be five (5) years from the date of execution ...",
  "governing_law": "This Agreement is governed by the laws of Victoria, Australia ..."
}
```

## Results

25 contracts from [CUAD](https://www.atticusprojectai.org/cuad), which I did not look at while writing the prompt or the regexes. The model is `qwen2.5:3b` in Ollama.

| Field | Regex precision | Regex recall | Model precision | Model recall |
|---|---|---|---|---|
| Title | 0.85 | 0.44 | 0.83 | **0.80** |
| Parties | 0.76 | 0.47 | **0.92** | **0.60** |
| Date | 0.83 | 0.79 | 0.86 | 0.79 |
| Term | 0.29 | 0.20 | **0.57** | **0.40** |
| Governing law | **1.00** | **0.67** | 0.76 | 0.62 |

Regex takes no time at all. The model needs about 39 seconds per contract on a 4-core CPU without a GPU.

What I take from this:

- The model is much better at titles and parties, because every contract writes them differently.
- For the governing law the regex wins. That sentence nearly always looks the same, so a model is not needed.
- The term is hard for both. It can be a sentence, a table, or hidden in the termination section.

## Checking the answers

The model has to copy text word for word. After that, every value is searched in the contract, and if it isn't there it gets thrown out. This removed 22 values in the test. Precision for the term went from 0.42 to 0.57, but recall dropped from 0.50 to 0.40, because the check also removes answers that are right but slightly reworded. For contracts I prefer an empty field over a wrong one.

My favourite mistake: for one contract the model answered with a sentence from my own prompt. The check caught it.

## Run it

You need Python 3.10+ and [Ollama](https://ollama.com). For scanned PDFs also install [Tesseract](https://tesseract-ocr.github.io/).

```
pip install -r requirements.txt
ollama pull qwen2.5:3b
python download_data.py

python main.py contract.pdf
python main.py contract.pdf --method rules
python evaluate.py rules
python evaluate.py llm --n 25
pytest
```

To use another model or a hosted API, set `LLM_MODEL`, `LLM_BASE_URL` and `LLM_API_KEY`.

## Files

- `extract_rules.py`, `extract_llm.py`: the two methods
- `schema.py`: the output format and the checks
- `ocr.py`: PDF to text, with OCR for scanned pages
- `evaluate.py`: precision and recall per field

## Not solved yet

- Only English contracts.
- 25 contracts is a small test. Small differences in the table don't mean much.
- The next step would be to combine both: regex for the governing law, the model for the rest.

Data: CUAD by The Atticus Project, CC BY 4.0.
