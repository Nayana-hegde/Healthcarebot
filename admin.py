from flask import Flask, render_template_string, request, redirect, url_for
import json
import os

app = Flask(__name__)

SMALL_TALK_FILE = 'small_talk.json'
QA_FILE = 'custom_health_qa.json'

# Load small talk

def load_small_talk():
    with open(SMALL_TALK_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_small_talk(data):
    with open(SMALL_TALK_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# Load custom Q&A

def load_qa():
    with open(QA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_qa(data):
    with open(QA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

@app.route('/')
def index():
    return render_template_string('''
    <h2>HealthBot Admin</h2>
    <ul>
        <li><a href="{{ url_for('small_talk') }}">Manage Small Talk</a></li>
        <li><a href="{{ url_for('qa') }}">Manage Health Q&A</a></li>
        <li><a href="{{ url_for('unmatched_small_talk') }}">Review Unmatched Small Talk</a></li>
    </ul>
    ''')
# Unmatched Small Talk Review
@app.route('/unmatched_small_talk', methods=['GET', 'POST'])
def unmatched_small_talk():
    log_file = 'unmatched_small_talk.log'
    unmatched = []
    if os.path.exists(log_file):
        with open(log_file, 'r', encoding='utf-8') as f:
            unmatched = list(set([line.strip() for line in f if line.strip()]))
    unmatched.sort()
    small_talk = load_small_talk()
    msg = ''
    default_response = "I'm here to help! Please ask your health question."
    if request.method == 'POST':
        phrase = request.form['phrase'].strip().lower()
        if phrase:
            small_talk[phrase] = default_response
            save_small_talk(small_talk)
            # Remove from log
            unmatched = [u for u in unmatched if u != phrase]
            with open(log_file, 'w', encoding='utf-8') as f:
                for u in unmatched:
                    f.write(u + '\n')
            msg = f'Added "{phrase}" to small talk with default response.'
    return render_template_string('''
    <h2>Review Unmatched Small Talk</h2>
    {% if msg %}<p style="color:green">{{msg}}</p>{% endif %}
    {% if unmatched %}
    <form method="post">
        <select name="phrase">
            {% for u in unmatched %}
            <option value="{{u}}">{{u}}</option>
            {% endfor %}
        </select>
        <button type="submit">Add to Small Talk (Default Response)</button>
    </form>
    <ul>
        {% for u in unmatched %}
        <li>{{u}}</li>
        {% endfor %}
    </ul>
    {% else %}
    <p>No unmatched small talk phrases found.</p>
    {% endif %}
    <a href="/">Back</a>
    ''', unmatched=unmatched, msg=msg)

# Small Talk Management
@app.route('/small_talk', methods=['GET', 'POST'])
def small_talk():
    data = load_small_talk()
    if request.method == 'POST':
        key = request.form['key'].strip().lower()
        value = request.form['value'].strip()
        if key and value:
            data[key] = value
            save_small_talk(data)
    return render_template_string('''
    <h2>Small Talk</h2>
    <form method="post">
        <input name="key" placeholder="Phrase" required> <input name="value" placeholder="Response" required>
        <button type="submit">Add/Update</button>
    </form>
    <table border=1 cellpadding=5>
        <tr><th>Phrase</th><th>Response</th><th>Delete</th></tr>
        {% for k, v in data.items() %}
        <tr>
            <td>{{k}}</td><td>{{v}}</td>
            <td><a href="{{ url_for('delete_small_talk', key=k) }}">Delete</a></td>
        </tr>
        {% endfor %}
    </table>
    <a href="/">Back</a>
    ''', data=data)

@app.route('/delete_small_talk/<key>')
def delete_small_talk(key):
    data = load_small_talk()
    if key in data:
        del data[key]
        save_small_talk(data)
    return redirect(url_for('small_talk'))

# Q&A Management
@app.route('/qa', methods=['GET', 'POST'])
def qa():
    data = load_qa()
    if request.method == 'POST':
        question = request.form['question'].strip()
        answer = request.form['answer'].strip()
        if question and answer:
            data.append({'question': question, 'answer': answer})
            save_qa(data)
    return render_template_string('''
    <h2>Custom Health Q&A</h2>
    <form method="post">
        <input name="question" placeholder="Question" required> <input name="answer" placeholder="Answer" required>
        <button type="submit">Add</button>
    </form>
    <table border=1 cellpadding=5>
        <tr><th>Question</th><th>Answer</th><th>Delete</th></tr>
        {% for idx, qa in enumerate(data) %}
        <tr>
            <td>{{qa['question']}}</td><td>{{qa['answer']}}</td>
            <td><a href="{{ url_for('delete_qa', idx=idx) }}">Delete</a></td>
        </tr>
        {% endfor %}
    </table>
    <a href="/">Back</a>
    ''', data=data)

@app.route('/delete_qa/<int:idx>')
def delete_qa(idx):
    data = load_qa()
    if 0 <= idx < len(data):
        data.pop(idx)
        save_qa(data)
    return redirect(url_for('qa'))

if __name__ == '__main__':
    app.run(debug=True)
