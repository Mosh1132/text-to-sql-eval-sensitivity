# COMP4900 — Text-to-SQL Reproducibility Benchmark  
### A Reproduction & Extension of *Text-to-SQL Empowered by Large Language Models: A Benchmark Evaluation* (PVLDB 2024)

**Authors:**  
- Demilade Lawal  
- Mosope Oluwashina  
- Nnamdi Obasi  
Carleton University — School of Computer Science  
Fall 2025

---

##  Project Overview

This project reproduces and extends the 2024 PVLDB benchmark study **“Text-to-SQL Empowered by Large Language Models.”**  
The original paper evaluates LLMs on Text-to-SQL tasks, analyzes prompt engineering strategies, introduces **DAIL-SQL**, and demonstrates state-of-the-art performance on the Spider dataset.

Our project has two goals:

### **1. Reproduce the benchmark experiments**
- Evaluate LLMs (GPT-4, GPT-3.5, Llama, Mistral, etc.) on **Spider**.
- Reconstruct prompt templates (BS_P, TR_P, OD_P, CR_P).
- Implement **DAIL-SQL** selection & organization strategies.
- Compare execution accuracy (EX) and exact-set-match (EM).
- Verify reproducibility under controlled settings.

### **2. Extend the study with new experiments**
- Evaluate on **BIRD**, a large-scale cross-domain Text-to-SQL dataset.
- Add sensitivity testing: instruction variations, schema ordering, delimiter changes.
- Compare open-source APIs vs OpenAI APIs for **cost, latency, and stability**.
- Investigate how supervised fine-tuning impacts **in-context learning**.

---

##  Background

LLMs have rapidly advanced the ability to translate natural language questions into SQL queries, enabling more natural database interaction without manual query writing.  
However, **reproducibility** remains a major challenge due to:

- Variations in prompt formatting  
- Accessibility of different model versions  
- Differences in temperature, context window, and evaluation scripts  
- Lack of standardized few-shot selection methods  

Our project aims to address these by reproducing methodology and documenting all experimental conditions meticulously.

---

##  Datasets

### **Spider (Primary Dataset)**
- 8,659 train + 1,034 dev examples  
- Cross-domain (train/test DBs differ)  
- Gold SQL labels publicly available  
- Evaluated using official *test-suite-sql-eval* scripts

### **Spider-Realistic (Secondary Dataset)**
- 508 examples  
- Same gold SQL, but revised natural language phrasing  
- Tests robustness and generalization

### **BIRD (Extension Dataset)**
- Larger and more difficult than Spider  
- Includes enterprise-scale schemas and real-world SQL complexity  
- Used in our project to evaluate cross-dataset reproducibility  

**Details available in `docs/data_overview.md`.**

---

## ⚙️ Models Evaluated

### **Closed Models (API-based)**
- GPT-4  
- GPT-3.5-Turbo  
- text-davinci-003  

### **Open-Source Models**
- Llama-2 and Llama-3 (various sizes)  
- CodeLLaMA-34B  
- Mistral-7B / Mixtral-8x7B  
- Vicuna-13B / 33B

All models are evaluated in **zero-shot** and **few-shot** setups.

---

##  Methodology Summary

The project reproduces:

### **1. Zero-shot Prompt Formats**
- BS_P — Basic Prompt  
- TR_P — Text Representation  
- OD_P — OpenAI Demo Prompt (with "no explanation" rule)  
- CR_P — SQL DDL Code Representation  

### **2. Few-shot (DAIL-SQL)**
- **DAIL_S:** Combined masked-question + SQL-skeleton similarity for example selection  
- **DAIL_O:** Compact Q–SQL pair organization (schema removed)  

### **3. Evaluation Metrics**
- **Execution Accuracy (EX)**  
- **Exact-Set-Match (EM)**  
- **Token usage & latency**  

Evaluation uses the *official* Spider Python scripts for reproducibility.

Full details found in:  
 `docs/paper_summary.md`  
 `docs/experiment_plan.md` (coming next)

---

##  Repository Structure

```
text-to-sql-reproducibility/
│
├── docs/
│   ├── paper_summary.md
│   ├── paper_summary_Text_to_SQL.pdf
│   ├── experiment_plan.md
│   ├── data_overview.md
│   └── meeting_notes.md
│
├── scripts/
│   ├── run_inference.py
│   └── evaluation_utils.py
│
├── notebooks/
│   ├── spider_zero_shot.ipynb
│   ├── spider_few_shot.ipynb
│   └── bird_evaluation.ipynb
│
├── data/
│   ├── spider/
│   └── bird/
│
├── results/
│   ├── spider/
│   ├── bird/
│   └── plots/
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

##  Installation & Environment Setup

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate   # (Mac/Linux)
venv\Scripts\activate      # (Windows)
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set your API keys (never commit them):

```
export OPENAI_API_KEY="..."
export HF_TOKEN="..."
```

Or create a local `.env` file.

---

##  Running Experiments

### Zero-shot Spider evaluation:
```bash
python scripts/run_inference.py --model gpt-4 --dataset spider --prompt OD_P
```

### Few-shot evaluation:
```bash
python scripts/run_inference.py --model llama-3-70b --dataset spider --few-shot 5
```

### Evaluate results with official script:
```bash
python evaluation/test_suite_sql_eval.py --pred predicted.sql --gold dev_gold.sql
```

---

##  Expected Deliverables

### By December 10, 2025:
- ✔ Full reproduction of the 2024 benchmark  
- ✔ New experiments on BIRD  
- ✔ Comprehensive written report  
- ✔ Slide deck and demo  
- ✔ Public GitHub repository with code and logs  
- ✔ All prompts, scripts, and results documented for reproducibility  

---

##  Acknowledgements

This project builds upon:  
**Chang et al. (2024). Text-to-SQL Empowered by Large Language Models: A Benchmark Evaluation. PVLDB.**

We follow the Spider evaluation protocol by **Yu et al. (EMNLP)**.

---

##  Contact

For questions, collaboration, or reproducibility help:  
**Demilade Lawal** — demiladelawal@cmail.carleton.ca  
**Mosope Oluwashina** — mosholuwashina@cmail.carleton.ca  
**Nnamdi Obasi** — nnamdiobasi@cmail.carleton.ca
