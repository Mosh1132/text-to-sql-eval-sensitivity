```python
import argparse
import json
from dotenv import load_dotenv
import os

load_dotenv()

def run_inference(model, dataset, prompt_type, few_shot):
    print(f"Running inference...")
    print(f"Model: {model}")
    print(f"Dataset: {dataset}")
    print(f"Prompt type: {prompt_type}")
    print(f"Few-shot examples: {few_shot}")

    # TODO (Week 3): load dataset, build prompt, call LLM, save SQL

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, required=True)
    parser.add_argument("--dataset", type=str, required=True)
    parser.add_argument("--prompt", type=str, default="OD_P")
    parser.add_argument("--few-shot", type=int, default=0)
    args = parser.parse_args()

    run_inference(args.model, args.dataset, args.prompt, args.few_shot)
