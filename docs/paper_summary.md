# Paper Summary — *Text-to-SQL Empowered by Large Language Models: A Benchmark Evaluation* (PVLDB 2024)

### Citation Context
The paper presents a systematic benchmark of LLM prompt-engineering strategies for Text-to-SQL, introduces **DAIL-SQL**, evaluates **open-source LLMs**, and emphasizes **token efficiency**. It reports state-of-the-art results on **Spider**.

---

## 1. Datasets Used
- **Spider (dev split):** 8,659 training, 1,034 dev instances, cross-domain generalization benchmark.  
- **Spider-Realistic:** 508 revised natural language examples for robustness.  
- *Our project extension:* Include **BIRD** for large-scale cross-domain reproducibility.

---

## 2. Models Tested
**Closed models:** GPT-4, GPT-3.5-Turbo, text-davinci-003.  
**Open models:** LLaMA (7B–33B), LLaMA-2-Chat (7B–70B), Vicuna (7B–33B), CodeLLaMA (34B), Falcon (40B).  

> Key insight: Model scale helps, but **training corpus** and **code alignment** influence Text-to-SQL accuracy even more.

---

## 3. Prompt Templates & Schema Serialization
**Zero-shot Representations:**
- **BS_P:** Minimal schema + Q/A.
- **TR_P:** Natural-language schema description.
- **OD_P:** OpenAI-style “# commented schema” prompt with *“no explanation”* rule → most robust overall.
- **CR_P:** CREATE TABLE DDL schema, strongest for code-tuned models.
- **AS_P:** Instruction/Input/Response Markdown, used mainly for SFT.

**Few-shot Prompting (DAIL-SQL framework):**
- **DAIL_S:** Combines masked question and SQL skeleton similarity for example selection.
- **DAIL_O:** Uses Q–SQL pairs without schema to save tokens and improve efficiency.

---

## 4. Evaluation Metrics
- **Exact-Set-Match (EM):** Compares predicted vs. gold SQL (token set equivalence).  
- **Execution Accuracy (EX):** Compares database query results (semantic equivalence).  
- **Official Protocol:** Temperature = 0, first-SQL extraction, consistent dev split.

---

## 5. Main Findings
- **OD_P** is the most robust representation.  
- **“No explanation”** rule boosts accuracy significantly.  
- **Foreign key inclusion** improves SQL quality.  
- **DAIL-SQL + GPT-4** achieves up to **86.6% execution accuracy (SOTA)**.  
- **CodeLLaMA-34B** outperforms larger LLaMA-2-Chat models, showing dataset quality > model size.  
- **Supervised fine-tuning (SFT)** improves zero-shot but reduces few-shot gains.  
- **DAIL_O** is the most token-efficient organization strategy.

---

## 6. Reproducibility Notes
- Use official Spider evaluation scripts.  
- Set **temperature = 0**, extract **first SQL only**.  
- Maintain consistent prompt format (especially OD_P).  
- Log **token counts, latency, and API cost**.  
- Follow **DAIL_S** similarity thresholds for fair comparison.

---

## 7. Gaps & Extensions for Our Project
- Add **BIRD dataset** for broader reproducibility testing.  
- Experiment with **prompt perturbations** (reordering, delimiters, alternate phrasing).  
- Compare **OpenAI vs open-source** models for latency, cost, and stability.  
- Investigate **SFT trade-offs** on in-context learning preservation.

---

## 8. Executive Takeaway
Prompt design critically shapes Text-to-SQL outcomes.  
DAIL-SQL achieves **state-of-the-art accuracy** while remaining **token-efficient**.  
Open models can nearly match GPT-3.5 performance after fine-tuning but may **lose in-context learning** ability.  

➡️ **Our project** will replicate Spider results and extend to BIRD to measure real-world reproducibility across LLMs.

---

**Prepared by:** *Demi Lawal, Mosh Oluwashina, and Nnamdi Obasi — Carleton University (COMP 4900)*  
**Date:** November 2025
