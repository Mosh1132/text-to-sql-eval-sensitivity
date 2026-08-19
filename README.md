# Text-to-SQL Evaluation Sensitivity

**Reproducing and Analyzing Evaluation Sensitivity in LLM-based Text-to-SQL**

Carleton University — Fall 2025

**Authors:** Demilade Lawal, Mosope Oluwashina, Nnamdi Obasi

---

## Project Overview

This project investigates the reproducibility of Text-to-SQL benchmarks using large language models (LLMs), with a particular focus on evaluation methodology and metric sensitivity.

Rather than attempting to exactly match reported state-of-the-art scores, our goal is to:

- Reproduce core experimental behaviors reported in recent Text-to-SQL literature
- Examine how evaluation choices (e.g., exact match vs. relaxed metrics) affect conclusions
- Compare model behavior across Spider and BIRD, two widely used Text-to-SQL benchmarks

This project is inspired by Chang et al. (2024), *Text-to-SQL Empowered by Large Language Models: A Benchmark Evaluation* (PVLDB), but emphasizes transparent, reproducible experimentation over leaderboard performance.

## Project Goals

### Reproducibility Analysis

- Reproduce Text-to-SQL inference pipelines using documented prompts
- Fix decoding parameters (temperature, max tokens, schema formatting)
- Ensure deterministic sampling where possible
- Log all prompts, outputs, and evaluation scripts

### Evaluation Sensitivity Study

- Evaluate how Exact Match (EM) behaves across datasets
- Compare EM with relaxed metrics: token-level Jaccard similarity and SQL validity rate (syntactic correctness)
- Analyze failure modes through qualitative error inspection

### Cross-Dataset Comparison

Evaluate performance differences between Spider (canonical academic benchmark) and BIRD (realistic, enterprise-scale schemas).

## Datasets

### Spider (Primary Benchmark)

- Cross-domain Text-to-SQL dataset
- Canonical gold SQL queries
- Standard evaluation via exact match and execution-based metrics
- Used to establish a reproducible baseline

### BIRD (Extension Dataset)

- Larger, more realistic schemas
- Greater SQL structural variability
- Gold queries often non-canonical
- Used to test robustness and metric brittleness

> **Note:** For BIRD, we evaluate a random devset sample to ensure feasibility and reproducibility.

## Models Used

This project evaluates API-based LLMs, primarily GPT-4 and GPT-3.5-Turbo, in:

- Zero-shot settings
- Few-shot settings (small, manually controlled examples)

Open-source model references are discussed conceptually in the paper but not fully benchmarked due to compute constraints.

## Methodology

### Prompting

We experiment with structured, schema-grounded prompts:

- Explicit database schema inclusion
- Clear output constraints ("output SQL only")
- Controlled formatting and delimiters

### Inference

- Fixed temperature and decoding parameters
- One-query-per-example inference
- All outputs logged to disk for inspection

### Evaluation Metrics

- **Exact Match** — strict string comparison
- **Token Jaccard Similarity** — overlap between predicted and gold SQL tokens
- **SQL Validity Rate** — whether output is syntactically SQL-like

All evaluation logic is implemented directly in the notebooks for transparency.

## Key Findings

- On Spider, the model achieves non-trivial exact-match accuracy under controlled prompts.
- On BIRD, exact-match accuracy is **0.0**, despite ~83% of outputs being syntactically valid SQL and showing moderate token-level similarity with gold queries.

This demonstrates that exact match severely underestimates model capability on realistic datasets, supporting our central claim: **reported performance is highly sensitive to evaluation methodology.**

## Repository Structure

```
text-to-sql-eval-sensitivity/
│
├── notebooks/
│   ├── prompt_experiments.ipynb    # Spider experiments
│   ├── bird_evaluation.ipynb       # BIRD evaluation & error analysis
│   └── data_overview.ipynb
│
├── docs/
│   ├── paper_summary.md
│   ├── paper_summary_Text_to_SQL.pdf
│   └── meeting_notes.md
│
├── data/
│   ├── spider/                     # (ignored by git)
│   └── bird/                       # (ignored by git)
│
├── .gitignore
├── requirements.txt
└── README.md
```

> **Note:** Dataset files and generated outputs are intentionally ignored via `.gitignore` to comply with licensing and size constraints.

## Environment Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Set your API key as an environment variable — never commit it:

```bash
export OPENAI_API_KEY="your-key-here"
```

On Windows (cmd):

```
set OPENAI_API_KEY=your-key-here
```

The notebooks read the key with `os.environ["OPENAI_API_KEY"]`.

## Running Experiments

All experiments are executed via Jupyter notebooks:

- **Spider experiments:** `notebooks/prompt_experiments.ipynb`
- **BIRD evaluation & error analysis:** `notebooks/bird_evaluation.ipynb`

Each notebook loads datasets, builds prompts, runs inference, computes metrics, and saves intermediate CSVs (ignored by git).

## Reproducibility Notes

- All randomness is seeded where applicable
- Sampling decisions are documented in notebooks
- Evaluation code is included inline for inspection
- Ignored files can be regenerated by re-running notebooks

## Acknowledgements

This project builds upon:

- Chang et al. (2024), PVLDB
- Yu et al., Spider benchmark (EMNLP)

All datasets and evaluation protocols are used for academic purposes only.

## Contact

- Demilade Lawal — demiladelawal@cmail.carleton.ca
- Mosope Oluwashina — mosholuwashina@cmail.carleton.ca
- Nnamdi Obasi — nnamdiobasi@cmail.carleton.ca
