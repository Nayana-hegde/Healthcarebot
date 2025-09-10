import pickle
import json
from datasets import load_dataset
from sentence_transformers import SentenceTransformer
import os

# Load main dataset
print("Loading datasets...")
ds = load_dataset("shaneperry0101/health-chatbot")
qa_pairs = [(row['prompt'], row['response']) for row in ds['train']]

# Load custom health Q&A
custom_qa_path = os.path.join(os.path.dirname(__file__), "custom_health_qa.json")
if os.path.exists(custom_qa_path):
    with open(custom_qa_path, "r", encoding="utf-8") as f:
        custom_qa = json.load(f)
    qa_pairs += [(item["question"], item["answer"]) for item in custom_qa]

prompts = [q for q, a in qa_pairs]
responses = [a for q, a in qa_pairs]

print("Encoding prompts...")
model = SentenceTransformer("all-MiniLM-L6-v2")
prompt_embeddings = model.encode(prompts, convert_to_tensor=True)

# Save embeddings and responses
with open("embeddings.pkl", "wb") as f:
    pickle.dump({
        "prompts": prompts,
        "responses": responses,
        "embeddings": prompt_embeddings.cpu().numpy()
    }, f)

print("Embeddings saved to embeddings.pkl")
