# Repository Guidance

## Project

SSQE is an Indonesian-language Quran verse search application. The Flask web app is in `app.py`; the CLI is in `cli.py`. Search/indexing lives in `ssqe/engine.py`, preprocessing and Indonesian stemming in `ssqe/preprocessing.py`, Arabic loanword normalization in `ssqe/normalisasi.py`, and manual Merge Sort/Quick Sort implementations in `ssqe/sorting.py`.

## Setup and Run

Run commands from this directory (the project root):

```bash
pip install -r requirements.txt
python scripts/build_corpus.py  # only if the corpus is missing
python app.py
```

The first engine initialization builds `data/indeks.pkl` if needed. This file is generated cache; do not treat it as source data. The checked-in corpus is `data/quran_id.json`.

## Validation

Run the black-box suite with:

```bash
python tests/test_blackbox.py
```

Useful focused scripts are `python scripts/benchmark_sorting.py` and `python scripts/demo_ssqe.py "zaitun"`. The test suite uses the existing corpus and index cache and does not require downloading data.

## Change Conventions

- Keep changes focused and preserve the Indonesian domain vocabulary and existing public APIs unless a change requires otherwise.
- Search operates on Indonesian translation text, not the Arabic text field.
- Keep the Merge Sort and Quick Sort algorithms implemented manually; they are part of the project being studied.
- Add or adjust black-box cases in `tests/test_blackbox.py` when search behavior changes.
