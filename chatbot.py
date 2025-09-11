import requests
from sentence_transformers import SentenceTransformer, util
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import pickle
import re

from huggingface_hub import InferenceClient
import os
HF_TOKEN = os.getenv("HF_API_TOKEN")
if not HF_TOKEN:
    raise ValueError("Please set the HF_API_TOKEN environment variable.")
client = InferenceClient(api_key=HF_TOKEN)


def get_small_talk_response(history):
    """
    history: list of dicts, each with 'role' ('user' or 'assistant') and 'content'.
    Returns: string (API response)
    """
    completion = client.chat.completions.create(
        model="meta-llama/Llama-3.1-8B-Instruct",  # Or another conversational model
        messages=history
    )
    return completion.choices[0].message.content

# --------------------------
# Load precomputed embeddings
# --------------------------
with open("embeddings.pkl", "rb") as f:
    emb_data = pickle.load(f)
prompts = emb_data["prompts"]
responses = emb_data["responses"]
prompt_embeddings = torch.tensor(emb_data["embeddings"])

# --------------------------
# Models
# --------------------------
embedder = SentenceTransformer("all-MiniLM-L6-v2")

model_name = "microsoft/DialoGPT-medium"
tokenizer = AutoTokenizer.from_pretrained(model_name)
lm_model = AutoModelForCausalLM.from_pretrained(model_name)

# --------------------------
# Small talk JSON
# --------------------------
with open("small_talk.json", "r", encoding="utf-8") as f:
    small_talk = json.load(f)

print("✅ HealthBot is ready with semantic + context-aware chat!\n")
print("💬 Chat with HealthBot! (Type 'bye' to exit)\n")

# --------------------------
# State variables
# --------------------------
last_topic = None
last_topic_embedding = None

exit_phrases = {"bye", "byee", "bye bye", "goodbye", "see you"}

# Follow-up keywords
follow_up_keywords = [
    "this", "it", "that", "these", "those", "happened", "after",
    "because", "also", "talking about", "more about",
    "related to", "about health", "question on", "solution for"
]

# --------------------------
# Helper functions
# --------------------------
def extract_topic(text):
    """Extract main topic from matched prompt"""
    match = re.search(r'(?:of|about) ([\w\- ]+)[\?\.]?$', text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    words = text.split()
    return words[-1] if words else None

## MedlinePlus fallback removed for full dataset control

# --------------------------
# Chat loop
# --------------------------

def get_chatbot_response(user_input, chat_history, state=None):
    """
    user_input: str (user's message)
    chat_history: list of dicts (conversation so far)
    state: dict (optional, for last_topic, last_topic_embedding)
    Returns: bot_reply (str), updated state (dict)
    """
    import difflib
    if state is None:
        state = {"last_topic": None, "last_topic_embedding": None}
    last_topic = state.get("last_topic")
    last_topic_embedding = state.get("last_topic_embedding")

    # Small talk check
    small_talk_keys = list(small_talk.keys())
    match = difflib.get_close_matches(user_input, small_talk_keys, n=1, cutoff=0.7)
    if user_input in small_talk:
        bot_reply = small_talk[user_input]
        chat_history.append({"role": "assistant", "content": bot_reply})
        return bot_reply, state
    elif match:
        bot_reply = small_talk[match[0]]
        chat_history.append({"role": "assistant", "content": bot_reply})
        return bot_reply, state

    # Encode query
    query_embedding = embedder.encode(user_input, convert_to_tensor=True)

    # Context-aware follow-up
    is_follow_up_keyword = any(word in user_input for word in follow_up_keywords)
    is_follow_up_semantic = False
    if last_topic_embedding is not None:
        sim_score = util.cos_sim(query_embedding, last_topic_embedding).item()
        if sim_score > 0.35:
            is_follow_up_semantic = True

    if last_topic and (is_follow_up_keyword or is_follow_up_semantic):
        bot_reply = f"You mentioned {last_topic}. Let me share more about it..."
        chat_history.append({"role": "assistant", "content": bot_reply})
        return bot_reply, state

    # Semantic search for new health Q
    scores = util.cos_sim(query_embedding, prompt_embeddings)[0]
    best_match_idx = torch.argmax(scores).item()
    best_score = scores[best_match_idx].item()

    if best_score > 0.45:
        matched_prompt = prompts[best_match_idx]
        topic = extract_topic(matched_prompt)
        last_topic = topic
        last_topic_embedding = embedder.encode(matched_prompt, convert_to_tensor=True)
        state["last_topic"] = last_topic
        state["last_topic_embedding"] = last_topic_embedding
        bot_reply = responses[best_match_idx]
        chat_history.append({"role": "assistant", "content": bot_reply})
        return bot_reply, state
    else:
        # Log unmatched question for admin review
        with open("unmatched_small_talk.log", "a", encoding="utf-8") as logf:
            logf.write(user_input + "\n")
        try:
            api_response = get_small_talk_response(chat_history)
            chat_history.append({"role": "assistant", "content": api_response})
            return api_response, state
        except Exception as e:
            fallback = "I'm not sure how to answer that yet. Please try rephrasing, or ask another health or general question!"
            chat_history.append({"role": "assistant", "content": fallback})
            return fallback, state

# Optional: CLI loop for local testing
if __name__ == "__main__":
    print("✅ HealthBot is ready with semantic + context-aware chat!\n")
    print("💬 Chat with HealthBot! (Type 'bye' to exit)\n")
    chat_history = []
    state = {}
    while True:
        user_input = input("You: ").strip().lower()
        if user_input in exit_phrases:
            print("HealthBot: Goodbye 👋 Stay healthy!")
            break
        chat_history.append({"role": "user", "content": user_input})
        bot_reply, state = get_chatbot_response(user_input, chat_history, state)
        print("HealthBot:", bot_reply)
