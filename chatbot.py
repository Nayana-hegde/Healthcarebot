
import requests
from sentence_transformers import SentenceTransformer, util
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import os
import pickle
import numpy as np

# Load precomputed embeddings and responses
with open("embeddings.pkl", "rb") as f:
    emb_data = pickle.load(f)
prompts = emb_data["prompts"]
responses = emb_data["responses"]
prompt_embeddings = torch.tensor(emb_data["embeddings"])

# Load embedding model (for query encoding only)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Load language model for fallback (DialoGPT-medium)
model_name = "microsoft/DialoGPT-medium"
tokenizer = AutoTokenizer.from_pretrained(model_name)
lm_model = AutoModelForCausalLM.from_pretrained(model_name)

print("✅ HealthBot is ready with semantic search + language model fallback!\n")

# Load small talk responses from JSON file
with open("small_talk.json", "r", encoding="utf-8") as f:
    small_talk = json.load(f)

# Chat loop
print("💬 Chat with HealthBot! (Type 'bye' to exit)\n")

last_topic = None  # Track last health topic


exit_phrases = {"bye", "byee", "bye bye", "goodbye", "see you"}
while True:
    user_input = input("You: ").strip().lower()
    if user_input in exit_phrases:
        print("HealthBot: Goodbye 👋 Stay healthy!")
        break

    # Rule-based small talk with fuzzy matching
    import difflib
    small_talk_keys = list(small_talk.keys())
    match = difflib.get_close_matches(user_input, small_talk_keys, n=1, cutoff=0.7)
    if user_input in small_talk:
        print("HealthBot:", small_talk[user_input])
        continue
    elif match:
        print("HealthBot:", small_talk[match[0]])
        continue
    else:
        # Log unmatched small talk for review
        with open("unmatched_small_talk.log", "a", encoding="utf-8") as logf:
            logf.write(user_input + "\n")
# TIP: To improve health question coverage, expand your health Q&A dataset with more diverse and common health topics, conditions, and user phrasings. This will help the bot answer a wider range of health-related questions accurately.


    # Follow-up question handling
    follow_ups = ["what is this", "what are these", "what is that", "what are those"]
    if user_input in follow_ups and last_topic:
        print(f"HealthBot: These are the symptoms/information about {last_topic}.")
        continue

    # Semantic search
    query_embedding = embedder.encode(user_input, convert_to_tensor=True)
    scores = util.cos_sim(query_embedding, prompt_embeddings)[0]

    best_match_idx = torch.argmax(scores).item()
    best_score = scores[best_match_idx].item()

    if best_score > 0.45:  # lowered confidence threshold
        matched_prompt = prompts[best_match_idx]
        # Improved heuristic: extract topic after 'of' or 'about', else last word
        import re
        topic = None
        match = re.search(r'(?:of|about) ([\w\- ]+)[\?\.]?$', matched_prompt, re.IGNORECASE)
        if match:
            topic = match.group(1).strip()
        else:
            words = matched_prompt.split()
            topic = words[-1] if words else None
        last_topic = topic
        print("HealthBot:", responses[best_match_idx])
    else:
        # MedlinePlus API fallback
        def medlineplus_search(query):
            try:
                url = f"https://wsearch.nlm.nih.gov/ws/query?db=healthTopics&term={requests.utils.quote(query)}&retmax=1"
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    import xml.etree.ElementTree as ET
                    root = ET.fromstring(resp.text)
                    records = root.findall('.//record')
                    if records:
                        title = records[0].findtext('title')
                        snippet = records[0].findtext('snippet')
                        if title and snippet:
                            return f"{title}: {snippet}"
                return None
            except Exception:
                return None

        medline_result = medlineplus_search(user_input)
        last_topic = None
        if medline_result:
            print(f"HealthBot: {medline_result}")
        else:
            print("HealthBot: Sorry, I don't have specific information for that. Please consult a healthcare professional or ask another health-related question.")
