# HealthcareBot

A context-aware healthcare chatbot that answers health-related and general (small talk) questions using curated datasets and a live small talk API. Built with Python, SentenceTransformers, HuggingFace Transformers, and supports unlimited small talk coverage via HuggingFace Inference API.

## Features
- Answers health-related questions using a curated dataset and semantic search
- Handles general/small talk using a live API (HuggingFace Inference API)
- Remembers conversation context for more natural, multi-turn conversations
- Logs unmatched questions for future improvement
- Open source and easy to extend

## Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/Nayana-hegde/Healthcarebot.git
cd Healthcarebot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a HuggingFace API token
- Sign up or log in at https://huggingface.co/
- Go to your profile > Settings > Access Tokens
- Create a new token with "Read" access

### 4. Set your HuggingFace API token as an environment variable
**Windows (PowerShell):**
```powershell
$env:HF_API_TOKEN="your_actual_token_here"
```
**Linux/macOS:**
```bash
export HF_API_TOKEN=your_actual_token_here
```

### 5. Run the chatbot
```bash
python chatbot.py
```

## Example Conversation
```
You: hey
HealthBot: Hello! How can I help you today?
You: what is the symptom of cancer
HealthBot: [detailed answer]
You: okay
HealthBot: [context-aware follow-up]
You: bye
HealthBot: Goodbye 👋 Stay healthy!
```

## Customization
- Add more health Q&A pairs to your dataset for improved coverage
- Replace or extend the small talk model as needed
- Integrate with a web UI or messaging platform

## License
This project is open source under the MIT License.

---

**Author:** Nayana Hegde
