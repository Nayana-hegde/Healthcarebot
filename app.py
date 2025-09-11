from flask import Flask, render_template, request, jsonify
import os
from chatbot import get_chatbot_response  # You will need to refactor chatbot.py to expose this function

app = Flask(__name__)


# In-memory chat history and state per session (for demo; use DB for production)
user_histories = {}
user_states = {}

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_id = request.remote_addr  # Simple user tracking by IP (not secure for production)
    user_input = request.json.get("message", "")
    if user_id not in user_histories:
        user_histories[user_id] = []
    if user_id not in user_states:
        user_states[user_id] = {}
    user_histories[user_id].append({"role": "user", "content": user_input})
    bot_reply, user_states[user_id] = get_chatbot_response(user_input, user_histories[user_id], user_states[user_id])
    # user_histories already updated in get_chatbot_response
    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(debug=True)
