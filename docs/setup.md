# Environment Setup Guide

## 1. Create Virtual Environment

Mac/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
Windows:

bash
Copy code
python -m venv venv
venv\Scripts\activate
2. Install Dependencies
bash
Copy code
pip install -r requirements.txt
3. API Keys
This project uses OpenAI and Hugging Face models.

Create a .env file (never commit it):

ini
Copy code
OPENAI_API_KEY="your-key-here"
HF_TOKEN="your-huggingface-token"
Load automatically in scripts using:

python
Copy code
from dotenv import load_dotenv
load_dotenv()
4. Dataset Setup
Spider
Download:
https://github.com/taoyds/spider

Place into:

bash
Copy code
data/spider/
BIRD
Download:
https://bird-bench.github.io/

Place into:

bash
Copy code
data/bird/
5. Verify Installation
Run a quick test:

bash
Copy code
python scripts/run_inference.py --model "dummy" --dataset spider --prompt BS_P
