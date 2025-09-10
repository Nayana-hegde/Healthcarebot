# HealthcareBot

A conversational healthcare assistant chatbot that answers health-related questions, provides small talk, and can be easily managed and extended.

## Features
- Answers health-related questions using semantic search and a custom Q&A dataset
- Handles small talk and conversational phrases
- Falls back to MedlinePlus API for unmatched health queries
- Admin web interface for managing small talk and Q&A
- Learns new small talk phrases from user input

## Setup Instructions
1. Clone the repository:
   ```bash
   git clone https://github.com/Nayana-hegde/Healthcarebot.git
   cd Healthcarebot
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Install additional packages for admin interface:
   ```bash
   pip install flask
   ```
4. Precompute embeddings (after editing Q&A):
   ```bash
   python train_embeddings.py
   ```
5. Run the chatbot:
   ```bash
   python chatbot.py
   ```
6. Run the admin interface:
   ```bash
   python admin.py
   ```

## Usage
- Interact with the bot in the terminal for health Q&A and small talk.
- Use the admin interface (http://localhost:5000) to manage small talk and custom Q&A.
- Add new health Q&A to `custom_health_qa.json` and rerun `train_embeddings.py` to update.

## Contributing
Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

## License
This project is licensed under the MIT License.
